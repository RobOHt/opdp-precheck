/**
 * Number anchored retrieval, port of precheck/checks/anchors.py: label passages that state a claim's own
 * figures or name its trial join what the judge sees, so "needs another reference" means the fact is
 * really absent from the label. Constants and the trial name pattern come from generated/python.ts.
 */
import { ANCHORS } from "./generated/python";
import type { LabelFacts } from "./measures";
import { states } from "./measures";
import { extract } from "./numbers";
import { globalFromSpec } from "./regex";

const STRONG = new Set<string>(ANCHORS.STRONG);

/** Trial names as labels print them (AGAVE-201, CheckMate-067, Study 2), unique, in order. */
export function trialNames(text: string): string[] {
  return [...new Set([...text.matchAll(globalFromSpec(ANCHORS.TRIAL))].map((m) => m[0]))];
}

interface Score {
  /** distinct claim figures (and trial names) the passage states */
  hits: number;
  /** of those, how many are stated in at most COMMON passages */
  rare: number;
  /** rare and not a bare count */
  rareStrong: number;
  /** sum of 1 / number of passages stating each figure */
  rarity: number;
}

function add(score: Score, holders: number, strong: boolean): void {
  const rare = holders <= ANCHORS.COMMON;
  score.hits += 1;
  score.rare += rare ? 1 : 0;
  score.rareStrong += rare && strong ? 1 : 0;
  score.rarity += 1 / holders;
}

/** A passage needs a rare percent, time, dose or trial name, or a rare figure with another, or three figures. */
function qualifies(s: Score): boolean {
  return s.rareStrong > 0 || (s.rare > 0 && s.hits >= 2) || s.hits >= 3;
}

/** Ids of up to `limit` label passages that state the claim's figures or name its trial, best first. */
export function anchorPassages(
  claim: string,
  label: LabelFacts,
  exclude: Iterable<string> = [],
  limit: number = ANCHORS.MAX_ANCHORS,
): string[] {
  const facts = extract(claim);
  const names = trialNames(claim);
  if (facts.length === 0 && names.length === 0) return [];
  const scores = new Map<string, Score>();
  const score = (pid: string) => {
    let s = scores.get(pid);
    if (!s) {
      s = { hits: 0, rare: 0, rareStrong: 0, rarity: 0 };
      scores.set(pid, s);
    }
    return s;
  };
  for (const fact of facts) {
    const holders = label.passages.filter((p) => states(p, fact)).map((p) => p.passageId);
    if (holders.length > 0 && holders.length <= ANCHORS.CAP) {
      for (const pid of holders) add(score(pid), holders.length, STRONG.has(fact.kind));
    }
  }
  for (const name of names) {
    const holders = label.passages.filter((p) => p.text.includes(name)).map((p) => p.passageId);
    if (holders.length > 0 && holders.length <= ANCHORS.COMMON) {
      for (const pid of holders) add(score(pid), holders.length, true);
    }
  }
  const excluded = new Set(exclude);
  const order = new Map(label.passages.map((p, n) => [p.passageId, n]));
  const share = (pid: string) => (scores.get(pid) as Score).hits / Math.max(1, label.byId.get(pid)?.numbers.size ?? 0);
  return [...scores.entries()]
    .filter(([pid, s]) => !excluded.has(pid) && qualifies(s))
    .map(([pid]) => pid)
    .sort((a, b) => {
      const sa = scores.get(a) as Score;
      const sb = scores.get(b) as Score;
      return sb.hits - sa.hits || share(b) - share(a) || sb.rarity - sa.rarity || (order.get(a) ?? 0) - (order.get(b) ?? 0);
    })
    .slice(0, limit);
}
