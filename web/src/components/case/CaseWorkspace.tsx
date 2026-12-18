"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { CaseFile } from "@/lib/data/types";
import { plural } from "@/lib/format";
import { ExhibitPane } from "./ExhibitPane";
import { FindingsPane } from "./FindingsPane";
import { LabelPanel, type LabelFocus } from "./LabelPanel";
import { LetterPane } from "./LetterPane";
import { buildModel, focusClaim, highlightFor, type Selection } from "./model";
import { SelectionBar } from "./SelectionBar";
import { VaultPanel } from "./VaultPanel";

export type Tab = "page" | "findings" | "letter";
type Source = Tab | "label" | "bar";

function reducedMotion(): boolean {
  return typeof window !== "undefined" && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
}

/** Scroll an element into view inside its own pane when the pane scrolls, else in the window. */
export function revealElement(el: Element, mode: "pane" | "window" = "pane") {
  const behavior: ScrollBehavior = reducedMotion() ? "auto" : "smooth";
  const pane = el.closest<HTMLElement>(".pane");
  const paneScrolls = pane && pane.scrollHeight > pane.clientHeight + 2 && getComputedStyle(pane).overflowY !== "visible";
  if (mode === "pane" && pane && paneScrolls) {
    const pr = pane.getBoundingClientRect();
    const r = el.getBoundingClientRect();
    const head = pane.querySelector(".pane-head")?.getBoundingClientRect().height ?? 0;
    if (r.top < pr.top + head + 8 || r.bottom > pr.bottom - 8) {
      pane.scrollTo({ top: pane.scrollTop + (r.top - pr.top) - head - 24, behavior });
    }
    return;
  }
  if (mode === "window") {
    // a claim on the page is best seen in context; cards are read from their top edge
    const isClaim = (el as HTMLElement).dataset.key?.startsWith("claim:");
    el.scrollIntoView({ block: isClaim ? "center" : "start", behavior });
  }
}

const EXHIBIT_HASH = /^#exhibit-(\d+)$/;

export function CaseWorkspace({ data }: { data: CaseFile }) {
  const [exhibitIndex, setExhibitIndex] = useState(0);
  const model = useMemo(() => buildModel(data, exhibitIndex), [data, exhibitIndex]);
  const graded = data.exhibits.length > 0;
  const [tab, setTab] = useState<Tab>(graded ? "page" : "letter");
  const [selection, setSelection] = useState<Selection | null>(null);
  const [labelFocus, setLabelFocus] = useState<LabelFocus | null>(null);
  const source = useRef<Source | null>(null);
  const wsRef = useRef<HTMLDivElement>(null);
  const highlight = useMemo(() => highlightFor(model, selection), [model, selection]);

  const select = useCallback((sel: Selection | null, from: Source) => {
    source.current = from;
    setSelection((cur) => (sel && cur && cur.kind === sel.kind && cur.id === sel.id ? null : sel));
  }, []);

  /** Show another exhibit; a record selection can carry over, since records belong to the letter. */
  const switchExhibit = useCallback(
    (index: number, keep: Selection | null = null) => {
      if (index < 0 || index >= data.exhibits.length) return;
      setExhibitIndex(index);
      setSelection(keep);
      const url = `${window.location.pathname}${window.location.search}${index > 0 ? `#exhibit-${index + 1}` : ""}`;
      window.history.replaceState(window.history.state, "", url);
    },
    [data.exhibits.length],
  );

  // a link to #exhibit-2 opens that exhibit
  useEffect(() => {
    const m = EXHIBIT_HASH.exec(window.location.hash);
    if (!m) return;
    const index = Number(m[1]) - 1;
    if (index > 0 && index < data.exhibits.length) setExhibitIndex(index);
  }, [data.exhibits.length]);

  // bring related items into view in the panes the user did not click in
  useEffect(() => {
    const root = wsRef.current;
    if (!root || !selection) return;
    const from = source.current;
    const targets: string[] = [];
    const claim = focusClaim(model, selection);
    if (from !== "page" && claim) targets.push(`claim:${claim}`);
    const firstFinding = [...highlight.findings][0];
    if (from !== "findings" && firstFinding) targets.push(`finding:${firstFinding}`);
    const firstRecord = [...highlight.records][0];
    if (from !== "letter" && firstRecord) targets.push(`record:${firstRecord}`);
    const raf = requestAnimationFrame(() => {
      for (const key of targets) {
        const el = root.querySelector(`[data-key="${CSS.escape(key)}"]`);
        if (el && (el as HTMLElement).offsetParent !== null) revealElement(el);
      }
    });
    return () => cancelAnimationFrame(raf);
  }, [selection, highlight, model]);

  // from 1024px the page is always visible, so the Page tab is hidden; show findings beside it
  useEffect(() => {
    if (!graded) return;
    const mq = window.matchMedia("(min-width: 1024px)");
    const sync = () => {
      if (mq.matches) setTab((t) => (t === "page" ? "findings" : t));
    };
    sync();
    mq.addEventListener("change", sync);
    return () => mq.removeEventListener("change", sync);
  }, [graded]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") setSelection(null);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  /** Narrow screens: switch tab, then bring the item into view in the window. */
  const goTo = useCallback((nextTab: Tab, key: string | null) => {
    const wide = window.matchMedia("(min-width: 1024px)").matches;
    if (!(wide && nextTab === "page")) setTab(nextTab);
    if (!key) return;
    setTimeout(() => {
      const el = wsRef.current?.querySelector(`[data-key="${CSS.escape(key)}"]`);
      if (el) revealElement(el, wide ? "pane" : "window");
    }, 60);
  }, []);

  const openLabel = useCallback((focus: Omit<LabelFocus, "nonce">) => {
    setLabelFocus({ ...focus, nonce: Date.now() });
  }, []);

  /** From a letter record to its claim or finding, switching exhibit when it is on another one. */
  const showRecordTarget = useCallback(
    (rid: string, where: "page" | "findings") => {
      const info = model.recordById.get(rid);
      const sel: Selection = { kind: "record", id: rid };
      if (info && info.exhibit !== null && info.exhibit !== exhibitIndex) {
        source.current = "letter";
        switchExhibit(info.exhibit, sel);
      } else {
        select(sel, "letter");
      }
      const key = where === "page" ? (info?.claimId ? `claim:${info.claimId}` : null) : info?.findingId ? `finding:${info.findingId}` : null;
      goTo(where, key);
    },
    [model, exhibitIndex, switchExhibit, select, goTo],
  );

  if (!graded) {
    // not graded: the FDA records and the label, without a piece or findings
    return (
      <div className="ws-wrap">
        <div className="ws ws-compact ws-single" data-tab="letter" ref={wsRef}>
          <LetterPane
            model={model}
            highlight={highlight}
            selection={selection}
            onSelect={(s) => select(s, "letter")}
            onOpenLabel={openLabel}
            onShowTarget={showRecordTarget}
          />
        </div>
        <LabelPanel model={model} highlight={highlight} focus={labelFocus} onSelectFinding={() => undefined} />
      </div>
    );
  }

  const tabs: { id: Tab; label: string; count?: number; className?: string }[] = [
    { id: "page", label: "Page", className: "tab-page" },
    { id: "findings", label: "Findings", count: model.findings.length },
    { id: "letter", label: "FDA letter", count: data.records.length },
  ];
  const exhibit = model.exhibit;

  return (
    <div className={`ws-wrap${selection ? " has-selection" : ""}`}>
      {data.exhibits.length > 1 ? (
        <div className="exhibit-switch">
          <p className="small" id="exhibit-switch-label">
            FDA cited {plural(data.exhibits.length, "exhibit")} in this letter. Each was checked on its own.
          </p>
          <div className="segmented" role="group" aria-labelledby="exhibit-switch-label">
            {data.exhibits.map((ex, i) => (
              <button key={ex.file} type="button" aria-pressed={i === exhibitIndex} onClick={() => switchExhibit(i)}>
                {ex.name}
                <span className="count">
                  {ex.report.summary.must_fix} must fix, {ex.report.claims.length} claims
                </span>
              </button>
            ))}
          </div>
        </div>
      ) : null}
      <div className="ws-tabs" role="tablist" aria-label="Case views">
        {tabs.map((t) => (
          <button
            key={t.id}
            type="button"
            role="tab"
            id={`tab-${t.id}`}
            className={t.className}
            aria-selected={tab === t.id}
            aria-controls={`pane-${t.id}`}
            onClick={() => setTab(t.id)}
          >
            {t.label}
            {t.count !== undefined ? <span className="count">{t.count}</span> : null}
          </button>
        ))}
      </div>
      <div className="ws" data-tab={tab} ref={wsRef} key={exhibitIndex}>
        <ExhibitPane model={model} highlight={highlight} selection={selection} onSelect={(s) => select(s, "page")} />
        <FindingsPane
          model={model}
          highlight={highlight}
          selection={selection}
          onSelect={(s) => select(s, "findings")}
          onOpenLabel={openLabel}
          onShowRecord={(rid) => {
            select({ kind: "record", id: rid }, "findings");
            goTo("letter", `record:${rid}`);
          }}
        />
        <LetterPane
          model={model}
          highlight={highlight}
          selection={selection}
          onSelect={(s) => select(s, "letter")}
          onOpenLabel={openLabel}
          onShowTarget={showRecordTarget}
        />
      </div>
      <SelectionBar model={model} selection={selection} tab={tab} onClear={() => setSelection(null)} onGo={(t, key) => goTo(t, key)} />
      <LabelPanel
        model={model}
        highlight={highlight}
        focus={labelFocus}
        onSelectFinding={(fid) => select({ kind: "finding", id: fid }, "label")}
      />
      {exhibit?.vault_path ? (
        <VaultPanel
          key={exhibit.vault_path}
          path={exhibit.vault_path}
          counts={exhibit.vault_counts}
          fileName={`${data.letter.letter_id}-${exhibit.name.toLowerCase().replace(/\s+/g, "-")}-vault-annotations.json`}
          exhibitName={data.exhibits.length > 1 ? exhibit.name : null}
        />
      ) : null}
    </div>
  );
}
