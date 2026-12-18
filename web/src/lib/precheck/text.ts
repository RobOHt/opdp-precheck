/**
 * Port of precheck/text.py: `fold`, the canonical form for verbatim comparisons (compatibility
 * forms, curly quotes and dashes to ASCII, trademark signs and soft hyphens removed, whitespace
 * collapsed, case folded), and `containsVerbatim`, which the verify step uses for evidence quotes.
 */

const QUOTES: Record<string, string> = {
  "\u2018": "'", "\u2019": "'", "\u201a": "'", "\u201b": "'", "\u2032": "'",
  "\u201c": '"', "\u201d": '"', "\u201e": '"', "\u2033": '"', "\u00ab": '"', "\u00bb": '"',
};
const DASHES: Record<string, string> = {
  "\u2010": "-", "\u2011": "-", "\u2012": "-", "\u2013": "-", "\u2014": "-", "\u2015": "-", "\u2212": "-",
};
// Removed entirely: soft hyphen, trademark, registered, copyright, service mark, zero width characters.
const DROPPED = new Set(["\u00ad", "\u2122", "\u00ae", "\u00a9", "\u2120", "\u200b", "\u200c", "\u200d", "\ufeff"]);

/** Collapse every run of whitespace to one space and strip the ends. */
export function normalizeWs(text: string): string {
  return (text ?? "").replace(/\s+/g, " ").trim();
}

/** JavaScript has no casefold; lowercase plus the common full case folds. */
function casefold(s: string): string {
  return s.toLowerCase().replace(/\u00df/g, "ss").replace(/\u03c2/g, "\u03c3");
}

function foldChar(ch: string): string {
  if (DROPPED.has(ch)) return "";
  const mapped = QUOTES[ch] ?? DASHES[ch];
  if (mapped !== undefined) return mapped;
  if (/\s/.test(ch)) return " ";
  return casefold(ch.normalize("NFKC"));
}

export function fold(text: string): string {
  const out: string[] = [];
  for (const ch of text ?? "") {
    for (const c of foldChar(ch)) {
      if (c === " " && (out.length === 0 || out[out.length - 1] === " ")) continue;
      out.push(c);
    }
  }
  while (out.length && out[out.length - 1] === " ") out.pop();
  return out.join("");
}

/** True if `needle` appears in `haystack` after folding both. */
export function containsVerbatim(haystack: string, needle: string): boolean {
  const f = fold(needle);
  return f.length > 0 && fold(haystack).includes(f);
}

/**
 * Port of FoldedText.find: locate `needle` in `haystack` after folding both, and return the span
 * in the original haystack (half open), or null.
 */
export function findVerbatim(haystack: string, needle: string): [number, number] | null {
  const target = fold(needle);
  if (!target) return null;
  const chars: string[] = [];
  const src: number[] = [];
  let i = 0;
  for (const ch of haystack) {
    for (const c of foldChar(ch)) {
      if (c === " " && (chars.length === 0 || chars[chars.length - 1] === " ")) continue;
      chars.push(c);
      src.push(i);
    }
    i += ch.length;
  }
  while (chars.length && chars[chars.length - 1] === " ") {
    chars.pop();
    src.pop();
  }
  const folded = chars.join("");
  const pos = folded.indexOf(target);
  if (pos < 0) return null;
  const last = src[pos + target.length - 1];
  const lastChar = haystack.codePointAt(last) ?? 0;
  return [src[pos], last + (lastChar > 0xffff ? 2 : 1)];
}
