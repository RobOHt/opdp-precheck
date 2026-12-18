/**
 * Numeric facts in claims and label text, port of precheck/checks/numbers.py. Patterns and tables come
 * from generated/python.ts. Kinds: percent, count, duration (days), dose, weight (kg), multiple.
 */
import { NUMBERS } from "./generated/python";
import { escapeRe, fromSpec, globalFromSpec, globalRe } from "./regex";
import { fold } from "./text";

export type FactKind = "percent" | "count" | "duration" | "dose" | "weight" | "multiple" | "score";

export interface Fact {
  kind: FactKind;
  value: number;
  unit: string;
  raw: string;
}

const WORD_NUMBERS: Record<string, number> = NUMBERS.WORD_NUMBERS;
const FRACTIONS: Record<string, number> = NUMBERS.FRACTIONS;
const DAYS: Record<string, number> = NUMBERS.DAYS;
const WORDS_RE = globalRe(`\\b(${Object.keys(WORD_NUMBERS).join("|")})\\b`, "");

/** Python round(x, n) for the values the checks compare. */
export function pyRound(x: number, n: number): number {
  return Number(x.toFixed(n));
}

function wordsToDigits(text: string): string {
  return text.replace(WORDS_RE, (w) => String(WORD_NUMBERS[w]));
}

const THOUSANDS = globalRe("(?<=\\d),(?=\\d{3}\\b)", "");
const PER_UNIT = globalRe("\\b(?:a|per)\\s+(year|month|week|day)\\b", "");

/** Folded text with thousands separators removed and number words as digits. */
export function prepare(text: string): string {
  let t = fold(text);
  t = t.replace(THOUSANDS, "");
  t = t.replace(PER_UNIT, "1 $1");
  return wordsToDigits(t);
}

const FRACTION_ORDER = Object.entries(FRACTIONS)
  .map(([phrase, pct], i) => ({ phrase, pct, i }))
  .sort((a, b) => b.phrase.length - a.phrase.length || a.i - b.i);

export function extract(text: string): Fact[] {
  const t = prepare(text);
  const facts: Fact[] = [];
  const taken: [number, number][] = [];
  const free = (s: number, e: number) => taken.every(([a, b]) => e <= a || s >= b);
  const approximate = fromSpec(NUMBERS.APPROXIMATE);

  for (const { phrase, pct } of FRACTION_ORDER) {
    for (const m of t.matchAll(globalRe(`\\b${escapeRe(phrase)}\\b`, ""))) {
      const s = m.index ?? 0;
      const e = s + m[0].length;
      if (!free(s, e)) continue;
      taken.push([s, e]);
      if (!approximate.test(t.slice(0, s))) facts.push({ kind: "percent", value: pyRound(pct, 1), unit: "%", raw: m[0] });
    }
  }
  for (const [kind, spec] of NUMBERS.PATTERNS) {
    for (const m of t.matchAll(globalFromSpec(spec))) {
      const s = m.index ?? 0;
      const e = s + m[0].length;
      if (!free(s, e)) continue;
      const raw = m[0].trim();
      if (kind === "percent") {
        facts.push({ kind: "percent", value: Number(m[1]), unit: "%", raw });
      } else if (kind === "count") {
        const nums = m.slice(1).filter((g): g is string => Boolean(g));
        if (nums.length === 2) {
          const x = parseInt(nums[0], 10);
          const y = parseInt(nums[1], 10);
          if (y === 0 || x > y) continue; // not taken, as in Python
          facts.push({ kind: "count", value: x, unit: "", raw });
          facts.push({ kind: "count", value: y, unit: "", raw });
          facts.push({ kind: "percent", value: pyRound((100 * x) / y, 1), unit: "%", raw });
        } else {
          facts.push({ kind: "count", value: Number(nums[0]), unit: "", raw });
        }
      } else if (kind === "range") {
        for (const v of [m[1], m[2]]) facts.push({ kind: "duration", value: pyRound(Number(v) * DAYS[m[3]], 2), unit: "day", raw });
      } else if (kind === "duration") {
        facts.push({ kind: "duration", value: pyRound(Number(m[1]) * DAYS[m[2]], 2), unit: "day", raw });
      } else if (kind === "timepoint") {
        facts.push({ kind: "duration", value: pyRound(Number(m[2]) * DAYS[m[1]], 2), unit: "day", raw });
      } else if (kind === "dose") {
        const unit = ({ ug: "mcg", units: "unit", iu: "unit" } as Record<string, string>)[m[2]] ?? m[2];
        facts.push({ kind: "dose", value: Number(m[1]), unit, raw });
      } else if (kind === "weight") {
        const value = Number(m[1]);
        const kg = m[2].startsWith("k") ? value : value * NUMBERS.POUND_KG;
        facts.push({ kind: "weight", value: pyRound(kg, 1), unit: "kg", raw });
      } else if (kind === "multiple") {
        facts.push({ kind: "multiple", value: m[2] ? 2 : Number(m[1]), unit: "x", raw });
      } else if (kind === "score") {
        facts.push({ kind: "score", value: Number(m[1]), unit: "points", raw });
      }
      taken.push([s, e]);
    }
  }
  const unique = new Map<string, Fact>();
  for (const f of facts) {
    const key = `${f.kind}|${f.value}|${f.unit}`;
    if (!unique.has(key)) unique.set(key, f);
  }
  return [...unique.values()];
}

function close(a: number, b: number, rel: number, absTol: number): boolean {
  return Math.abs(a - b) <= Math.max(absTol, rel * Math.max(Math.abs(a), Math.abs(b)));
}

const PERCENT_HEADING = fromSpec(NUMBERS.PERCENT_HEADING);

/** Does the text show percentages as bare numbers under a "%" heading, as tables do? */
export function percentHeading(text: string): boolean {
  return PERCENT_HEADING.test(text);
}

/** Time units the text gives as a heading ("Median (months, 95% CI)"), so its bare numbers are durations in that unit. */
export function timeHeadings(text: string): Set<string> {
  const out = new Set<string>();
  for (const m of text.toLowerCase().matchAll(globalFromSpec(NUMBERS.TIME_HEADING))) out.add(m[1] ?? m[2]);
  return out;
}

/** A bare number worth matching on its own: small whole numbers (1, 2, 3) are everywhere. */
function distinctive(value: number): boolean {
  return value !== Math.trunc(value) || value >= 10;
}

/**
 * Is the claim fact stated in the label text these facts came from? `percentColumn`: the text shows
 * percentages as bare numbers under a "%" heading, so a claim percentage also matches the bare number.
 * `timeUnits`: time units the text gives as headings, so a claim duration also matches the bare number.
 */
export function matches(
  claimFact: Fact,
  labelFacts: readonly Fact[],
  labelNumbers: ReadonlySet<number>,
  percentColumn = false,
  timeUnits: Iterable<string> = [],
): boolean {
  if (percentColumn && claimFact.kind === "percent" && labelNumbers.has(claimFact.value) && distinctive(claimFact.value)) return true;
  if (claimFact.kind === "duration") {
    for (const unit of timeUnits) {
      const value = pyRound(claimFact.value / DAYS[unit], 2);
      if (!distinctive(value)) continue;
      for (const n of labelNumbers) if (Math.abs(value - n) <= 0.01) return true;
    }
  }
  for (const f of labelFacts) {
    if (f.kind !== claimFact.kind) continue;
    if (f.kind === "percent" && close(f.value, claimFact.value, 0, 0.6)) return true;
    if (f.kind === "duration" && close(f.value, claimFact.value, 0.03, 0.5)) return true;
    if (f.kind === "weight" && close(f.value, claimFact.value, 0, 0.25)) return true;
    if ((f.kind === "dose" || f.kind === "multiple" || f.kind === "score") && f.unit === claimFact.unit && f.value === claimFact.value) return true;
  }
  // tables give counts and score changes as bare numbers ("-8.4")
  if (claimFact.kind === "count" || claimFact.kind === "score") return labelNumbers.has(claimFact.value);
  return false;
}

const CROSS_REFERENCE = globalFromSpec(NUMBERS.CROSS_REFERENCE);

/** Every number written in the text (after prepare, cross references such as "(see 5.1)" left out), for loose matching. */
export function allNumbers(text: string): Set<number> {
  const t = prepare(text).replace(CROSS_REFERENCE, " ");
  return new Set([...t.matchAll(globalRe(NUMBERS.NUM, ""))].map((m) => Number(m[0])));
}
