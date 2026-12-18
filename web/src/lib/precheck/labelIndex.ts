/**
 * Search a label's passages, port of precheck/retrieve/index.py (BM25 only; the browser has no
 * embedder). Each passage is indexed with the titles of its section and the sections above it, and the
 * product's own brand and generic names are dropped from queries.
 */
import type { Label, Passage } from "../data/types";
import { BM25 } from "./bm25";
import { RETRIEVAL } from "./generated/python";
import { fromSpec, globalFromSpec } from "./regex";
import { ancestors, sectionById } from "./spl";
import { tokenize } from "./tokenize";

export interface Hit {
  passage: Passage;
  score: number;
  rank: number;
}

export type SearchableLabel = Pick<Label, "sections" | "passages" | "brand" | "generic">;

/** Section id -> its title preceded by the titles of its ancestors. */
export function sectionPathTitles(label: Pick<Label, "sections">): Record<string, string> {
  const byId = sectionById(label);
  const out: Record<string, string> = {};
  for (const section of label.sections) {
    const chain = ancestors(label, section.id)
      .reverse()
      .filter((a) => byId.has(a))
      .map((a) => byId.get(a)!.title);
    // dict.fromkeys in Python: a title repeated down the chain is said once
    out[section.id] = [...new Set([...chain, section.title])].filter(Boolean).join(" ");
  }
  return out;
}

const PART_BREAK = fromSpec(RETRIEVAL.PART_BREAK);

function words(text: string): string[] {
  return text.split(/\s+/).filter(Boolean);
}

/** The sentences (and semicolon or colon separated clauses) of a long claim, each at least 4 words. */
export function claimParts(text: string): string[] {
  if (words(text).length < RETRIEVAL.LONG_CLAIM_WORDS) return [];
  return text.split(new RegExp(PART_BREAK.source, PART_BREAK.flags)).filter((part) => words(part).length >= 4);
}

const CLAUSE_BREAK = fromSpec(RETRIEVAL.CLAUSE_BREAK);

/**
 * The smaller statements in a claim, down to list items ("pancreatitis, gallbladder problems, ..."), each
 * with at least two words of three letters or more (claim_clauses).
 */
export function claimClauses(text: string): string[] {
  const clauses = text
    .split(new RegExp(CLAUSE_BREAK.source, CLAUSE_BREAK.flags))
    .filter(Boolean)
    .map((part) => part.replace(/^[ ,.;:]+|[ ,.;:]+$/g, ""));
  return [...new Set(clauses.filter((c) => [...c.matchAll(globalFromSpec(RETRIEVAL.WORD))].length >= 2))];
}

/** Python round(x, 6) for display parity (half to even only matters for exact binary ties). */
export function round6(x: number): number {
  return Math.round(x * 1e6) / 1e6;
}

export class LabelIndex {
  readonly label: SearchableLabel;
  readonly titles: Map<string, string>;
  readonly passages: Passage[];
  readonly byId: Map<string, Passage>;
  readonly nameTokens: ReadonlySet<string>;
  private readonly bm25: BM25;
  private leadsBySection: Map<string, string[]> | null = null;

  constructor(label: SearchableLabel, kinds: readonly string[] = RETRIEVAL.DEFAULT_KINDS) {
    this.label = label;
    this.titles = new Map(label.sections.map((s) => [s.id, s.title]));
    const paths = sectionPathTitles(label);
    this.passages = label.passages.filter((p) => kinds.includes(p.kind));
    this.byId = new Map(label.passages.map((p) => [p.id, p]));
    this.nameTokens = new Set(tokenize(`${label.brand} ${label.generic ?? ""}`));
    this.bm25 = new BM25(this.passages.map((p) => tokenize(`${paths[p.section_id] ?? ""} ${p.text}`)));
  }

  queryTokens(text: string): string[] {
    return tokenize(text).filter((t) => !this.nameTokens.has(t));
  }

  search(text: string, k: number = RETRIEVAL.TOP_K): Hit[] {
    const lexical = this.bm25.top(this.queryTokens(text), RETRIEVAL.CANDIDATES);
    return lexical.slice(0, k).map(([i, score], n) => ({ passage: this.passages[i], score: round6(score), rank: n + 1 }));
  }

  /**
   * Top passages for a claim. A long claim that makes several statements is also searched one part at a
   * time, and the parts' best passages are added in turn (up to CLAIM_LIMIT), as LabelIndex.search_claim.
   */
  searchClaim(text: string, k: number = RETRIEVAL.TOP_K): Hit[] {
    const hits = this.search(text, k);
    const parts = claimParts(text);
    if (parts.length < 2) return hits;
    const seen = new Set(hits.map((h) => h.passage.id));
    const found = [...hits];
    const perPart = parts.map((part) => this.search(part, RETRIEVAL.PART_K));
    for (let rank = 0; rank < RETRIEVAL.PART_K; rank++) {
      for (const partHits of perPart) {
        if (found.length >= RETRIEVAL.CLAIM_LIMIT) break;
        if (rank < partHits.length && !seen.has(partHits[rank].passage.id)) {
          seen.add(partHits[rank].passage.id);
          found.push(partHits[rank]);
        }
      }
    }
    return found.map((h, n) => ({ passage: h.passage, score: h.score, rank: n + 1 }));
  }

  /**
   * A second look for a claim the label seemed not to support: each clause and list item searched on its
   * own, the best new passages of each taken in turn, up to `limit` (search_clauses).
   */
  searchClauses(text: string, exclude: Iterable<string> = [], k: number = RETRIEVAL.CLAUSE_K, limit: number = RETRIEVAL.CLAUSE_LIMIT): Hit[] {
    const seen = new Set(exclude);
    const found: Hit[] = [];
    const perClause = claimClauses(text).map((clause) => this.search(clause, k));
    for (let rank = 0; rank < k; rank++) {
      for (const clauseHits of perClause) {
        if (found.length >= limit) break;
        if (rank < clauseHits.length && !seen.has(clauseHits[rank].passage.id)) {
          seen.add(clauseHits[rank].passage.id);
          found.push(clauseHits[rank]);
        }
      }
    }
    return found;
  }

  /**
   * The first paragraphs of the sections the given passages come from, in their order: what a table row or
   * a sentence is about is often said once at the top of its section (lead_passages). Highlights are
   * skipped; passages already given are not repeated.
   */
  leadPassages(ids: string[], perSection: number = RETRIEVAL.LEAD_PER_SECTION, limit: number = RETRIEVAL.LEAD_LIMIT): string[] {
    if (!this.leadsBySection) {
      this.leadsBySection = new Map();
      for (const p of this.label.passages) {
        if (p.kind === "paragraph") this.leadsBySection.set(p.section_id, [...(this.leadsBySection.get(p.section_id) ?? []), p.id]);
      }
    }
    const given = new Set(ids);
    const out: string[] = [];
    for (const pid of ids) {
      const passage = this.byId.get(pid);
      if (!passage || passage.kind === "highlights") continue;
      for (const lead of (this.leadsBySection.get(passage.section_id) ?? []).slice(0, perSection)) {
        if (!given.has(lead) && !out.includes(lead)) out.push(lead);
      }
      if (out.length >= limit) break;
    }
    return out.slice(0, limit);
  }
}
