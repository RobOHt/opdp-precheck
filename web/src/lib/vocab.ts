/**
 * Plain words for the codes in the data. One place, so copy stays consistent across pages.
 * House style: no em or en dashes in UI copy.
 */
import type { Category, MatchStatus, MeasurementStatus, RecordKind, Severity, Verdict } from "./data/types";

export const CATEGORY_LABEL: Record<Category, string> = {
  EFF: "Overstated efficacy",
  RISK: "Omitted or minimized risk",
  SEC: "Weak or secondary evidence",
  QNT: "Misleading numbers",
  MS: "TV major statement",
  IND: "Broadened or incomplete indication",
  QOL: "Unsupported quality of life claim",
  SUP: "Unsupported superiority or “only” claim",
  ADM: "Misleading administration or convenience",
  PRE: "Promotes an investigational drug",
  OTHER: "Other",
};

export const CATEGORY_HELP: Record<Category, string> = {
  EFF: "Suggests more benefit than the label shows.",
  RISK: "Leaves out or plays down risks the label describes.",
  SEC: "Relies on secondary, subgroup, post hoc, single arm or open label data.",
  QNT: "Presents numbers in a way that misleads, such as a responder subset or a relative figure without context.",
  MS: "The TV major statement is not clear, conspicuous and neutral.",
  IND: "Widens the approved population or leaves out limits or required combinations.",
  QOL: "Claims quality of life or patient reported benefit the label does not support.",
  SUP: "Claims superiority, a comparison, or “only” or “first” without adequate support.",
  ADM: "Misstates administration, convenience or mechanism.",
  PRE: "Promotes a drug or use that is not approved.",
  OTHER: "Another problem.",
};

export const VERDICT_LABEL: Record<Verdict, string> = {
  supported: "Supported by the label",
  overstated: "Overstated",
  unsupported: "Not supported by the label",
  needs_other_reference: "Needs a source outside the label",
  risk_omitted: "Risk information omitted",
  indication_incomplete: "Indication incomplete",
  not_assessed: "Not assessed",
};

export const SEVERITY_LABEL: Record<Severity, string> = {
  must_fix: "Must fix",
  review: "Review",
  pass: "Pass",
};

export const SEVERITY_ORDER: Severity[] = ["must_fix", "review", "pass"];

export const MATCH_LABEL: Record<MatchStatus, string> = {
  caught: "Caught",
  missed: "Missed",
  not_assessed: "Not assessed",
};

export const RECORD_KIND_LABEL: Record<RecordKind, string> = {
  claim: "Claim",
  omission: "Omission",
  presentation: "Presentation",
};

export const MEASUREMENT_STATUS_LABEL: Record<MeasurementStatus, string> = {
  pass: "OK",
  flag: "Flag",
  info: "Note",
};

const CHECK_LABEL: Record<string, string> = {
  numbers_match: "Numbers match the label",
  exclusivity_language: "Exclusivity language",
  absolute_safety: "Absolute safety language",
  superlatives: "Superlatives",
  timing_claim: "Speed or timing claim",
  comparative_without_h2h: "Comparison without head to head data",
  responder_subset: "Responder subset",
  population_scope: "Population scope",
  pro_claim: "Quality of life or patient reported claim",
  weak_evidence_terms: "Weak evidence terms",
  risk_coverage: "Label risks named in the piece",
  risk_prominence: "Risk prominence",
  indication_scope: "Indication matches the label",
};

export function checkLabel(check: string): string {
  return CHECK_LABEL[check] ?? check.replace(/_/g, " ").replace(/^\w/, (c) => c.toUpperCase());
}

export const KIND_LABEL: Record<string, string> = {
  efficacy: "Efficacy",
  safety: "Safety",
  dosing: "Dosing",
  administration: "Administration",
  mechanism: "Mechanism",
  indication: "Indication",
  comparative: "Comparison",
  quality_of_life: "Quality of life",
  other: "Other",
};

export function letterTypeLabel(t: string): string {
  return t === "warning" ? "Warning letter" : "Untitled letter";
}
