/**
 * Rules mode claim extraction, ported from precheck/agent/extract.py (patterns from generated/python.ts)
 * and piece_from_text from precheck/pieces/loader.py. Pasted copy becomes a one page piece with one
 * block per line; sentence like units that carry a claim cue become claims.
 */
import type { BBox, Claim, ClaimKind, Piece, TextBlock } from "../data/types";
import { EXTRACT } from "./generated/python";
import { fromSpec, re } from "./regex";
import { normalizeWs } from "./text";

const LINE_BREAKS = /\r\n|[\n\r\v\f\x1c-\x1e\x85\u2028\u2029]/;

/** One page piece from plain text, one block per non empty line (precheck.pieces.loader.piece_from_text). */
export function pieceFromText(text: string, filename = "pasted.txt"): Piece {
  const lines = text.split(LINE_BREAKS).map(normalizeWs).filter(Boolean);
  const blocks: TextBlock[] = lines.map((line, n) => ({
    id: `b0-${n}`,
    page: 0,
    bbox: [36.0, 36.0 + 14 * n, Math.min(576.0, 36.0 + 6 * line.length), 48.0 + 14 * n] as BBox,
    text: line,
    source: "text_layer",
    confidence: null,
  }));
  const spans: [string, number, number][] = [];
  let pos = 0;
  blocks.forEach((b, i) => {
    if (i > 0) pos += 1;
    spans.push([b.id, pos, pos + b.text.length]);
    pos += b.text.length;
  });
  return {
    id: "pasted",
    filename,
    media_type: "text/plain",
    pages: [{ index: 0, width: 612.0, height: Math.max(792.0, 72.0 + 14 * lines.length), source: "text_layer", image: null }],
    blocks,
    text: lines.join("\n"),
    block_spans: spans,
  };
}

function isLower(ch: string): boolean {
  return ch.length > 0 && ch === ch.toLowerCase() && ch !== ch.toUpperCase();
}

function isDigit(ch: string): boolean {
  return /^[0-9\u00b2\u00b3\u00b9\u2070-\u2079]/.test(ch);
}

/** (start, end) offsets of sentence like units, stopping at safety and indication blocks. */
export function sentences(piece: Piece): [number, number][] {
  const out: [number, number][] = [];
  const text = piece.text;
  const pages = new Map(piece.blocks.map((b) => [b.id, b.page]));
  const byPage = new Map<number, [number, number][]>();
  for (const [bid, s, e] of piece.block_spans) {
    const page = pages.get(bid) ?? 0;
    byPage.set(page, [...(byPage.get(page) ?? []), [s, e]]);
  }
  const isi = fromSpec(EXTRACT.ISI_HEADING);
  const openEnding = fromSpec(EXTRACT.OPEN_ENDING);
  for (const spans of byPage.values()) {
    let unitStart: number | null = null;
    let unitEnd = 0;
    for (const [s, e] of spans) {
      const line = text.slice(s, e);
      if (isi.test(line.trim())) break;
      if (unitStart !== null) {
        const prev = text.slice(unitStart, unitEnd).trimEnd();
        const first = line.slice(0, 1);
        const continues =
          !/[.!?:]$/.test(prev) && (isLower(first) || (isDigit(first) && openEnding.test(prev)));
        if (!continues) {
          out.push([unitStart, unitEnd]);
          unitStart = null;
        }
      }
      if (unitStart === null) unitStart = s;
      unitEnd = e;
    }
    if (unitStart !== null) out.push([unitStart, unitEnd]);
  }
  const split: [number, number][] = [];
  for (const [s, e] of out) {
    let cursor = s;
    for (const m of text.slice(s, e).matchAll(/(?<=[.!?])\s+(?=[A-Z])/g)) {
      split.push([cursor, s + (m.index ?? 0)]);
      cursor = s + (m.index ?? 0) + m[0].length;
    }
    split.push([cursor, e]);
  }
  return split;
}

export function guessKind(sentence: string): ClaimKind {
  const s = sentence.toLowerCase();
  if (re("\\b(?:vs\\.?|versus|compared|superior|better than|only|first)\\b", "").test(s)) return "comparative";
  if (re("\\b(?:safe\\w*|tolerat\\w*|side effects?|adverse)\\b", "").test(s)) return "safety";
  if (re("\\b(?:dose|dosing|mg)\\b", "").test(s)) return "dosing";
  if (re("\\b(?:injection|infusion|pill|once|daily|weekly|monthly|at home)\\b", "").test(s)) return "administration";
  if (re("\\b(?:quality of life|feel|everyday|daily life|symptoms?)\\b", "").test(s)) return "quality_of_life";
  if (re("\\d|%|respon|remission|improv|reduc|effective", "").test(s)) return "efficacy";
  return "other";
}

export function extractRules(piece: Piece): [number, number, ClaimKind][] {
  const boilerplate = fromSpec(EXTRACT.BOILERPLATE);
  const cues = fromSpec(EXTRACT.CUES);
  const out: [number, number, ClaimKind][] = [];
  for (const [s, e] of sentences(piece)) {
    const sentence = normalizeWs(piece.text.slice(s, e));
    const words = sentence.split(/\s+/).filter(Boolean).length;
    if (words < 4 || words > 60 || boilerplate.test(sentence) || !cues.test(sentence)) continue;
    out.push([s, e, guessKind(sentence)]);
  }
  return out;
}

function union(boxes: BBox[]): BBox {
  return [
    Math.min(...boxes.map((b) => b[0])),
    Math.min(...boxes.map((b) => b[1])),
    Math.max(...boxes.map((b) => b[2])),
    Math.max(...boxes.map((b) => b[3])),
  ];
}

/** Claims from offsets with the page of the first block they touch and the union box on that page. */
export function claimsFromOffsets(piece: Piece, spans: [number, number, ClaimKind][]): Claim[] {
  const blocks = new Map(piece.blocks.map((b) => [b.id, b]));
  return [...spans]
    .sort((a, b) => a[0] - b[0] || a[1] - b[1])
    .map(([s, e, kind], i) => {
      const touched = piece.block_spans.filter(([, bs, be]) => bs < e && be > s).map(([bid]) => blocks.get(bid)!);
      const page = touched.length ? touched[0].page : null;
      const boxes = touched.filter((b) => b.page === page).map((b) => b.bbox);
      const bbox = boxes.length ? (union(boxes).map((v) => Math.round(v * 100) / 100) as BBox) : null;
      return { id: `c${i + 1}`, text: normalizeWs(piece.text.slice(s, e)), start: s, end: e, page, bbox, kind };
    });
}
