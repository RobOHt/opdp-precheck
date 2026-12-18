/**
 * Types for every data file the site reads. The section 3 models mirror precheck/models.py
 * (docs/DESIGN.md section 3) field for field. The web files (index.json, cases/<id>.json,
 * results.json, vault/...) are written by web/scripts/export_data.py from an evaluation run; their
 * shapes are documented in web/README.md.
 */

// ---------------------------------------------------------------- 3.1 Label

export interface Section {
  id: string;
  code: string | null;
  code_name: string | null;
  title: string;
  number: string | null;
  parent_id: string | null;
  level: number;
}

export type PassageKind = "paragraph" | "list_item" | "table_row" | "table" | "highlights";

export interface Passage {
  id: string;
  section_id: string;
  kind: PassageKind;
  text: string;
  ordinal: number;
}

export interface Label {
  setid: string;
  version: number;
  effective_date: string; // YYYYMMDD
  published_date: string | null; // YYYY-MM-DD
  title: string;
  brand: string;
  generic: string | null;
  source_url: string;
  sections: Section[];
  passages: Passage[];
}

// ---------------------------------------------------------------- 3.2 Piece

export type BBox = [number, number, number, number]; // x0, y0, x1, y1 in PDF points, origin top left

export interface PageInfo {
  index: number;
  width: number;
  height: number;
  source: "text_layer" | "ocr" | "mixed";
  image: string | null; // path relative to the data folder, e.g. "pages/<letter_id>/1.jpg"
}

export interface TextBlock {
  id: string;
  page: number;
  bbox: BBox;
  text: string;
  source: "text_layer" | "ocr";
  confidence: number | null;
}

export interface Piece {
  id: string;
  filename: string;
  media_type: string;
  pages: PageInfo[];
  blocks: TextBlock[];
  text: string;
  block_spans: [string, number, number][];
}

// ---------------------------------------------------------------- 3.3 Claims, links, findings, report

export const CATEGORIES = ["EFF", "RISK", "SEC", "QNT", "MS", "IND", "QOL", "SUP", "ADM", "PRE", "OTHER"] as const;
export type Category = (typeof CATEGORIES)[number];

export type ClaimKind =
  | "efficacy"
  | "safety"
  | "dosing"
  | "administration"
  | "mechanism"
  | "indication"
  | "comparative"
  | "quality_of_life"
  | "other";

export interface Claim {
  id: string;
  text: string;
  start: number;
  end: number;
  page: number | null;
  bbox: BBox | null;
  kind: ClaimKind;
}

export interface Link {
  anchor: string;
  passage_id: string;
  section_id: string;
  section_title: string;
  rank: number;
  score: number;
  quote: string | null;
}

export type MeasurementStatus = "pass" | "flag" | "info";

export interface Measurement {
  check: string;
  status: MeasurementStatus;
  detail: string;
}

export const VERDICTS = [
  "supported",
  "overstated",
  "unsupported",
  "needs_other_reference",
  "risk_omitted",
  "indication_incomplete",
  "not_assessed",
] as const;
export type Verdict = (typeof VERDICTS)[number];

export const SEVERITIES = ["must_fix", "review", "pass"] as const;
export type Severity = (typeof SEVERITIES)[number];

export interface Finding {
  id: string;
  claim_id: string | null;
  verdict: Verdict;
  categories: Category[];
  severity: Severity;
  message: string;
  measurements: Measurement[];
  evidence: Link[];
  omitted: string[];
  suggestion: string | null;
}

export interface RunInfo {
  run_id: string;
  pipeline_version: string;
  mode: "rules" | "llm";
  provider: string | null;
  model: string | null;
  started_at: string;
  duration_ms: number;
  llm_calls: number;
  cost_usd: number | null;
  steps: string[];
}

export interface ReportSummary {
  must_fix: number;
  review: number;
  pass: number;
  by_category: Partial<Record<Category, number>>;
}

export interface LabelRef {
  setid: string;
  version: number;
  effective_date: string;
  title: string;
  brand: string;
}

export interface Report {
  run: RunInfo;
  piece_id: string;
  label: LabelRef;
  claims: Claim[];
  findings: Finding[];
  summary: ReportSummary;
}

// ---------------------------------------------------------------- 3.4 Gold set

export interface PinnedLabel {
  setid: string;
  version: number;
  published_date: string | null;
  effective_date: string | null;
  path: string | null;
}

export interface GoldLetter {
  letter_id: string;
  date: string;
  letter_type: "untitled" | "warning";
  company: string;
  brand: string;
  generic: string | null;
  letter_url: string;
  material_type: string;
  material_description: string;
  exhibit_urls: string[];
  exhibit_files: string[];
  exhibit_text_layer: boolean | null;
  label: PinnedLabel | null;
  in_scope: boolean;
  scope_note: string;
  categories: Category[];
}

export type RecordKind = "claim" | "omission" | "presentation";

export interface GoldRecord {
  record_id: string;
  letter_id: string;
  record_kind: RecordKind;
  claim_text: string | null;
  location: string | null;
  categories: Category[];
  fda_reasoning: string;
  fda_quote: string;
  label_sections_cited: string[];
  label_section_ids: string[];
  omitted_risks: string[];
  checkable_from_label: boolean;
  needs_other_reference: boolean;
  verified: {
    claim_in_letter: boolean | null;
    quote_in_letter: boolean;
    claim_in_exhibit: boolean | null;
  };
}

// ---------------------------------------------------------------- Web files (written by web/scripts/export_data.py)

/** One row of index.json: every gold letter, graded in the run or not. */
export interface CaseIndexEntry {
  letter_id: string;
  date: string;
  letter_type: "untitled" | "warning";
  company: string;
  brand: string;
  generic: string | null;
  material_type: string;
  /** canonical group of the material type for the Results split ("TV ad", "HCP webpage", ...) */
  material_group?: string;
  material_description: string;
  letter_url: string;
  in_scope: boolean;
  /** true when the letter was run and graded */
  graded: boolean;
  scope_note: string;
  categories: Category[];
  /** First page image of the first exhibit, relative to the data folder. */
  thumbnail: string | null;
  exhibits: number;
  counts: {
    must_fix: number;
    review: number;
    pass: number;
    records: number;
    caught: number;
    missed: number;
    not_assessed: number;
  };
}

export interface CaseIndex {
  run_name: string;
  model: string | null;
  generated_at: string | null;
  cases: CaseIndexEntry[];
}

/** The evaluation run (precheck.eval.runner). */
export interface RunMeta {
  run_name: string;
  mode: "rules" | "llm";
  provider: string | null;
  model: string | null;
  pipeline_version: string;
  started_at: string;
  finished_at?: string;
}

export type MatchStatus = "caught" | "missed" | "not_assessed";

/** A record row from precheck.eval.metrics.grade_case, as the core writes it. */
export interface MatchRow {
  record_id: string;
  letter_id: string;
  kind: RecordKind;
  /** graded: a claim checkable from the label, or any omission */
  unit: boolean;
  gold_categories: Category[];
  claim_text: string | null;
  matched?: boolean;
  match_score?: number | null;
  /** index of the exhibit the matched claim (or, for an omission, the catching finding) is on */
  exhibit?: number | null;
  claim_id?: string | null;
  finding_id?: string | null;
  verdict?: Verdict | null;
  predicted_categories?: Category[];
  caught?: boolean;
  category_overlap?: boolean;
  link_top1?: boolean;
  link_top3?: boolean;
  baseline_top1?: boolean;
  baseline_top3?: boolean;
  any_risk_finding?: boolean;
}

/** Label metadata for the case (the pinned version the pieces were checked against). */
export interface LabelMeta {
  setid: string;
  version: number;
  effective_date: string | null;
  published_date: string | null;
  title: string;
  brand: string;
  generic: string | null;
  source_url: string;
  /** true when labels/<setid>-v<version>.json exists for the full label viewer */
  available: boolean;
  /** false when the label file was re-parsed after the run, so its passages can differ from the run's */
  matches_run: boolean;
}

export interface LabelExcerpt {
  sections: Section[];
  passages: Passage[];
}

/** The piece as the web needs it: page images, the text, and where each page's text starts and ends. */
export interface WebPiece {
  id: string;
  filename: string;
  media_type: string;
  pages: PageInfo[];
  text: string;
  /** [page index, start, end) offsets into text */
  page_spans: [number, number, number][];
}

export interface Exhibit {
  /** repository relative path of the exhibit file */
  file: string;
  /** "Exhibit 1" */
  name: string;
  /** the exhibit FDA published, when known */
  url: string | null;
  piece: WebPiece;
  report: Report;
  /** vault/<letter_id>/<exhibit>.json, loaded on demand */
  vault_path: string | null;
  vault_counts: Record<string, number>;
}

/** cases/<letter_id>.json */
export interface CaseFile {
  letter: GoldLetter;
  records: GoldRecord[];
  graded: boolean;
  /** why the letter was not graded (out of scope, or not in the run) */
  not_graded_reason: string | null;
  error: string | null;
  run: RunMeta | null;
  label: LabelMeta | null;
  label_excerpt: LabelExcerpt | null;
  exhibits: Exhibit[];
  matches: MatchRow[];
}

/** The Vault annotation payload from precheck.vault.build_payload, shown verbatim. */
export type VaultPayload = Record<string, unknown>;

// ---------------------------------------------------------------- results.json

export interface ClaimSummary {
  units: number;
  matched: number;
  caught: number;
  extraction_recall: number | null;
  caught_rate: number | null;
  caught_given_matched: number | null;
  category_agreement: number | null;
}

export interface CoreSummary {
  letters: number;
  pieces: number;
  letters_with_errors: string[];
  claims: ClaimSummary;
  claim_records_all?: { records: number; matched: number; extraction_recall: number | null };
  omissions: { units: number; caught: number; caught_rate: number | null };
  presentation_not_assessed: number;
  linking: {
    units: number;
    top1: number | null;
    top3: number | null;
    bm25_baseline_same_units_top1: number | null;
    bm25_baseline_same_units_top3: number | null;
    bm25_baseline_all?: { units: number; top1: number | null; top3: number | null };
  };
  unconfirmed_flags: { total: number; per_piece: number | null };
  controls: { n: number; supported_pass: number; specificity: number | null };
  splits: Record<string, Record<string, ClaimSummary & { letters: number }>>;
  cost_usd: number;
  llm_calls: number;
  mean_duration_s: number;
}

export interface LetterRow {
  letter_id: string;
  date: string;
  year: string;
  material_type: string;
  period: string;
  exhibits: number;
  error: string | null;
  claims: number;
  findings: number;
  flags: number;
  unconfirmed_flags: number;
  claim_units: number;
  claim_units_caught: number;
  omission_units: number;
  omission_units_caught: number;
  presentation_records: number;
  llm_calls: number;
  cost_usd: number;
  duration_ms: number;
}

export interface ControlsBlock {
  n: number;
  supported_pass: number;
  supported_pass_rate: number | null;
  no_must_fix: number;
  no_must_fix_rate: number | null;
}

export interface DevTestRow {
  key: "dev" | "test";
  label: string;
  letters: number;
  pieces: number;
  claim_units: number;
  caught: number;
  caught_rate: number | null;
  extraction_recall: number | null;
  omission_units: number;
  omissions_caught: number;
  omission_rate: number | null;
  controls_n: number;
  controls_supported_pass?: number;
  controls_supported_pass_rate: number | null;
  controls_no_must_fix?: number;
  controls_no_must_fix_rate: number | null;
  flags_per_piece: number | null;
  unconfirmed_per_piece: number | null;
  must_fix_per_piece: number | null;
  unconfirmed_must_fix_per_piece: number | null;
}

/** Summaries the exporter adds (precision side numbers and the development / test split). */
export interface WebSummary {
  source: string;
  pieces: number;
  findings: number;
  findings_per_piece: number | null;
  review_per_piece: number | null;
  flags: number;
  flags_per_piece: number | null;
  unconfirmed_flags: number;
  unconfirmed_per_piece: number | null;
  confirmed_flags: number;
  confirmed_share: number | null;
  must_fix: { total: number; per_piece: number | null; unconfirmed_total: number; unconfirmed_per_piece: number | null };
  controls: ControlsBlock & { errors: number; by_kind: Record<string, ControlsBlock> };
  by_category: { category: Category; units: number; caught: number; rate: number | null }[];
  dev_test: DevTestRow[];
  /** FDA cited claims caught by canonical material group, from the per letter rows */
  material_groups?: { group: string; letters: number; units: number; caught: number; rate: number | null; types: string[] }[];
}

export interface CompareRow {
  run_name: string;
  model: string | null;
  provider: string | null;
  letters: number;
  pieces: number;
  claim_units: number;
  claims_caught_rate: number | null;
  extraction_recall: number | null;
  category_agreement: number | null;
  omissions_caught_rate: number | null;
  linking_top1: number | null;
  linking_top3: number | null;
  controls_supported_pass_rate: number | null;
  controls_no_must_fix_rate: number | null;
  confirmed_share: number | null;
  must_fix_per_piece: number | null;
  unconfirmed_must_fix_per_piece: number | null;
  unconfirmed_per_piece: number | null;
  cost_usd: number | null;
  llm_calls: number | null;
  mean_duration_s: number | null;
  claims_caught?: number;
  omission_units?: number;
  omissions_caught?: number;
  controls_n?: number;
  controls_supported_pass?: number;
  controls_no_must_fix?: number;
  dev_test?: DevTestRow[];
}

/** results.json: the run's results.json (run, summary, letters, records, controls) plus web summaries. */
export interface Results {
  run: RunMeta & { letters_selected?: string[] };
  summary: CoreSummary;
  letters: LetterRow[];
  records: MatchRow[];
  controls: Record<string, unknown>[];
  web: WebSummary;
  compare: { runs: CompareRow[] } | null;
}
