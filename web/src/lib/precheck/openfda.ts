/**
 * openFDA drug label -> a Label (sections and passages) for the in-browser check.
 *
 * openFDA returns each label section as one long string ("14 CLINICAL STUDIES The efficacy ...")
 * plus HTML tables in "<section>_table" fields. We split a section at its numbered subsections
 * ("14.1 ..."), then into passages of a few sentences, and turn each table row into a passage, so
 * retrieval works at a grain close to the core's SPL parser. Top level sections carry the SPL LOINC
 * section codes, which the ported checks and the judge prompt use to find the indication and the
 * boxed warning, as precheck/labels/spl.py does.
 */
import type { Label, Passage, Section } from "../data/types";
import { normalizeWs } from "./text";

export const OPENFDA_LABEL_ENDPOINT = "https://api.fda.gov/drug/label.json";

export function openFdaLabelUrl(brand: string): string {
  const q = brand.trim().replace(/"/g, "");
  return `${OPENFDA_LABEL_ENDPOINT}?search=openfda.brand_name:%22${encodeURIComponent(q)}%22&limit=1`;
}

/** Label sections we index, in label order, with their SPL LOINC codes. Older labels use "warnings" and "precautions". */
export const SECTION_FIELDS: { field: string; heading: string; number: string | null; code: string }[] = [
  { field: "boxed_warning", heading: "BOXED WARNING", number: null, code: "34066-1" },
  { field: "indications_and_usage", heading: "INDICATIONS AND USAGE", number: "1", code: "34067-9" },
  { field: "dosage_and_administration", heading: "DOSAGE AND ADMINISTRATION", number: "2", code: "34068-7" },
  { field: "dosage_forms_and_strengths", heading: "DOSAGE FORMS AND STRENGTHS", number: "3", code: "43678-2" },
  { field: "contraindications", heading: "CONTRAINDICATIONS", number: "4", code: "34070-3" },
  { field: "warnings_and_cautions", heading: "WARNINGS AND PRECAUTIONS", number: "5", code: "43685-7" },
  { field: "warnings", heading: "WARNINGS", number: null, code: "34071-1" },
  { field: "precautions", heading: "PRECAUTIONS", number: null, code: "42232-9" },
  { field: "adverse_reactions", heading: "ADVERSE REACTIONS", number: "6", code: "34084-4" },
  { field: "drug_interactions", heading: "DRUG INTERACTIONS", number: "7", code: "34073-7" },
  { field: "use_in_specific_populations", heading: "USE IN SPECIFIC POPULATIONS", number: "8", code: "43684-0" },
  { field: "clinical_pharmacology", heading: "CLINICAL PHARMACOLOGY", number: "12", code: "34090-1" },
  { field: "clinical_studies", heading: "CLINICAL STUDIES", number: "14", code: "34092-7" },
];

/** The current label from openFDA, in the core's Label shape, plus the manufacturer for display. */
export interface OpenFdaLabel extends Label {
  manufacturer: string | null;
}

const STOP_TITLE = new Set([
  "The", "A", "An", "In", "Of", "Patients", "Advise", "Based", "There", "This", "These", "If", "For", "Because",
  "Following", "Monitor", "Use", "Do", "Administer", "Across", "No", "Treatment", "Discontinue", "Avoid", "Withhold",
  "Assess", "Evaluate", "Inform", "Tell", "When", "During", "Among", "Of", "Overall", "Two", "Three", "Serious",
]);

function first<T>(v: unknown): T | undefined {
  return Array.isArray(v) && v.length ? (v[0] as T) : undefined;
}

const ENTITIES: Record<string, string> = { amp: "&", lt: "<", gt: ">", quot: '"', apos: "'", nbsp: " " };

export function decodeEntities(s: string): string {
  return s
    .replace(/&#x([0-9a-f]+);/gi, (_, h: string) => String.fromCodePoint(parseInt(h, 16)))
    .replace(/&#(\d+);/g, (_, d: string) => String.fromCodePoint(parseInt(d, 10)))
    .replace(/&([a-z]+);/gi, (m, n: string) => ENTITIES[n.toLowerCase()] ?? m);
}

function stripTags(html: string): string {
  return normalizeWs(decodeEntities(html.replace(/<br\s*\/?>/gi, " ").replace(/<[^>]+>/g, " ")));
}

/** HTML table -> one text line per body row: "caption | cell | cell". */
export function tableRows(html: string): string[] {
  const caption = stripTags(/<caption[^>]*>([\s\S]*?)<\/caption>/i.exec(html)?.[1] ?? "");
  const rows: string[] = [];
  for (const rm of html.matchAll(/<tr[^>]*>([\s\S]*?)<\/tr>/gi)) {
    const cells = [...rm[1].matchAll(/<t[dh][^>]*>([\s\S]*?)<\/t[dh]>/gi)].map((c) => stripTags(c[1])).filter(Boolean);
    if (cells.length) rows.push([caption, ...cells].filter(Boolean).join(" | "));
  }
  return rows;
}

/** Sentences of a running text, keeping decimals and common abbreviations together. */
export function sentences(text: string): string[] {
  const out: string[] = [];
  let start = 0;
  const re = /[.!?](?=\s+[A-Z(\[])/g;
  for (const m of text.matchAll(re)) {
    const end = (m.index ?? 0) + 1;
    const piece = text.slice(start, end);
    if (/\b(?:e\.g|i\.e|vs|approx|Fig|No|et al)\.$/.test(piece)) continue;
    out.push(piece.trim());
    start = end;
  }
  const tail = text.slice(start).trim();
  if (tail) out.push(tail);
  return out.filter(Boolean);
}

function chunk(sents: string[], maxWords = 70): string[] {
  const out: string[] = [];
  let cur: string[] = [];
  let words = 0;
  for (const s of sents) {
    const w = s.split(/\s+/).length;
    if (cur.length && (words + w > maxWords || cur.length >= 3)) {
      out.push(cur.join(" "));
      cur = [];
      words = 0;
    }
    cur.push(s);
    words += w;
  }
  if (cur.length) out.push(cur.join(" "));
  return out;
}

function subsectionTitle(rest: string): string {
  const words = rest.split(/\s+/);
  const title: string[] = [];
  for (const w of words) {
    if (title.length >= 8) break;
    const bare = w.replace(/[^A-Za-z-]/g, "");
    if (title.length >= 1 && (STOP_TITLE.has(bare) || (/^[A-Z]{3,}$/.test(bare) && !/^[A-Z]{3,}$/.test(title[0])))) break;
    if (!/^[A-Z(]/.test(w) && !/^(?:and|or|of|the|in|with|for|to|a|on|after|at|by|vs)$/.test(w)) break;
    title.push(w);
  }
  return title.join(" ").replace(/[,:;]$/, "");
}

export function labelFromOpenFda(result: Record<string, unknown>): OpenFdaLabel {
  const openfda = (result.openfda ?? {}) as Record<string, unknown>;
  const sections: Section[] = [];
  const passages: Passage[] = [];

  const addPassage = (sectionId: string, kind: Passage["kind"], text: string) => {
    const ordinal = passages.filter((p) => p.section_id === sectionId).length + 1;
    passages.push({ id: `${sectionId}#p${ordinal}`, section_id: sectionId, kind, text, ordinal });
  };

  for (const { field, heading, number, code } of SECTION_FIELDS) {
    const raw = first<string>(result[field]);
    if (!raw) continue;
    let text = normalizeWs(decodeEntities(raw));
    const headRe = new RegExp(`^(?:${number ?? "\\d{1,2}"}\\s+)?${heading.replace(/ /g, "\\s+")}\\s*`, "i");
    text = text.replace(headRe, "");
    const sectionId = `ofda-${field}`;
    const title = number ? `${number} ${heading}` : heading;
    sections.push({ id: sectionId, code, code_name: field, title, number, parent_id: null, level: 1 });

    // split at numbered subsections of this section ("14.1 ", "5.3 ")
    const subRe = number ? new RegExp(`(?:^|\\s)(${number}\\.\\d{1,2})\\s+(?=[A-Z])`, "g") : null;
    const cuts: { at: number; num: string; len: number }[] = [];
    if (subRe) {
      for (const m of text.matchAll(subRe)) {
        const at = (m.index ?? 0) + (m[0].startsWith(" ") ? 1 : 0);
        cuts.push({ at, num: m[1], len: m[0].trim().length });
      }
    }
    const intro = text.slice(0, cuts.length ? cuts[0].at : text.length).trim();
    for (const c of chunk(sentences(intro))) addPassage(sectionId, "paragraph", c);
    cuts.forEach((cut, i) => {
      const body = text.slice(cut.at + cut.len, i + 1 < cuts.length ? cuts[i + 1].at : text.length).trim();
      const subTitle = subsectionTitle(body);
      const subId = `${sectionId}-${cut.num}`;
      if (!sections.some((s) => s.id === subId)) {
        const t = `${cut.num} ${subTitle}`.trim();
        sections.push({ id: subId, code: null, code_name: null, title: t, number: cut.num, parent_id: sectionId, level: 2 });
      }
      const content = body.slice(subTitle.length).trim();
      for (const c of chunk(sentences(content))) addPassage(subId, "paragraph", c);
    });
    const tables = result[`${field}_table`];
    if (Array.isArray(tables)) {
      for (const html of tables) {
        if (typeof html !== "string") continue;
        for (const row of tableRows(html)) addPassage(sectionId, "table_row", row);
      }
    }
  }

  const setid = String(result.set_id ?? "");
  const version = Number(result.version ?? 0) || 0;
  const brand = first<string>(openfda.brand_name) ?? "";
  return {
    setid,
    version,
    effective_date: typeof result.effective_time === "string" ? result.effective_time : "",
    published_date: null,
    title: `${brand} prescribing information (openFDA)`,
    brand,
    generic: first<string>(openfda.generic_name) ?? null,
    source_url: setid ? `https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=${encodeURIComponent(setid)}` : OPENFDA_LABEL_ENDPOINT,
    sections,
    passages,
    manufacturer: first<string>(openfda.manufacturer_name) ?? null,
  };
}

export class OpenFdaError extends Error {
  constructor(message: string, readonly kind: "not_found" | "rate_limited" | "network" | "bad_response") {
    super(message);
    this.name = "OpenFdaError";
  }
}

export async function fetchOpenFdaLabel(brand: string, signal?: AbortSignal): Promise<OpenFdaLabel> {
  let res: Response;
  try {
    res = await fetch(openFdaLabelUrl(brand), { signal });
  } catch (err) {
    if ((err as Error).name === "AbortError") throw err;
    throw new OpenFdaError("Could not reach openFDA. Check your connection and try again.", "network");
  }
  if (res.status === 404) throw new OpenFdaError(`openFDA has no label with the brand name “${brand}”.`, "not_found");
  if (res.status === 429) throw new OpenFdaError("openFDA is rate limiting requests. Wait a minute and try again.", "rate_limited");
  if (!res.ok) throw new OpenFdaError(`openFDA returned HTTP ${res.status}.`, "bad_response");
  const body = (await res.json()) as { results?: Record<string, unknown>[] };
  const result = body.results?.[0];
  if (!result) throw new OpenFdaError(`openFDA has no label with the brand name “${brand}”.`, "not_found");
  return labelFromOpenFda(result);
}
