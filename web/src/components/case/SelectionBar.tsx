"use client";

import { MatchBadge, SeverityBadge } from "@/components/Badges";
import { claimNumber } from "@/lib/format";
import { VERDICT_LABEL } from "@/lib/vocab";
import type { Tab } from "./CaseWorkspace";
import { primaryFinding, recordShortLabel, type CaseModel, type Selection } from "./model";

/** Narrow screens only (hidden by CSS from 1024px): what is selected, and where to look next. */
export function SelectionBar({
  model,
  selection,
  tab,
  onClear,
  onGo,
}: {
  model: CaseModel;
  selection: Selection | null;
  tab: Tab;
  onClear: () => void;
  onGo: (tab: Tab, key: string | null) => void;
}) {
  if (!selection) return null;

  let title: React.ReactNode = null;
  let text = "";
  const actions: { tab: Tab; label: string; key: string | null }[] = [];

  if (selection.kind === "claim") {
    const claim = model.claimById.get(selection.id);
    const f = primaryFinding(model, selection.id);
    const rid = model.recordsByClaim.get(selection.id)?.[0];
    text = claim?.text ?? "";
    title = (
      <>
        <strong>Claim {claimNumber(selection.id)}</strong>
        {f ? <SeverityBadge severity={f.severity} label={VERDICT_LABEL[f.verdict]} /> : null}
      </>
    );
    if (f) actions.push({ tab: "findings", label: "Finding", key: `finding:${f.id}` });
    if (rid) actions.push({ tab: "letter", label: "FDA letter", key: `record:${rid}` });
  } else if (selection.kind === "finding") {
    const f = model.findingById.get(selection.id);
    const claim = f?.claim_id ? model.claimById.get(f.claim_id) : undefined;
    const rid = model.recordsByFinding.get(selection.id)?.[0] ?? (f?.claim_id ? model.recordsByClaim.get(f.claim_id)?.[0] : undefined);
    text = claim?.text ?? f?.message ?? "";
    title = (
      <>
        <strong>{claim ? `Claim ${claimNumber(claim.id)}` : "Piece level"}</strong>
        {f ? <SeverityBadge severity={f.severity} label={VERDICT_LABEL[f.verdict]} /> : null}
      </>
    );
    if (claim && claim.start >= 0) actions.push({ tab: "page", label: "Show on page", key: `claim:${claim.id}` });
    if (rid) actions.push({ tab: "letter", label: "FDA letter", key: `record:${rid}` });
  } else {
    const info = model.recordById.get(selection.id);
    text = info?.record.claim_text ?? info?.record.fda_reasoning ?? "";
    title = (
      <>
        <strong>{info ? recordShortLabel(info.record) : "Record"}</strong>
        {info ? <MatchBadge status={info.status} /> : null}
      </>
    );
    // only targets on the exhibit in view; the letter card offers the way to another exhibit
    if (info && info.exhibit === model.exhibitIndex) {
      const claim = info.claimId ? model.claimById.get(info.claimId) : undefined;
      if (claim && claim.start >= 0) actions.push({ tab: "page", label: "Show on page", key: `claim:${claim.id}` });
      if (info.findingId && model.findingById.has(info.findingId)) actions.push({ tab: "findings", label: "Finding", key: `finding:${info.findingId}` });
    }
  }

  return (
    <div className="selbar" role="region" aria-label="Selection">
      <div className="selbar-inner">
        <div className="selbar-top">
          <span style={{ display: "inline-flex", gap: 8, alignItems: "center", flexWrap: "wrap" }}>{title}</span>
          <button type="button" className="btn btn-small" onClick={onClear} aria-label="Clear selection">
            Close
          </button>
        </div>
        {text ? <p className="selbar-text">“{text}”</p> : null}
        <div className="selbar-actions">
          {actions
            .filter((a) => a.tab !== tab)
            .map((a) => (
              <button key={a.label} type="button" className="btn btn-small btn-primary" onClick={() => onGo(a.tab, a.key)}>
                {a.label}
              </button>
            ))}
        </div>
      </div>
    </div>
  );
}
