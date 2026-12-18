"use client";

import { useState } from "react";
import { CategoryChips, MatchBadge, SeverityBadge } from "@/components/Badges";
import { HighlightedText } from "@/components/HighlightedText";
import { MeasurementIcon } from "@/components/icons";
import type { Finding, Link, Severity } from "@/lib/data/types";
import { claimNumber } from "@/lib/format";
import { MEASUREMENT_STATUS_LABEL, SEVERITY_LABEL, VERDICT_LABEL, checkLabel } from "@/lib/vocab";
import type { LabelFocus } from "./LabelPanel";
import { isUnconfirmedFlag, recordShortLabel, type CaseModel, type Highlight, type Selection } from "./model";

interface Props {
  model: CaseModel;
  highlight: Highlight;
  selection: Selection | null;
  onSelect: (s: Selection) => void;
  onOpenLabel: (focus: Omit<LabelFocus, "nonce">) => void;
  onShowRecord: (recordId: string) => void;
}

const GROUPS: { severity: Severity; empty: string }[] = [
  { severity: "must_fix", empty: "Nothing must be fixed." },
  { severity: "review", empty: "Nothing needs review." },
  { severity: "pass", empty: "No claims passed." },
];

export function FindingsPane({ model, highlight, selection, onSelect, onOpenLabel, onShowRecord }: Props) {
  // details open by default for the selected and related findings; a click on the toggle overrides that
  const [overrides, setOverrides] = useState<Record<string, boolean>>({});
  const setOverride = (id: string, value: boolean | null) =>
    setOverrides((cur) => {
      const next = { ...cur };
      if (value === null) delete next[id];
      else next[id] = value;
      return next;
    });
  const total = model.findings.length;

  return (
    <section className="pane pane-findings" id="pane-findings" role="tabpanel" aria-labelledby="tab-findings" aria-label="Findings">
      <div className="pane-head">
        <h2>Findings</h2>
        <span className="small muted">
          {model.findingsBySeverity.must_fix.length} must fix, {model.findingsBySeverity.review.length} review,{" "}
          {model.findingsBySeverity.pass.length} pass
        </span>
      </div>
      <div className="pane-body">
        {total === 0 ? (
          <p className="muted">
            {model.data.error ? `The check did not finish on this letter: ${model.data.error}` : "The check returned no findings for this piece."}
          </p>
        ) : (
          GROUPS.map(({ severity, empty }) => {
            const list = model.findingsBySeverity[severity];
            return (
              <div key={severity}>
                <div className="group-head">
                  <SeverityBadge severity={severity} />
                  <h3>
                    {SEVERITY_LABEL[severity]} <span className="muted">({list.length})</span>
                  </h3>
                </div>
                {list.length === 0 ? <p className="small muted">{empty}</p> : null}
                {list.map((f) => {
                  const isSelected = selection?.kind === "finding" && selection.id === f.id;
                  const isRelated = highlight.findings.has(f.id);
                  const expanded = overrides[f.id] ?? (isSelected || isRelated);
                  return (
                    <FindingCard
                      key={f.id}
                      finding={f}
                      model={model}
                      selected={isSelected}
                      related={isRelated}
                      expanded={expanded}
                      onSelect={() => {
                        setOverride(f.id, null);
                        onSelect({ kind: "finding", id: f.id });
                      }}
                      onToggle={() => setOverride(f.id, !expanded)}
                      onOpenLabel={onOpenLabel}
                      onShowRecord={onShowRecord}
                    />
                  );
                })}
              </div>
            );
          })
        )}
      </div>
    </section>
  );
}

function FindingCard({
  finding,
  model,
  selected,
  related,
  expanded,
  onSelect,
  onToggle,
  onOpenLabel,
  onShowRecord,
}: {
  finding: Finding;
  model: CaseModel;
  selected: boolean;
  related: boolean;
  expanded: boolean;
  onSelect: () => void;
  onToggle: () => void;
  onOpenLabel: Props["onOpenLabel"];
  onShowRecord: Props["onShowRecord"];
}) {
  const claim = finding.claim_id ? model.claimById.get(finding.claim_id) : undefined;
  const cited = finding.evidence.filter((l) => l.quote);
  const retrieved = finding.evidence.filter((l) => !l.quote);
  const recordIds = [
    ...new Set([...(model.recordsByFinding.get(finding.id) ?? []), ...(finding.claim_id ? model.recordsByClaim.get(finding.claim_id) ?? [] : [])]),
  ];
  const detailsId = `finding-details-${finding.id}`;
  const flags = finding.measurements.filter((m) => m.status === "flag").length;

  return (
    <article
      className={`item sev-${finding.severity}${selected ? " is-selected" : related ? " is-related" : ""}`}
      data-key={`finding:${finding.id}`}
      aria-label={`Finding ${finding.id}`}
    >
      <button type="button" className="item-head" onClick={onSelect} aria-pressed={selected}>
        {claim ? (
          <span className={`num sev-${finding.severity}`} aria-label={`Claim ${claimNumber(claim.id)}`}>
            {claimNumber(claim.id)}
          </span>
        ) : (
          <span className="num piece" aria-label="Piece level">
            P
          </span>
        )}
        <span className="item-title">
          {VERDICT_LABEL[finding.verdict]}
          <span className="sub">{claim ? `Claim ${claimNumber(claim.id)} on page ${(claim.page ?? 0) + 1}` : "Piece level check"}</span>
        </span>
        <SeverityBadge severity={finding.severity} />
      </button>
      <div className="item-body">
        {claim ? <blockquote className="quote-claim">“{claim.text}”</blockquote> : null}
        <CategoryChips categories={finding.categories} />
        <p className="message">{finding.message}</p>
        {finding.omitted.length ? (
          <div>
            <h4>Missing from the piece</h4>
            <ul className="chips" style={{ marginTop: 6 }}>
              {finding.omitted.map((o) => (
                <li key={o} className="chip">
                  {o}
                </li>
              ))}
            </ul>
          </div>
        ) : null}
        {recordIds.length ? (
          <div className="xref">
            <span>FDA letter:</span>
            {recordIds.map((rid) => {
              const info = model.recordById.get(rid);
              if (!info) return null;
              return (
                <span key={rid} style={{ display: "inline-flex", gap: 6, alignItems: "center" }}>
                  <MatchBadge status={info.status} />
                  <button type="button" className="link-button" onClick={() => onShowRecord(rid)}>
                    {recordShortLabel(info.record)}
                  </button>
                </span>
              );
            })}
          </div>
        ) : isUnconfirmedFlag(model, finding) ? (
          <p className="xref">Not cited in the FDA letter. Letters are not exhaustive, so this is an unconfirmed flag.</p>
        ) : null}
        <button type="button" className="link-button details-toggle" aria-expanded={expanded} aria-controls={detailsId} onClick={onToggle}>
          {expanded ? "Hide checks and evidence" : `Show checks and evidence (${finding.measurements.length} checks${flags ? `, ${flags} flagged` : ""}, ${cited.length} quoted)`}
        </button>
        {expanded ? (
          <div className="details" id={detailsId}>
            <div>
              <h4>Measurement checks</h4>
              <ul className="checks">
                {finding.measurements.map((m, i) => (
                  <li key={`${m.check}-${i}`} className={`check st-${m.status}`}>
                    <MeasurementIcon status={m.status} />
                    <span>
                      <strong>{checkLabel(m.check)}</strong>
                      <span className="status">{MEASUREMENT_STATUS_LABEL[m.status]}</span>
                      <br />
                      {m.detail}
                    </span>
                  </li>
                ))}
              </ul>
            </div>
            <div>
              <h4>Label evidence</h4>
              {cited.length === 0 ? (
                <p className="small muted" style={{ marginTop: 6 }}>
                  No verbatim label text supports or contradicts this claim.
                </p>
              ) : (
                <ul className="evidence">
                  {cited.map((l) => (
                    <EvidencePassage key={l.anchor} link={l} model={model} onOpenLabel={onOpenLabel} />
                  ))}
                </ul>
              )}
            </div>
            {retrieved.length ? (
              <div className="retrieved">
                <h4>Also retrieved</h4>
                <ul>
                  {retrieved.map((l) => (
                    <li key={l.anchor}>
                      <button type="button" className="link-button" onClick={() => onOpenLabel({ kind: "passage", id: l.passage_id })}>
                        {l.section_title || "Label passage"}
                      </button>{" "}
                      <span>(retrieval rank {l.rank})</span>
                    </li>
                  ))}
                </ul>
              </div>
            ) : null}
            {finding.suggestion ? (
              <div className="suggestion">
                <strong>Suggested rewording.</strong> {finding.suggestion}
              </div>
            ) : null}
          </div>
        ) : null}
      </div>
    </article>
  );
}

function EvidencePassage({ link, model, onOpenLabel }: { link: Link; model: CaseModel; onOpenLabel: Props["onOpenLabel"] }) {
  const passage = model.passageById.get(link.passage_id);
  return (
    <li className="passage">
      <div className="passage-head">
        <span>{link.section_title || "Label passage"}</span>
        <button type="button" className="link-button tiny" onClick={() => onOpenLabel({ kind: "passage", id: link.passage_id })}>
          Show in label
        </button>
      </div>
      {passage ? <HighlightedText text={passage.text} quotes={[link.quote]} /> : <mark>{link.quote}</mark>}
    </li>
  );
}
