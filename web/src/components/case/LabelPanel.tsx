"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { HighlightedText } from "@/components/HighlightedText";
import { fetchLabel } from "@/lib/data/browser";
import { dailyMedHistoryUrl, dailyMedSetUrl } from "@/lib/data/paths";
import type { Label, Passage, Section } from "@/lib/data/types";
import { claimNumber, formatDate } from "@/lib/format";
import { fold } from "@/lib/precheck/text";
import type { CaseModel, Highlight } from "./model";

export interface LabelFocus {
  kind: "passage" | "section";
  id: string;
  nonce: number;
}

interface Props {
  model: CaseModel;
  highlight: Highlight;
  focus: LabelFocus | null;
  onSelectFinding: (findingId: string) => void;
}

export function LabelPanel({ model, highlight, focus, onSelectFinding }: Props) {
  const meta = model.data.label;
  const hasFullLabel = Boolean(meta?.available);
  const quotesByPassage = model.quotesByPassage;
  const hasLinked = model.citedBy.size + model.retrievedBy.size > 0;
  const [mode, setMode] = useState<"linked" | "full">(hasLinked ? "linked" : "full");
  const [label, setLabel] = useState<Label | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [focusId, setFocusId] = useState<string | null>(null);
  const [query, setQuery] = useState("");
  const panelRef = useRef<HTMLElement>(null);

  const wantFull = mode === "full" && hasFullLabel && meta;
  useEffect(() => {
    if (!wantFull || label || !meta) return;
    let live = true;
    fetchLabel(meta.setid, meta.version)
      .then((l) => live && setLabel(l))
      .catch((e: Error) => live && setError(e.message));
    return () => {
      live = false;
    };
  }, [wantFull, label, meta]);

  // a request from a finding or a letter record to show a passage or section: a section opens the
  // full label; a quoted passage shows in the linked view, any other passage in the full label
  useEffect(() => {
    if (!focus) return;
    const linked = focus.kind === "passage" && (quotesByPassage.has(focus.id) || model.retrievedBy.has(focus.id));
    setMode(linked || !hasFullLabel ? "linked" : "full");
    setFocusId(focus.id);
    setQuery("");
  }, [focus, hasFullLabel, quotesByPassage, model]);

  useEffect(() => {
    if (!focusId) return;
    let tries = 0;
    let timer: ReturnType<typeof setTimeout>;
    const attempt = () => {
      const el = panelRef.current?.querySelector<HTMLElement>(`[data-anchor="${CSS.escape(focusId)}"]`);
      if (!el) {
        // the full label may still be loading
        if (tries++ < 30) timer = setTimeout(attempt, 100);
        return;
      }
      const behavior: ScrollBehavior = window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth";
      const scroller = el.closest<HTMLElement>(".label-text");
      if (scroller && scroller.scrollHeight > scroller.clientHeight + 2) {
        panelRef.current?.scrollIntoView({ block: "start", behavior });
        const sr = scroller.getBoundingClientRect();
        const r = el.getBoundingClientRect();
        scroller.scrollTo({ top: scroller.scrollTop + r.top - sr.top - 12, behavior });
      } else {
        el.scrollIntoView({ block: "center", behavior });
      }
    };
    timer = setTimeout(attempt, 60);
    return () => clearTimeout(timer);
  }, [focusId, mode, label]);

  if (!meta) {
    return (
      <section className="panel" aria-labelledby="label-heading" ref={panelRef}>
        <div className="panel-head">
          <h2 id="label-heading">Label</h2>
        </div>
        <div className="panel-body">
          <p className="muted">No pinned label for this letter.</p>
        </div>
      </section>
    );
  }

  return (
    <section className="panel" aria-labelledby="label-heading" ref={panelRef}>
      <div className="panel-head">
        <div>
          <p className="eyebrow">Source of truth</p>
          <h2 id="label-heading">Prescribing information</h2>
          <p className="small muted" style={{ margin: "6px 0 0" }}>
            {meta.brand}
            {meta.generic ? ` (${meta.generic})` : ""}, version {meta.version}
            {meta.effective_date ? `, effective ${formatDate(meta.effective_date)}` : ""}
            {meta.published_date ? `, published ${formatDate(meta.published_date)}` : ""}. Pinned to the version in force on the letter
            date.
          </p>
          <p className="small" style={{ margin: "6px 0 0", display: "flex", gap: 16, flexWrap: "wrap" }}>
            {meta.source_url ? <a href={meta.source_url}>This version from DailyMed (SPL zip)</a> : null}
            <a href={dailyMedHistoryUrl(meta.setid)} target="_blank" rel="noreferrer">
              All versions on DailyMed
            </a>
            <a href={dailyMedSetUrl(meta.setid)} target="_blank" rel="noreferrer">
              Current label
            </a>
          </p>
        </div>
        <div className="segmented" role="group" aria-label="Label view">
          <button type="button" aria-pressed={mode === "linked"} onClick={() => setMode("linked")} disabled={!hasLinked}>
            Linked passages
          </button>
          <button type="button" aria-pressed={mode === "full"} onClick={() => setMode("full")} disabled={!hasFullLabel}>
            Full label
          </button>
        </div>
      </div>
      <div className="panel-body">
        {mode === "linked" ? (
          <LinkedPassages
            model={model}
            highlight={highlight}
            quotesByPassage={quotesByPassage}
            focusId={focusId}
            onSelectFinding={onSelectFinding}
          />
        ) : !hasFullLabel ? (
          <p className="muted">The parsed label is not part of this export. Use the DailyMed links above.</p>
        ) : error ? (
          <p className="notice notice-error">{error}</p>
        ) : !label ? (
          <p className="progress">
            <span className="spinner" aria-hidden="true" /> Loading the label
          </p>
        ) : (
          <FullLabel
            label={label}
            highlight={highlight}
            quotesByPassage={quotesByPassage}
            matchesRun={meta.matches_run}
            focusId={focusId}
            query={query}
            setQuery={setQuery}
            onJump={(id) => setFocusId(id)}
          />
        )}
      </div>
    </section>
  );
}

function sectionOrder(sections: Section[]): Map<string, number> {
  return new Map(sections.map((s, i) => [s.id, i]));
}

function LinkedPassages({
  model,
  highlight,
  quotesByPassage,
  focusId,
  onSelectFinding,
}: {
  model: CaseModel;
  highlight: Highlight;
  quotesByPassage: Map<string, string[]>;
  focusId: string | null;
  onSelectFinding: (fid: string) => void;
}) {
  const excerpt = model.data.label_excerpt;
  const linked = (excerpt?.passages ?? []).filter((p) => quotesByPassage.has(p.id) || model.retrievedBy.has(p.id));
  if (!excerpt || linked.length === 0) return <p className="muted">No label passages are linked to this piece&apos;s findings.</p>;
  const order = sectionOrder(excerpt.sections);
  const titles = new Map(excerpt.sections.map((s) => [s.id, s.title]));
  const bySection = new Map<string, Passage[]>();
  for (const p of linked) bySection.set(p.section_id, [...(bySection.get(p.section_id) ?? []), p]);
  // label order inside a section: passage ids end in their position ("...#p12")
  const position = (p: Passage) => Number(/#p(\d+)$/.exec(p.id)?.[1] ?? p.ordinal);
  for (const list of bySection.values()) list.sort((a, b) => position(a) - position(b));
  const sectionIds = [...bySection.keys()].sort((a, b) => (order.get(a) ?? 0) - (order.get(b) ?? 0));
  const findingName = (fid: string) => {
    const f = model.findingById.get(fid);
    return f?.claim_id ? `claim ${claimNumber(f.claim_id)}` : "piece check";
  };

  return (
    <div className="label-text" style={{ maxHeight: "none" }}>
      <p className="small muted" style={{ marginTop: 0 }}>
        The label passages this piece&apos;s findings quote, with each verbatim quote highlighted, and the passages retrieval
        linked without a quote. Select a claim to see its finding.
      </p>
      {sectionIds.map((sid) => (
        <div key={sid} data-anchor={sid} className={`label-section${focusId === sid ? " is-focus" : ""}`}>
          <h3>{titles.get(sid) || "Untitled section"}</h3>
          {bySection.get(sid)!.map((p) => {
            const citing = model.citedBy.get(p.id) ?? [];
            const retrieving = (model.retrievedBy.get(p.id) ?? []).filter((fid) => !citing.includes(fid));
            const active = highlight.passages.has(p.id);
            return (
              <div
                key={p.id}
                data-anchor={p.id}
                className={`label-passage kind-${p.kind}${active ? " is-linked" : ""}${citing.length ? "" : " is-retrieved"}${focusId === p.id ? " is-focus" : ""}`}
                style={{ padding: "6px 0" }}
              >
                <HighlightedText text={p.text} quotes={quotesByPassage.get(p.id) ?? []} />
                {citing.length ? (
                  <div className="cited-by">
                    Quoted by
                    {citing.map((fid) => (
                      <button key={fid} type="button" className="btn btn-small" onClick={() => onSelectFinding(fid)}>
                        {findingName(fid)}
                      </button>
                    ))}
                  </div>
                ) : null}
                {retrieving.length ? (
                  <div className="cited-by">
                    Retrieved, not quoted, for
                    {retrieving.map((fid) => (
                      <button key={fid} type="button" className="btn btn-small" onClick={() => onSelectFinding(fid)}>
                        {findingName(fid)}
                      </button>
                    ))}
                  </div>
                ) : null}
              </div>
            );
          })}
        </div>
      ))}
    </div>
  );
}

function FullLabel({
  label,
  highlight,
  quotesByPassage,
  matchesRun,
  focusId,
  query,
  setQuery,
  onJump,
}: {
  label: Label;
  highlight: Highlight;
  quotesByPassage: Map<string, string[]>;
  matchesRun: boolean;
  focusId: string | null;
  query: string;
  setQuery: (q: string) => void;
  onJump: (id: string) => void;
}) {
  const passagesBySection = useMemo(() => {
    const map = new Map<string, Passage[]>();
    for (const p of label.passages) {
      if (p.kind === "highlights" || p.kind === "table") continue;
      map.set(p.section_id, [...(map.get(p.section_id) ?? []), p]);
    }
    return map;
  }, [label]);
  // Quotes are placed by their text, so they land right even if this file was parsed again after the
  // run and its passage ids moved: the passage with the same id when it holds the quote, else the first
  // passage that does. sourceOf maps a passage here to the run's passage ids it stands for.
  const { quotesIn, sourceOf } = useMemo(() => {
    const body = label.passages.filter((p) => p.kind !== "highlights" && p.kind !== "table");
    const folded = new Map(body.map((p) => [p.id, fold(p.text)]));
    const quotesIn = new Map<string, string[]>();
    const sourceOf = new Map<string, Set<string>>();
    for (const [runId, quotes] of quotesByPassage) {
      for (const quote of quotes) {
        const target = fold(quote);
        if (!target) continue;
        const at = folded.get(runId)?.includes(target) ? runId : body.find((p) => folded.get(p.id)!.includes(target))?.id;
        if (!at) continue;
        quotesIn.set(at, [...(quotesIn.get(at) ?? []), quote]);
        sourceOf.set(at, new Set([...(sourceOf.get(at) ?? []), runId]));
      }
    }
    return { quotesIn, sourceOf };
  }, [label, quotesByPassage]);
  const q = query.trim().toLowerCase();
  const sectionOf = new Map(label.passages.map((p) => [p.id, p.section_id]));
  const linkedSections = new Set([...quotesIn.keys()].map((pid) => sectionOf.get(pid)));

  return (
    <>
    {matchesRun ? null : (
      <p className="small muted" style={{ marginTop: 0 }}>
        This label file was parsed again after the run, so its passage breaks can differ from the linked passages. Quotes are
        placed by their text.
      </p>
    )}
    <div className="label-layout has-toc">
      <nav className="toc" aria-label="Label sections">
        <label className="visually-hidden" htmlFor="label-filter">
          Find in label
        </label>
        <input
          id="label-filter"
          type="search"
          placeholder="Find in label"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          style={{ marginBottom: 8 }}
        />
        <ul>
          {label.sections
            .filter((s) => s.title)
            .map((s) => (
              <li key={s.id} className={`level-${Math.min(s.level, 2)}`}>
                <button type="button" className={linkedSections.has(s.id) ? "linked" : undefined} onClick={() => onJump(s.id)}>
                  {s.title}
                </button>
              </li>
            ))}
        </ul>
      </nav>
      <div className="label-text">
        {label.sections.map((s) => {
          const list = (passagesBySection.get(s.id) ?? []).filter((p) => !q || p.text.toLowerCase().includes(q));
          if (q && list.length === 0) return null;
          return (
            <div key={s.id} data-anchor={s.id} className={`label-section${focusId === s.id ? " is-focus" : ""}`}>
              {s.title ? <h3 className={`level-${Math.min(s.level, 2)}`}>{s.title}</h3> : null}
              {list.map((p) => {
                const quotes = quotesIn.get(p.id) ?? [];
                const active = [...(sourceOf.get(p.id) ?? [])].some((id) => highlight.passages.has(id));
                return (
                  <p
                    key={p.id}
                    data-anchor={p.id}
                    className={`label-passage kind-${p.kind}${quotes.length || active ? " is-linked" : ""}${focusId === p.id ? " is-focus" : ""}`}
                  >
                    {p.kind === "list_item" ? "• " : ""}
                    <HighlightedText text={p.text} quotes={quotes} />
                  </p>
                );
              })}
            </div>
          );
        })}
      </div>
    </div>
    </>
  );
}
