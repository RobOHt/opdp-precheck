/**
 * Build time data loaders. They read web/public/data/*.json from disk while `next build`
 * prerenders the pages, so the exported HTML already contains the data.
 *
 * Server only: this file uses node:fs. Client components get data as props, and the lazy label
 * viewer uses ./browser.ts.
 */
import { existsSync, readFileSync } from "node:fs";
import path from "node:path";
import { DATA_FILES } from "./paths";
import type { CaseFile, CaseIndex, Label, Results } from "./types";
import { validateCase, validateIndex, validateLabel, validateResults } from "./validate";

/** web/public/data, or PRECHECK_WEB_DATA_DIR when set (to build or test against another export). */
export function dataDir(): string {
  return process.env.PRECHECK_WEB_DATA_DIR ?? path.join(process.cwd(), "public", "data");
}

function readJson(relative: string): unknown {
  const full = path.join(dataDir(), relative);
  let text: string;
  try {
    text = readFileSync(full, "utf8");
  } catch (err) {
    throw new Error(`Cannot read data file ${relative} (${full}): ${(err as Error).message}`);
  }
  try {
    return JSON.parse(text);
  } catch (err) {
    throw new Error(`Data file ${relative} is not valid JSON: ${(err as Error).message}`);
  }
}

const cache = new Map<string, unknown>();

function cached<T>(key: string, load: () => T): T {
  if (!cache.has(key)) cache.set(key, load());
  return cache.get(key) as T;
}

export function loadIndex(): CaseIndex {
  return cached(DATA_FILES.index, () => {
    const index = validateIndex(DATA_FILES.index, readJson(DATA_FILES.index));
    // newest letters first
    return { ...index, cases: [...index.cases].sort((a, b) => b.date.localeCompare(a.date)) };
  });
}

export function loadCase(letterId: string): CaseFile {
  const rel = DATA_FILES.caseFile(letterId);
  return cached(rel, () => validateCase(rel, readJson(rel)));
}

export function loadResults(): Results | null {
  const rel = DATA_FILES.results;
  if (!existsSync(path.join(dataDir(), rel))) return null;
  return cached(rel, () => validateResults(rel, readJson(rel)));
}

export function loadLabel(setid: string, version: number): Label | null {
  const rel = DATA_FILES.labelFile(setid, version);
  if (!existsSync(path.join(dataDir(), rel))) return null;
  return cached(rel, () => validateLabel(rel, readJson(rel)));
}

/** True when the label file for a case exists, so the page can offer the full label viewer. */
export function hasLabelFile(setid: string, version: number): boolean {
  return existsSync(path.join(dataDir(), DATA_FILES.labelFile(setid, version)));
}

/** Clear the in-process cache (tests). */
export function clearDataCache(): void {
  cache.clear();
}
