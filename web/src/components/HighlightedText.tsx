import { findVerbatim } from "@/lib/precheck/text";

/**
 * Text with every quote marked where it occurs verbatim (after folding quotes, dashes, case and
 * whitespace, the same rule the verify step uses). Quotes that cannot be found are ignored.
 */
export function HighlightedText({ text, quotes }: { text: string; quotes: (string | null | undefined)[] }) {
  const spans: [number, number][] = [];
  for (const q of quotes) {
    if (!q) continue;
    const span = findVerbatim(text, q);
    if (span) spans.push(span);
  }
  spans.sort((a, b) => a[0] - b[0]);
  const merged: [number, number][] = [];
  for (const s of spans) {
    const last = merged[merged.length - 1];
    if (last && s[0] <= last[1]) last[1] = Math.max(last[1], s[1]);
    else merged.push([s[0], s[1]]);
  }
  if (merged.length === 0) return <>{text}</>;
  const out: React.ReactNode[] = [];
  let pos = 0;
  merged.forEach(([a, b], i) => {
    if (a > pos) out.push(text.slice(pos, a));
    out.push(<mark key={i}>{text.slice(a, b)}</mark>);
    pos = b;
  });
  if (pos < text.length) out.push(text.slice(pos));
  return <>{out}</>;
}
