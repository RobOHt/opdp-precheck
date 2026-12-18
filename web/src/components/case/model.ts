import type { CaseFile, Claim, Exhibit, Finding, GoldRecord, MatchRow, MatchStatus, Passage, Section, Severity, WebPiece } from "@/lib/data/types";
import { claimNumber } from "@/lib/format";
import { VERDICT_LABEL } from "@/lib/vocab";

export type Selection =
  | { kind: "claim"; id: string }
  | { kind: "finding"; id: string }
  | { kind: "record"; id: string };

export interface Highlight {
  claims: Set<string>;
  findings: Set<string>;
  records: Set<string>;
  passages: Set<string>;
}

/** A gold record with how the run graded it and where it sits. */
export interface RecordInfo {
  record: GoldRecord;
  row: MatchRow | null;
  status: MatchStatus;
  note: string | null;
  /** exhibit index of the matched claim or of the piece level finding that caught it */
  exhibit: number | null;
  claimId: string | null;
  findingId: string | null;
}

export interface CaseModel {
  data: CaseFile;
  exhibitIndex: number;
  exhibit: Exhibit | null;
  piece: WebPiece | null;
  claims: Claim[];
  findings: Finding[];
  claimById: Map<string, Claim>;
  findingById: Map<string, Finding>;
  records: RecordInfo[];
  recordById: Map<string, RecordInfo>;
  findingsByClaim: Map<string, Finding[]>;
  recordsByClaim: Map<string, string[]>;
  recordsByFinding: Map<string, string[]>;
  claimSeverity: Map<string, Severity | "none">;
  findingsBySeverity: Record<Severity, Finding[]>;
  passageById: Map<string, Passage>;
  sectionById: Map<string, Section>;
  /** passage id -> findings of this exhibit that quote it */
  citedBy: Map<string, string[]>;
  /** passage id -> findings of this exhibit that link it without a quote (retrieval only) */
  retrievedBy: Map<string, string[]>;
  /** passage id -> the verbatim quotes of it in this exhibit's findings */
  quotesByPassage: Map<string, string[]>;
}

/** Where a record's matched claim or catching finding is, possibly on another exhibit. */
export interface RecordTarget {
  exhibit: number;
  exhibitName: string;
  finding: Finding | null;
  claim: Claim | null;
}

const RANK: Record<Severity, number> = { must_fix: 0, review: 1, pass: 2 };

export function worst(a: Severity | "none", b: Severity): Severity {
  if (a === "none") return b;
  return RANK[a] <= RANK[b] ? a : b;
}

/** The status the Results and Cases pages count, with a plain reason for anything not caught. */
export function recordStatus(record: GoldRecord, row: MatchRow | null, graded: boolean): [MatchStatus, string | null] {
  if (!graded) return ["not_assessed", null];
  if (!row) return ["not_assessed", "Not graded in this run."];
  if (row.kind === "presentation") return ["not_assessed", "Depends on layout, video or audio, which the check does not read."];
  if (row.kind === "claim" && !row.unit) {
    return ["not_assessed", record.needs_other_reference ? "FDA relies on a source outside the label." : "Not checkable from the piece and the label alone."];
  }
  if (row.kind === "claim") {
    if (row.caught) return ["caught", null];
    if (row.matched) {
      const verdict = row.verdict ? VERDICT_LABEL[row.verdict].toLowerCase() : "not flagged";
      return ["missed", `Found on the page, but judged ${verdict}.`];
    }
    return ["missed", "No extracted claim matches this text."];
  }
  if (row.caught) return ["caught", null];
  return ["missed", row.any_risk_finding ? "A risk finding was raised, but it does not list this risk." : "No piece level finding lists this risk."];
}

/** Which exhibit holds a piece level finding id, when an omission row carries no exhibit index. */
function exhibitOfPieceFinding(data: CaseFile, findingId: string, prefer: number): number | null {
  const has = (i: number) => data.exhibits[i]?.report.findings.some((f) => f.id === findingId && f.claim_id === null);
  if (has(prefer)) return prefer;
  const i = data.exhibits.findIndex((_, j) => has(j));
  return i >= 0 ? i : null;
}

export function buildModel(data: CaseFile, exhibitIndex: number): CaseModel {
  const exhibit = data.exhibits[exhibitIndex] ?? null;
  const claims = [...(exhibit?.report.claims ?? [])].sort((a, b) => (a.page ?? 0) - (b.page ?? 0) || a.start - b.start);
  const findings = exhibit?.report.findings ?? [];
  const claimById = new Map(claims.map((c) => [c.id, c]));
  const findingById = new Map(findings.map((f) => [f.id, f]));

  const rows = new Map(data.matches.map((m) => [m.record_id, m]));
  const records: RecordInfo[] = data.records.map((record) => {
    const row = rows.get(record.record_id) ?? null;
    const [status, note] = recordStatus(record, row, data.graded);
    let ex: number | null = null;
    if (row?.kind === "claim" && row.claim_id) ex = row.exhibit ?? null;
    else if (row?.kind === "omission" && row.finding_id) ex = row.exhibit ?? exhibitOfPieceFinding(data, row.finding_id, exhibitIndex);
    return { record, row, status, note, exhibit: ex, claimId: row?.kind === "claim" ? (row.claim_id ?? null) : null, findingId: row?.finding_id ?? null };
  });
  const recordById = new Map(records.map((r) => [r.record.record_id, r]));

  const findingsByClaim = new Map<string, Finding[]>();
  for (const f of findings) {
    if (!f.claim_id) continue;
    findingsByClaim.set(f.claim_id, [...(findingsByClaim.get(f.claim_id) ?? []), f]);
  }
  const recordsByClaim = new Map<string, string[]>();
  const recordsByFinding = new Map<string, string[]>();
  for (const r of records) {
    if (r.exhibit !== exhibitIndex) continue;
    if (r.claimId) recordsByClaim.set(r.claimId, [...(recordsByClaim.get(r.claimId) ?? []), r.record.record_id]);
    if (r.findingId) recordsByFinding.set(r.findingId, [...(recordsByFinding.get(r.findingId) ?? []), r.record.record_id]);
  }

  const claimSeverity = new Map<string, Severity | "none">();
  for (const c of claims) {
    let s: Severity | "none" = "none";
    for (const f of findingsByClaim.get(c.id) ?? []) s = worst(s, f.severity);
    claimSeverity.set(c.id, s);
  }

  const position = (f: Finding) => {
    const c = f.claim_id ? claimById.get(f.claim_id) : undefined;
    return c ? (c.page ?? 0) * 1e7 + c.start : 1e12;
  };
  const findingsBySeverity: Record<Severity, Finding[]> = { must_fix: [], review: [], pass: [] };
  for (const f of [...findings].sort((a, b) => position(a) - position(b))) findingsBySeverity[f.severity].push(f);

  const passageById = new Map((data.label_excerpt?.passages ?? []).map((p) => [p.id, p]));
  const sectionById = new Map((data.label_excerpt?.sections ?? []).map((s) => [s.id, s]));
  const citedBy = new Map<string, string[]>();
  const retrievedBy = new Map<string, string[]>();
  const quotesByPassage = new Map<string, string[]>();
  const push = (map: Map<string, string[]>, key: string, value: string) => {
    const list = map.get(key) ?? [];
    if (!list.includes(value)) map.set(key, [...list, value]);
  };
  for (const f of findings) {
    for (const l of f.evidence) {
      if (l.quote) {
        push(citedBy, l.passage_id, f.id);
        push(quotesByPassage, l.passage_id, l.quote);
      } else push(retrievedBy, l.passage_id, f.id);
    }
  }

  return {
    data,
    exhibitIndex,
    exhibit,
    piece: exhibit?.piece ?? null,
    claims,
    findings,
    claimById,
    findingById,
    records,
    recordById,
    findingsByClaim,
    recordsByClaim,
    recordsByFinding,
    claimSeverity,
    findingsBySeverity,
    passageById,
    sectionById,
    citedBy,
    retrievedBy,
    quotesByPassage,
  };
}

export function recordTarget(model: CaseModel, info: RecordInfo): RecordTarget | null {
  if (info.exhibit === null) return null;
  const ex = model.data.exhibits[info.exhibit];
  if (!ex) return null;
  return {
    exhibit: info.exhibit,
    exhibitName: ex.name,
    finding: info.findingId ? (ex.report.findings.find((f) => f.id === info.findingId) ?? null) : null,
    claim: info.claimId ? (ex.report.claims.find((c) => c.id === info.claimId) ?? null) : null,
  };
}

/** Flagged findings on claims that no FDA record names are unconfirmed, not false positives. */
export function isUnconfirmedFlag(model: CaseModel, finding: Finding): boolean {
  if (!finding.claim_id || finding.verdict === "supported" || finding.verdict === "not_assessed") return false;
  return !(model.recordsByClaim.get(finding.claim_id)?.length);
}

export function emptyHighlight(): Highlight {
  return { claims: new Set(), findings: new Set(), records: new Set(), passages: new Set() };
}

export function highlightFor(model: CaseModel, sel: Selection | null): Highlight {
  const h = emptyHighlight();
  if (!sel) return h;
  const addFinding = (fid: string) => {
    const f = model.findingById.get(fid);
    if (!f) return;
    h.findings.add(fid);
    for (const l of f.evidence) if (l.quote) h.passages.add(l.passage_id);
  };
  if (sel.kind === "claim") {
    h.claims.add(sel.id);
    for (const f of model.findingsByClaim.get(sel.id) ?? []) addFinding(f.id);
    for (const r of model.recordsByClaim.get(sel.id) ?? []) h.records.add(r);
  } else if (sel.kind === "finding") {
    addFinding(sel.id);
    const f = model.findingById.get(sel.id);
    if (f?.claim_id) {
      h.claims.add(f.claim_id);
      for (const r of model.recordsByClaim.get(f.claim_id) ?? []) h.records.add(r);
    }
    for (const r of model.recordsByFinding.get(sel.id) ?? []) h.records.add(r);
  } else {
    h.records.add(sel.id);
    const info = model.recordById.get(sel.id);
    if (info && info.exhibit === model.exhibitIndex) {
      if (info.claimId) {
        h.claims.add(info.claimId);
        for (const f of model.findingsByClaim.get(info.claimId) ?? []) addFinding(f.id);
      }
      if (info.findingId) addFinding(info.findingId);
    }
  }
  return h;
}

/** The claim to bring into view for a selection. */
export function focusClaim(model: CaseModel, sel: Selection | null): string | null {
  if (!sel) return null;
  if (sel.kind === "claim") return sel.id;
  if (sel.kind === "finding") return model.findingById.get(sel.id)?.claim_id ?? null;
  const info = model.recordById.get(sel.id);
  return info && info.exhibit === model.exhibitIndex ? info.claimId : null;
}

export function primaryFinding(model: CaseModel, claimId: string): Finding | null {
  const list = model.findingsByClaim.get(claimId) ?? [];
  return [...list].sort((a, b) => RANK[a.severity] - RANK[b.severity])[0] ?? null;
}

export function recordShortLabel(record: GoldRecord): string {
  const m = /#r(\d+)$/.exec(record.record_id);
  return m ? `Record ${m[1]}` : record.record_id;
}

export function claimLabel(claimId: string): string {
  return `Claim ${claimNumber(claimId)}`;
}
