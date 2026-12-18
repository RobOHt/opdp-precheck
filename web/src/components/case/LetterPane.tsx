"use client";

import { CategoryChips, MatchBadge } from "@/components/Badges";
import { claimNumber } from "@/lib/format";
import { RECORD_KIND_LABEL, SEVERITY_LABEL, VERDICT_LABEL } from "@/lib/vocab";
import type { LabelFocus } from "./LabelPanel";
import { recordShortLabel, recordTarget, type CaseModel, type Highlight, type RecordInfo, type Selection } from "./model";

interface Props {
  model: CaseModel;
  highlight: Highlight;
  selection: Selection | null;
  onSelect: (s: Selection) => void;
  onOpenLabel: (focus: Omit<LabelFocus, "nonce">) => void;
  /** go to the record's claim on the page, or to the finding that caught it (switching exhibit if needed) */
  onShowTarget: (recordId: string, where: "page" | "findings") => void;
}

export function LetterPane({ model, highlight, selection, onSelect, onOpenLabel, onShowTarget }: Props) {
  const { letter } = model.data;
  const count = (status: RecordInfo["status"]) => model.records.filter((r) => r.status === status).length;

  return (
    <section className="pane pane-letter" id="pane-letter" role="tabpanel" aria-labelledby="tab-letter" aria-label="FDA letter">
      <div className="pane-head">
        <h2>What the FDA cited</h2>
        <span className="small muted">
          {model.data.graded
            ? `${count("caught")} caught, ${count("missed")} missed, ${count("not_assessed")} not assessed`
            : `${model.records.length} records, not graded`}
        </span>
      </div>
      <div className="pane-body">
        <p className="small muted" style={{ marginTop: 0 }}>
          Each record is a claim, omission or presentation the letter objects to, quoted from the{" "}
          <a href={letter.letter_url} target="_blank" rel="noreferrer">
            FDA letter
          </a>
          .
        </p>
        {model.records.map((info) => (
          <RecordCard
            key={info.record.record_id}
            info={info}
            model={model}
            selected={selection?.kind === "record" && selection.id === info.record.record_id}
            related={highlight.records.has(info.record.record_id)}
            onSelect={() => onSelect({ kind: "record", id: info.record.record_id })}
            onOpenLabel={onOpenLabel}
            onShowTarget={(where) => onShowTarget(info.record.record_id, where)}
          />
        ))}
      </div>
    </section>
  );
}

function RecordCard({
  info,
  model,
  selected,
  related,
  onSelect,
  onOpenLabel,
  onShowTarget,
}: {
  info: RecordInfo;
  model: CaseModel;
  selected: boolean;
  related: boolean;
  onSelect: () => void;
  onOpenLabel: Props["onOpenLabel"];
  onShowTarget: (where: "page" | "findings") => void;
}) {
  const { record, status } = info;
  const target = recordTarget(model, info);
  const elsewhere = target !== null && target.exhibit !== model.exhibitIndex && model.data.exhibits.length > 1;
  const where = elsewhere && target ? ` (${target.exhibitName})` : "";
  const finding = target?.finding ?? null;
  const claim = target?.claim ?? null;

  let outcome: string | null = null;
  if (finding && status === "caught") {
    outcome = `${claim ? `Claim ${claimNumber(claim.id)}${where}` : `Piece level${where}`}: ${VERDICT_LABEL[finding.verdict]}, ${SEVERITY_LABEL[finding.severity].toLowerCase()}.`;
  } else if (status === "missed" && claim) {
    outcome = `Found as claim ${claimNumber(claim.id)}${where}, judged ${finding ? VERDICT_LABEL[finding.verdict].toLowerCase() : "without a finding"}.`;
  } else if (info.note) {
    outcome = info.note;
  }

  return (
    <article
      className={`item st-${status}${selected ? " is-selected" : related ? " is-related" : ""}`}
      data-key={`record:${record.record_id}`}
      aria-label={recordShortLabel(record)}
    >
      <button type="button" className="item-head" onClick={onSelect} aria-pressed={selected}>
        <span className="item-title">
          {recordShortLabel(record)}. {RECORD_KIND_LABEL[record.record_kind]}
          <span className="sub">{record.location ?? "Location not given"}</span>
        </span>
        <MatchBadge status={status} />
      </button>
      <div className="item-body" style={{ paddingLeft: 12 }}>
        {record.claim_text ? <blockquote className="quote-claim">“{record.claim_text}”</blockquote> : null}
        <CategoryChips categories={record.categories} />
        <p className="reasoning">{record.fda_reasoning}</p>
        <blockquote className="fda-quote">“{record.fda_quote}”</blockquote>
        {record.omitted_risks.length ? (
          <div>
            <h4>Risks FDA says are missing</h4>
            <ul className="chips" style={{ marginTop: 6 }}>
              {record.omitted_risks.map((o) => (
                <li key={o} className="chip">
                  {o}
                </li>
              ))}
            </ul>
          </div>
        ) : null}
        {record.label_sections_cited.length ? (
          <p className="label-cite">
            Label cited: {record.label_sections_cited.join("; ")}
            {record.label_section_ids.length && model.data.label?.available ? (
              <>
                {" "}
                <button type="button" className="link-button" onClick={() => onOpenLabel({ kind: "section", id: record.label_section_ids[0] })}>
                  Open in label
                </button>
              </>
            ) : null}
          </p>
        ) : null}
        {outcome || claim || finding ? (
          <div className="xref">
            {outcome ? <span>{outcome}</span> : null}
            {claim && claim.start >= 0 ? (
              <button type="button" className="link-button" onClick={() => onShowTarget("page")}>
                Show on page{where}
              </button>
            ) : null}
            {!claim && finding ? (
              <button type="button" className="link-button" onClick={() => onShowTarget("findings")}>
                Show finding{where}
              </button>
            ) : null}
          </div>
        ) : null}
      </div>
    </article>
  );
}
