const MONTHS = [
  "January",
  "February",
  "March",
  "April",
  "May",
  "June",
  "July",
  "August",
  "September",
  "October",
  "November",
  "December",
];

/** "2026-04-22" or "20260422" to "April 22, 2026". Returns the input when it does not parse. */
export function formatDate(value: string | null | undefined): string {
  if (!value) return "";
  const m = /^(\d{4})-?(\d{2})-?(\d{2})/.exec(value);
  if (!m) return value;
  const month = MONTHS[Number(m[2]) - 1];
  if (!month) return value;
  return `${month} ${Number(m[3])}, ${m[1]}`;
}

/** "2026-04-22" to "Apr 2026". */
export function formatMonthYear(value: string): string {
  const m = /^(\d{4})-?(\d{2})/.exec(value);
  if (!m) return value;
  const month = MONTHS[Number(m[2]) - 1];
  return month ? `${month.slice(0, 3)} ${m[1]}` : value;
}

/** 0.6234 to "62%". */
export function formatPercent(value: number | null | undefined, digits = 0): string {
  if (value === null || value === undefined || Number.isNaN(value)) return "n/a";
  return `${(value * 100).toFixed(digits)}%`;
}

export function formatCount(n: number): string {
  return n.toLocaleString("en-US");
}

export function formatDuration(ms: number | null | undefined): string {
  if (ms === null || ms === undefined) return "n/a";
  if (ms < 1000) return `${ms} ms`;
  const s = ms / 1000;
  if (s < 60) return `${s.toFixed(s < 10 ? 1 : 0)} s`;
  const m = Math.floor(s / 60);
  return `${m} min ${Math.round(s - m * 60)} s`;
}

export function formatUsd(v: number | null | undefined): string {
  if (v === null || v === undefined) return "n/a";
  if (v < 0.01) return `$${v.toFixed(4)}`;
  return `$${v.toFixed(2)}`;
}

/** "c12" to "12". */
export function claimNumber(claimId: string): string {
  const m = /(\d+)$/.exec(claimId);
  return m ? m[1] : claimId;
}

/** First letter upper case, for data values that start a sentence ("consumer webpages"). */
export function capitalize(s: string): string {
  return s ? s[0].toUpperCase() + s.slice(1) : s;
}

/** The first sentence of a note (scope notes can carry provenance after the reason). */
export function firstSentence(s: string): string {
  const t = s.trim();
  const i = t.search(/[.!?](\s|$)/);
  return i >= 0 ? t.slice(0, i + 1) : t;
}

/** Pluralize a simple English noun. */
export function plural(n: number, one: string, many = `${one}s`): string {
  return `${n} ${n === 1 ? one : many}`;
}

/** "claude-sonnet-5-5" to "Claude Sonnet 5.5"; other ids unchanged. */
export function modelName(id: string | null | undefined): string {
  if (!id) return "No model";
  const m = /^claude-([a-z]+)-(\d+(?:-\d+)*)$/.exec(id);
  if (!m) return id;
  return `Claude ${m[1][0].toUpperCase()}${m[1].slice(1)} ${m[2].replace(/-/g, ".")}`;
}
