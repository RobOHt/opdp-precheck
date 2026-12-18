import type { Category, MatchStatus, Severity } from "@/lib/data/types";
import { CATEGORY_HELP, CATEGORY_LABEL, MATCH_LABEL, SEVERITY_LABEL } from "@/lib/vocab";
import { MatchIcon, SeverityIcon } from "./icons";

export function SeverityBadge({ severity, label }: { severity: Severity; label?: string }) {
  return (
    <span className={`badge badge-${severity}`}>
      <SeverityIcon severity={severity} />
      {label ?? SEVERITY_LABEL[severity]}
    </span>
  );
}

export function MatchBadge({ status, label }: { status: MatchStatus; label?: string }) {
  return (
    <span className={`badge badge-${status}`}>
      <MatchIcon status={status} />
      {label ?? MATCH_LABEL[status]}
    </span>
  );
}

export function CategoryChips({ categories, codes = true }: { categories: Category[]; codes?: boolean }) {
  if (categories.length === 0) return null;
  return (
    <ul className="chips" aria-label="OPDP categories">
      {categories.map((c) => (
        <li key={c} className="chip" title={CATEGORY_HELP[c]}>
          {CATEGORY_LABEL[c]}
          {codes ? <abbr title={`OPDP category code ${c}`}>{c}</abbr> : null}
        </li>
      ))}
    </ul>
  );
}
