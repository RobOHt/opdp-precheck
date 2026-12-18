/**
 * The two judge runs side by side (results.json "compare": the primary run first), and the plain
 * sentences that state the recall against precision trade from the numbers.
 */
import type { CompareRow, Results } from "./data/types";
import { formatUsd, modelName } from "./format";

export interface ComparedRun {
  name: string;
  run: string;
  primary: boolean;
  row: CompareRow;
}

export function comparedRuns(results: Results): ComparedRun[] {
  return (results.compare?.runs ?? []).map((row, i) => ({ name: modelName(row.model), run: row.run_name, primary: i === 0, row }));
}

function count(n: number | undefined | null): number {
  return n ?? 0;
}

export interface Trade {
  kind: "recall" | "omissions" | "precision" | "cost";
  text: string;
}

/** "Claude Haiku 5.5 catches 7 more of the 156 FDA cited claims." and so on, one sentence per trade. */
export function tradeSentences(a: ComparedRun, b: ComparedRun): string[] {
  return trades(a, b).map((t) => t.text);
}

export function trades(a: ComparedRun, b: ComparedRun): Trade[] {
  const out: Trade[] = [];
  const push = (kind: Trade["kind"], text: string) => out.push({ kind, text });
  const ra = a.row;
  const rb = b.row;

  const ca = count(ra.claims_caught);
  const cb = count(rb.claims_caught);
  if (ca === cb) push("recall", `Both catch ${ca} of the ${ra.claim_units} FDA cited claims.`);
  else push("recall", `${ca > cb ? a.name : b.name} catches ${Math.abs(ca - cb)} more of the ${ra.claim_units} FDA cited claims.`);

  const oa = count(ra.omissions_caught);
  const ob = count(rb.omissions_caught);
  if (oa === ob) push("omissions", `Both catch ${oa} of the ${count(ra.omission_units)} omissions.`);
  else push("omissions", `${oa > ob ? a.name : b.name} catches ${Math.abs(oa - ob)} more of the ${count(ra.omission_units)} omissions.`);

  const pa = count(ra.controls_supported_pass);
  const pb = count(rb.controls_supported_pass);
  const ma = ra.must_fix_per_piece ?? 0;
  const mb = rb.must_fix_per_piece ?? 0;
  const controls = pa === pb ? null : { who: pa > pb ? a : b, d: Math.abs(pa - pb) };
  const mustFix = Math.abs(ma - mb) < 0.05 ? null : { who: ma < mb ? a : b, d: Math.abs(ma - mb) };
  if (controls && mustFix && controls.who === mustFix.who) {
    push(
      "precision",
      `${controls.who.name} passes ${controls.d} more of the ${count(ra.controls_n)} controls and raises ${mustFix.d.toFixed(1)} fewer must fix findings per piece.`,
    );
  } else {
    if (controls) push("precision", `${controls.who.name} passes ${controls.d} more of the ${count(ra.controls_n)} controls.`);
    else push("precision", `Both pass ${pa} of the ${count(ra.controls_n)} controls.`);
    if (mustFix) push("precision", `${mustFix.who.name} raises ${mustFix.d.toFixed(1)} fewer must fix findings per piece.`);
  }

  if (ra.cost_usd && rb.cost_usd && ra.cost_usd !== rb.cost_usd) {
    const [hi, lo] = ra.cost_usd > rb.cost_usd ? [a, b] : [b, a];
    const ratio = (hi.row.cost_usd as number) / (lo.row.cost_usd as number);
    push(
      "cost",
      `${hi.name} costs about ${ratio.toFixed(ratio < 10 ? 1 : 0)} times as much (${formatUsd(hi.row.cost_usd)} against ${formatUsd(lo.row.cost_usd)} for the ${ra.pieces} pieces).`,
    );
  }
  return out;
}

/** Which of two values is better: "a", "b" or null when equal. */
export function better(a: number | null | undefined, b: number | null | undefined, higherIsBetter: boolean): "a" | "b" | null {
  if (a === null || a === undefined || b === null || b === undefined || a === b) return null;
  return a > b === higherIsBetter ? "a" : "b";
}
