/**
 * Deterministic measurement checks, a line for line port of precheck/checks/measures.py. Each check
 * returns a Measurement or null when it does not apply. Lexicons and constants come from
 * generated/python.ts; parity with Python is tested against fixtures built from the core (parity.test.ts).
 */
import type { Label, Measurement, MeasurementStatus } from "../data/types";
import { LEXICONS as LX, MEASURES } from "./generated/python";
import { allNumbers, extract, matches, percentHeading, prepare, timeHeadings, type Fact } from "./numbers";
import { fromSpec, globalFromSpec, globalRe, re } from "./regex";
import { indicationText } from "./spl";
import { normalizeWs } from "./text";

export interface PassageFacts {
  passageId: string;
  text: string;
  facts: Fact[];
  numbers: Set<number>;
  /** shows percentages as bare numbers under a "%" heading (tables) */
  percentColumn: boolean;
  /** time units given as headings ("Median (months)") */
  timeUnits: Set<string>;
}

/** PassageFacts.states: is the fact stated in this passage? */
export function states(p: PassageFacts, fact: Fact): boolean {
  return matches(fact, p.facts, p.numbers, p.percentColumn, p.timeUnits);
}

export interface LabelFacts {
  indication: string;
  passages: PassageFacts[];
  byId: Map<string, PassageFacts>;
  /** (passage id, sentence) giving time to response or duration */
  timing: [string, string][];
}

export interface CheckContext {
  passages: string[];
  passageIds: string[];
  label: LabelFacts;
  related: string[];
}

const SENTENCE = globalFromSpec(MEASURES.SENTENCE);

export function labelFacts(label: Pick<Label, "sections" | "passages">): LabelFacts {
  const body = label.passages.filter((p) => p.kind !== "highlights");
  const passages = body.map((p) => ({
    passageId: p.id,
    text: p.text,
    facts: extract(p.text),
    numbers: allNumbers(p.text),
    percentColumn: percentHeading(p.text),
    timeUnits: timeHeadings(p.text),
  }));
  const timing: [string, string][] = [];
  const timingRe = fromSpec(LX.TIMING_SENTENCE);
  for (const p of body) {
    if (p.kind !== "paragraph" && p.kind !== "list_item") continue;
    for (const sentence of p.text.split(SENTENCE)) {
      if (timingRe.test(sentence) && timing.length < 6) timing.push([p.id, normalizeWs(sentence)]);
    }
  }
  return { indication: indicationText(label), passages, byId: new Map(passages.map((p) => [p.passageId, p])), timing };
}

// ---------------------------------------------------------------- helpers

function compileAll(patterns: readonly string[]): RegExp[] {
  return patterns.map((p) => globalRe(p, "i"));
}

/** Matched phrases as written in `text`, in order; overlapping matches keep the longest. */
function find(patterns: RegExp[], text: string, negationGuard = false): string[] {
  const found: [number, number][] = [];
  const negation = fromSpec(LX.NEGATION_BEFORE);
  for (const pattern of patterns) {
    for (const m of text.matchAll(new RegExp(pattern.source, pattern.flags))) {
      const s = m.index ?? 0;
      if (negationGuard && negation.test(text.slice(0, s))) continue;
      found.push([s, s + m[0].length]);
    }
  }
  const kept: [number, number][] = [];
  for (const [s, e] of [...found].sort((a, b) => a[0] - b[0] || b[1] - b[0] - (a[1] - a[0]))) {
    if (kept.every(([a, b]) => e <= a || s >= b)) kept.push([s, e]);
  }
  const phrases = new Map<string, string>();
  for (const [s, e] of [...kept].sort((a, b) => a[0] - b[0] || a[1] - b[1])) {
    const phrase = normalizeWs(text.slice(s, e));
    if (!phrases.has(phrase.toLowerCase())) phrases.set(phrase.toLowerCase(), phrase);
  }
  return [...phrases.values()];
}

function quote(phrases: readonly string[]): string {
  return phrases.map((p) => `"${p}"`).join(", ");
}

function clip(text: string, limit = 160): string {
  const t = normalizeWs(text);
  return t.length <= limit ? t : `${t.slice(0, limit - 3).trimEnd()}...`;
}

function measure(check: string, status: MeasurementStatus, detail: string): Measurement {
  return { check, status, detail: clip(detail, MEASURES.MAX_DETAIL) };
}

function unique<T>(items: T[]): T[] {
  return [...new Set(items)];
}

const EXCLUSIVITY = compileAll(LX.EXCLUSIVITY);
const SAFETY = compileAll(LX.ABSOLUTE_SAFETY);
const SUPERLATIVES = compileAll(LX.SUPERLATIVES);
const ONSET = compileAll(LX.ONSET);
const DURABILITY = compileAll(LX.DURABILITY);
const COMPARATIVE = compileAll(LX.COMPARATIVE);
const RESPONDER = compileAll(LX.RESPONDER_SUBSET);
const PRO = compileAll(LX.PRO_LANGUAGE);
const WEAK_CLAIM = compileAll(LX.WEAK_EVIDENCE_CLAIM);
const WEAK_LABEL = compileAll(LX.WEAK_EVIDENCE_LABEL);

// ---------------------------------------------------------------- checks

export function numbersMatch(claim: string, ctx: CheckContext): Measurement | null {
  const claimFacts = extract(claim);
  if (claimFacts.length === 0) return null;
  const linked = ctx.passageIds.map((pid) => ctx.label.byId.get(pid)).filter((p): p is PassageFacts => Boolean(p));
  const inLinked: string[] = [];
  const elsewhere: string[] = [];
  const missing: string[] = [];
  for (const fact of claimFacts) {
    const hit = linked.find((p) => states(p, fact));
    if (hit) {
      inLinked.push(fact.raw);
      continue;
    }
    const other = ctx.label.passages.find((p) => states(p, fact));
    if (other) {
      elsewhere.push(fact.raw);
      if (["duration", "dose", "weight"].includes(fact.kind) && !ctx.related.includes(other.passageId)) ctx.related.push(other.passageId);
    } else {
      missing.push(fact.raw);
    }
  }
  const parts: string[] = [];
  if (missing.length) parts.push(`Not stated in the label: ${quote(unique(missing))}.`);
  if (elsewhere.length) parts.push(`Stated elsewhere in the label, not in the linked passages: ${quote(unique(elsewhere))}.`);
  if (inLinked.length) parts.push(`Found in the linked passages: ${quote(unique(inLinked))}.`);
  const status: MeasurementStatus = missing.length ? "flag" : elsewhere.length ? "info" : "pass";
  return measure("numbers_match", status, parts.join(" "));
}

export function exclusivityLanguage(claim: string): Measurement | null {
  const found = find(EXCLUSIVITY, claim);
  if (!found.length) return null;
  return measure(
    "exclusivity_language",
    "flag",
    `Exclusivity or priority language ${quote(found)}; a label does not establish being first, only or leading, so this needs other substantiation.`,
  );
}

export function absoluteSafety(claim: string): Measurement | null {
  const found = find(SAFETY, claim, true);
  if (!found.length) return null;
  return measure("absolute_safety", "flag", `Unqualified safety language ${quote(found)}; compare with the warnings and adverse reactions in the label.`);
}

export function superlatives(claim: string): Measurement | null {
  const found = find(SUPERLATIVES, claim, true);
  if (!found.length) return null;
  return measure("superlatives", "flag", `Superlative or absolute efficacy language ${quote(found)}.`);
}

export function timingClaim(claim: string, ctx: CheckContext): Measurement | null {
  const onset = find(ONSET, claim);
  const durability = find(DURABILITY, claim);
  if (!onset.length && !durability.length) return null;
  for (const [pid] of ctx.label.timing) if (!ctx.related.includes(pid)) ctx.related.push(pid);
  const labelPoints = ctx.label.timing
    .slice(0, 3)
    .map(([, s]) => `"${clip(s, 180)}"`)
    .join(" ");
  const kinds: string[] = [];
  if (onset.length) kinds.push(`onset ${quote(onset)}`);
  if (durability.length) kinds.push(`duration ${quote(durability)}`);
  const tail = labelPoints ? ` Label time points: ${labelPoints}` : " The label gives no time to response or duration.";
  return measure("timing_claim", "flag", `Speed or durability language: ${kinds.join("; ")}.${tail}`);
}

export function comparativeWithoutH2h(claim: string, ctx: CheckContext): Measurement | null {
  const found = find(COMPARATIVE, claim);
  if (!found.length) return null;
  const notComparators = new Set<string>(LX.NOT_COMPARATORS);
  const comparators: string[] = [];
  for (const m of claim.matchAll(globalFromSpec(LX.COMPARATOR_AFTER))) {
    const words = [...(m[1] ?? "").matchAll(globalRe("[A-Za-z][\\w-]*", ""))].map((w) => w[0]).filter((w) => !notComparators.has(w.toLowerCase()));
    if (words.length) comparators.push(words[0]);
  }
  const linked = ctx.passages.join(" ").toLowerCase();
  const named = comparators.filter((c) => c.length > 2 && linked.includes(c.toLowerCase()));
  if (named.length) {
    return measure("comparative_without_h2h", "info", `Comparative language ${quote(found)}; the linked passages name the comparator ${quote(named)}.`);
  }
  const target = comparators.length ? ` against ${quote(comparators)}` : "";
  return measure("comparative_without_h2h", "flag", `Comparative language ${quote(found)}${target}; no linked label passage reports this comparison.`);
}

export function responderSubset(claim: string): Measurement | null {
  const found = find(RESPONDER, claim);
  if (!found.length) return null;
  return measure("responder_subset", "flag", `Result among a subset ${quote(found)}; the denominator is not everyone treated.`);
}

function terms(table: Readonly<Record<string, string>>, text: string): Set<string> {
  return new Set(Object.entries(table).filter(([, p]) => re(p, "i").test(text)).map(([name]) => name));
}

export function populationScope(claim: string, ctx: CheckContext): Measurement | null {
  const indication = ctx.label.indication;
  if (!indication) return null;
  const claimP = prepare(claim);
  const indP = prepare(indication);
  const stated: string[] = [];
  const unsupported: string[] = [];
  for (const table of [LX.AGE_TERMS, LX.SEVERITY_TERMS, LX.LINE_TERMS, LX.COMBINATION_TERMS]) {
    const inClaim = terms(table, claimP);
    const inInd = terms(table, indP);
    for (const term of [...inClaim].sort()) {
      stated.push(term);
      if (!inInd.has(term)) unsupported.push(term);
    }
  }
  const prior = globalFromSpec(LX.PRIOR_COUNT);
  const claimPrior = new Set([...claimP.matchAll(prior)].map((m) => m[1]));
  const indPrior = new Set([...indP.matchAll(globalFromSpec(LX.PRIOR_COUNT))].map((m) => m[1]));
  for (const n of [...claimPrior].sort()) {
    stated.push(`${n} prior`);
    if (!indPrior.has(n)) unsupported.push(`${n} prior`);
  }
  const indWeights = extract(indication).filter((f) => f.kind === "weight");
  for (const fact of extract(claim).filter((f) => f.kind === "weight")) {
    stated.push(fact.raw);
    if (!matches(fact, indWeights, new Set())) unsupported.push(fact.raw);
  }
  const claimAges = new Set<string>();
  for (const m of claimP.matchAll(globalFromSpec(LX.AGE_NUMBER))) for (const g of m.slice(1)) if (g) claimAges.add(g);
  const indNumbers = new Set([...allNumbers(indication)].filter((n) => n === Math.trunc(n)).map((n) => String(Math.trunc(n))));
  for (const age of [...claimAges].sort()) {
    stated.push(`age ${age}`);
    if (!indNumbers.has(age)) unsupported.push(`age ${age}`);
  }
  if (!stated.length) return null;
  if (unsupported.length) {
    return measure(
      "population_scope",
      "flag",
      `Population terms not in Indications and Usage: ${quote(unsupported)}. Indication: "${clip(indication, 200)}"`,
    );
  }
  return measure("population_scope", "pass", `Population terms match Indications and Usage: ${quote(stated)}.`);
}

export function proClaim(claim: string): Measurement | null {
  const found = find(PRO, claim);
  if (!found.length) return null;
  return measure(
    "pro_claim",
    "flag",
    `Quality of life or patient reported outcome language ${quote(found)}; such claims need an adequate, well controlled PRO endpoint.`,
  );
}

export function weakEvidenceTerms(claim: string, ctx: CheckContext): Measurement | null {
  const inClaim = find(WEAK_CLAIM, claim);
  const inLabel: string[] = [];
  ctx.passages.slice(0, 3).forEach((text, i) => {
    if (i < ctx.passageIds.length) inLabel.push(...find(WEAK_LABEL, text));
  });
  if (inClaim.length) return measure("weak_evidence_terms", "flag", `The claim relies on weaker evidence ${quote(inClaim)}.`);
  if (inLabel.length) {
    return measure("weak_evidence_terms", "flag", `The linked label passage describes the supporting analysis as ${quote(unique(inLabel))}.`);
  }
  return null;
}

const CHECKS: Record<string, (claim: string, ctx: CheckContext) => Measurement | null> = {
  numbers_match: numbersMatch,
  exclusivity_language: (c) => exclusivityLanguage(c),
  absolute_safety: (c) => absoluteSafety(c),
  superlatives: (c) => superlatives(c),
  timing_claim: timingClaim,
  comparative_without_h2h: comparativeWithoutH2h,
  responder_subset: (c) => responderSubset(c),
  population_scope: populationScope,
  pro_claim: (c) => proClaim(c),
  weak_evidence_terms: weakEvidenceTerms,
};

export const CATEGORY_HINTS: Readonly<Record<string, string>> = MEASURES.CATEGORY_HINTS;

/** Every applicable check, in the core's fixed order. */
export function runMeasurements(claim: string, ctx: CheckContext): Measurement[] {
  const out: Measurement[] = [];
  for (const name of MEASURES.CHECK_ORDER) {
    const check = CHECKS[name];
    if (!check) throw new Error(`No TypeScript port for the Python check "${name}"`);
    const m = check(claim, ctx);
    if (m) out.push(m);
  }
  return out;
}
