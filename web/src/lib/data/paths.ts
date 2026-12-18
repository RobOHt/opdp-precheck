/**
 * File layout of web/public/data (DESIGN.md section 8) and URL helpers.
 * Safe to import from server and client code.
 */

/** "/opdp-precheck" in production builds, set once in next.config.ts. */
export const BASE_PATH: string = process.env.NEXT_PUBLIC_BASE_PATH ?? "";

/** Data file locations, relative to web/public/data/. */
export const DATA_FILES = {
  index: "index.json",
  results: "results.json",
  parity: "parity.json",
  caseFile: (letterId: string) => `cases/${letterId}.json`,
  labelFile: (setid: string, version: number) => `labels/${setid}-v${version}.json`,
} as const;

/** URL of a file under public/ (adds the base path). */
export function assetUrl(relativePath: string): string {
  const clean = relativePath.replace(/^\/+/, "");
  return `${BASE_PATH}/${clean}`;
}

/** URL of a file under public/data/. Paths inside data files (page images) are relative to it. */
export function dataUrl(relativePath: string): string {
  return assetUrl(`data/${relativePath.replace(/^\/+/, "")}`);
}

/** DailyMed page for a label set id (current version, with its version history). */
export function dailyMedSetUrl(setid: string): string {
  return `https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=${encodeURIComponent(setid)}`;
}

/** DailyMed label archive for a set id: every published version with its date. */
export function dailyMedHistoryUrl(setid: string): string {
  return `https://dailymed.nlm.nih.gov/dailymed/archives/index.cfm?query=${encodeURIComponent(setid)}`;
}

/** URL of a page image from PageInfo.image: relative to the data folder, or repository relative. */
export function pageImageUrl(image: string): string {
  if (/^https?:\/\//.test(image)) return image;
  const rel = image.replace(/^\/+/, "").replace(/^web\/public\//, "");
  return rel.startsWith("data/") ? assetUrl(rel) : dataUrl(rel);
}
