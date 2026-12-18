/**
 * Light shape checks for the data files, so a file with the wrong shape fails the build with a
 * clear message instead of breaking a page at runtime. They check structure, not every value.
 */
import { CATEGORIES, SEVERITIES, VERDICTS } from "./types";
import type { CaseFile, CaseIndex, Label, Results } from "./types";

export class DataShapeError extends Error {
  constructor(file: string, problem: string) {
    super(`${file}: ${problem}`);
    this.name = "DataShapeError";
  }
}

type Obj = Record<string, unknown>;

function isObj(v: unknown): v is Obj {
  return typeof v === "object" && v !== null && !Array.isArray(v);
}

function need(file: string, obj: unknown, keys: string[], where = "top level"): Obj {
  if (!isObj(obj)) throw new DataShapeError(file, `expected an object at ${where}`);
  for (const k of keys) {
    if (!(k in obj)) throw new DataShapeError(file, `missing key "${k}" at ${where}`);
  }
  return obj;
}

function needArray(file: string, obj: Obj, key: string, where = "top level"): unknown[] {
  const v = obj[key];
  if (!Array.isArray(v)) throw new DataShapeError(file, `"${key}" at ${where} must be an array`);
  return v;
}

const CATEGORY_SET = new Set<string>(CATEGORIES);
const VERDICT_SET = new Set<string>(VERDICTS);
const SEVERITY_SET = new Set<string>(SEVERITIES);

export function validateIndex(file: string, raw: unknown): CaseIndex {
  const o = need(file, raw, ["cases"]);
  needArray(file, o, "cases").forEach((c, i) => {
    const row = need(file, c, ["letter_id", "date", "brand", "company", "material_type", "in_scope", "graded", "counts"], `cases[${i}]`);
    need(file, row.counts, ["must_fix", "review", "pass", "records", "caught", "missed", "not_assessed"], `cases[${i}].counts`);
    if (typeof row.letter_id !== "string" || !/^[\w.-]+$/.test(row.letter_id)) {
      throw new DataShapeError(file, `cases[${i}].letter_id must be a file safe string`);
    }
  });
  return raw as CaseIndex;
}

export function validateCase(file: string, raw: unknown): CaseFile {
  const o = need(file, raw, ["letter", "records", "graded", "exhibits", "matches"]);
  need(file, o.letter, ["letter_id", "date", "brand", "letter_url", "material_type", "in_scope"], "letter");
  needArray(file, o, "records").forEach((r, i) =>
    need(file, r, ["record_id", "record_kind", "categories", "fda_reasoning", "fda_quote"], `records[${i}]`),
  );
  needArray(file, o, "exhibits").forEach((e, i) => {
    const ex = need(file, e, ["file", "name", "piece", "report"], `exhibits[${i}]`);
    const piece = need(file, ex.piece, ["id", "pages", "text", "page_spans"], `exhibits[${i}].piece`);
    needArray(file, piece, "pages", `exhibits[${i}].piece`).forEach((pg, j) =>
      need(file, pg, ["index", "width", "height", "image"], `exhibits[${i}].piece.pages[${j}]`),
    );
    const report = need(file, ex.report, ["claims", "findings", "summary"], `exhibits[${i}].report`);
    needArray(file, report, "claims", `exhibits[${i}].report`).forEach((c, j) =>
      need(file, c, ["id", "text", "start", "end", "page", "bbox"], `exhibits[${i}].report.claims[${j}]`),
    );
    needArray(file, report, "findings", `exhibits[${i}].report`).forEach((f, j) => {
      const where = `exhibits[${i}].report.findings[${j}]`;
      const fo = need(file, f, ["id", "claim_id", "verdict", "categories", "severity", "message", "measurements", "evidence"], where);
      if (!VERDICT_SET.has(String(fo.verdict))) throw new DataShapeError(file, `${where}.verdict "${String(fo.verdict)}" is not a known verdict`);
      if (!SEVERITY_SET.has(String(fo.severity))) throw new DataShapeError(file, `${where}.severity "${String(fo.severity)}" is not a known severity`);
      for (const c of fo.categories as unknown[]) {
        if (!CATEGORY_SET.has(String(c))) throw new DataShapeError(file, `${where} has unknown category "${String(c)}"`);
      }
    });
  });
  needArray(file, o, "matches").forEach((m, i) => need(file, m, ["record_id", "kind", "unit"], `matches[${i}]`));
  const c = raw as CaseFile;
  return {
    ...c,
    not_graded_reason: c.not_graded_reason ?? null,
    error: c.error ?? null,
    run: c.run ?? null,
    label: c.label ? { ...c.label, matches_run: c.label.matches_run ?? true } : null,
    label_excerpt: c.label_excerpt ?? null,
    exhibits: c.exhibits.map((ex) => ({
      ...ex,
      url: ex.url ?? null,
      vault_path: ex.vault_path ?? null,
      vault_counts: ex.vault_counts ?? {},
      report: { ...ex.report, findings: ex.report.findings.map((f) => ({ ...f, omitted: f.omitted ?? [], suggestion: f.suggestion ?? null })) },
    })),
  };
}

export function validateResults(file: string, raw: unknown): Results {
  const o = need(file, raw, ["run", "summary", "letters", "web"]);
  const s = need(file, o.summary, ["claims", "omissions", "linking", "controls", "splits"], "summary");
  need(file, s.claims, ["units", "caught", "caught_rate"], "summary.claims");
  need(file, o.web, ["must_fix", "controls", "dev_test", "by_category", "confirmed_share"], "web");
  const r = raw as Results;
  return { ...r, records: r.records ?? [], controls: r.controls ?? [], compare: r.compare ?? null };
}

export function validateLabel(file: string, raw: unknown): Label {
  const o = need(file, raw, ["setid", "version", "sections", "passages"]);
  needArray(file, o, "sections");
  needArray(file, o, "passages");
  return raw as Label;
}
