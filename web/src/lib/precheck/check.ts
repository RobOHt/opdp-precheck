/**
 * The in-browser check on pasted copy: rules mode extraction, label search and the measurement checks,
 * each a port of the Python pipeline step. claimContext is the core's retrieve and measure nodes
 * (precheck/agent/graph.py) for one claim. The judge (judge.ts) runs on top when the user has a key.
 */
import type { Claim, Label, Measurement, Passage, Piece } from "../data/types";
import { anchorPassages } from "./anchors";
import { RETRIEVAL } from "./generated/python";
import type { ClaimContext } from "./judgePrompt";
import { LabelIndex, type Hit } from "./labelIndex";
import { labelFacts, runMeasurements, type LabelFacts } from "./measures";
import { claimsFromOffsets, extractRules, pieceFromText } from "./rules";

export type CheckLabel = Pick<Label, "setid" | "version" | "brand" | "generic" | "sections" | "passages">;

export interface LocalClaimResult {
  claim: Claim;
  hits: Hit[];
  measurements: Measurement[];
  related: string[];
  /** passages that state the claim's figures or name its trial (the first of related) */
  anchors: string[];
  /** lead paragraphs of the linked passages' sections */
  context: string[];
  flags: number;
}

/** A claim context with the anchored passages kept apart, for display. */
export type CheckedClaim = ClaimContext & { anchors: string[] };

export interface LocalCheck {
  piece: Piece;
  results: LocalClaimResult[];
  contexts: ClaimContext[];
}

export const MAX_CLAIMS = 40;

/**
 * graph.retrieve then graph.measure for one claim: the top passages (long claims also searched part by
 * part), passages anchored by the claim's figures or trial name, the measurement checks over both, the
 * related passages the judge is shown besides the hits, and the lead paragraphs of their sections.
 */
export function claimContext(claim: Claim, index: LabelIndex, facts: LabelFacts, passages: Map<string, Passage>): CheckedClaim {
  const hits = index.searchClaim(claim.text, RETRIEVAL.TOP_K);
  const retrieved = hits.map((h) => h.passage.id);
  const anchors = anchorPassages(claim.text, facts, retrieved);
  const linked = [...retrieved, ...anchors];
  const ctx = {
    passages: linked.map((pid) => passages.get(pid)?.text ?? ""),
    passageIds: linked,
    label: facts,
    related: [] as string[],
  };
  const measurements = runMeasurements(claim.text, ctx);
  const related = [...new Set([...anchors, ...ctx.related.filter((pid) => !retrieved.includes(pid))])];
  // what a table row or sentence is about is often said once at the top of its section
  const context = index.leadPassages([...new Set([...retrieved, ...related])]);
  return { claim, hits, measurements, related, context, more: [], anchors };
}

export function runLocalCheck(copy: string, label: CheckLabel): LocalCheck {
  const piece = pieceFromText(copy);
  const claims = claimsFromOffsets(piece, extractRules(piece)).slice(0, MAX_CLAIMS);
  const index = new LabelIndex(label);
  const facts = labelFacts(label);
  const passages = new Map(label.passages.map((p) => [p.id, p]));
  const contexts = claims.map((claim) => claimContext(claim, index, facts, passages));
  const results = contexts.map((c) => ({ ...c, flags: c.measurements.filter((m) => m.status === "flag").length }));
  return { piece, results, contexts };
}
