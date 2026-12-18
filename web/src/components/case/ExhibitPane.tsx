"use client";

import { useMemo, useState } from "react";
import type { Claim, PageInfo, WebPiece } from "@/lib/data/types";
import { pageImageUrl } from "@/lib/data/paths";
import { claimNumber, plural } from "@/lib/format";
import { SEVERITY_LABEL } from "@/lib/vocab";
import type { CaseModel, Highlight, Selection } from "./model";

interface Props {
  model: CaseModel;
  highlight: Highlight;
  selection: Selection | null;
  onSelect: (s: Selection) => void;
}

const PAD = 2; // points of breathing room around a claim box

const SOURCE_LABEL: Record<PageInfo["source"], string> = {
  text_layer: "text layer",
  ocr: "OCR",
  mixed: "text layer and OCR",
};

function sevLabel(model: CaseModel, claimId: string): string {
  const s = model.claimSeverity.get(claimId) ?? "none";
  return s === "none" ? "No finding" : SEVERITY_LABEL[s];
}

export function ExhibitPane({ model, highlight, selection, onSelect }: Props) {
  const piece = model.piece;
  const exhibit = model.exhibit;
  const anyImage = Boolean(piece?.pages.some((p) => p.image));
  const [view, setView] = useState<"image" | "text">(anyImage ? "image" : "text");
  const located = model.claims.filter((c) => c.start >= 0 && c.page !== null);
  const unlocated = model.claims.filter((c) => c.start < 0 || c.page === null);
  const unboxed = located.filter((c) => !c.bbox).length;
  const many = model.data.exhibits.length > 1;

  return (
    <section className="pane pane-exhibit" id="pane-page" role="tabpanel" aria-labelledby="tab-page" aria-label="Promotional piece">
      <div className="pane-head">
        <h2>{many && exhibit ? `The piece: ${exhibit.name}` : "The piece"}</h2>
        {piece ? (
          <div className="exhibit-tools">
            {anyImage ? (
              <div className="segmented" role="group" aria-label="Page view">
                <button type="button" aria-pressed={view === "image"} onClick={() => setView("image")}>
                  Image
                </button>
                <button type="button" aria-pressed={view === "text"} onClick={() => setView("text")}>
                  Text
                </button>
              </div>
            ) : null}
          </div>
        ) : null}
      </div>
      <div className="pane-body">
        {!piece ? (
          <div className="notice notice-info">
            <p style={{ margin: 0 }}>There is no readable piece for this letter.</p>
          </div>
        ) : (
          <>
            <ul className="legend" aria-label="Box styles">
              <li>
                <span className="legend-swatch" /> Must fix
              </li>
              <li>
                <span className="legend-swatch sev-review" /> Review
              </li>
              <li>
                <span className="legend-swatch sev-pass" /> Pass
              </li>
              <li className="muted">{plural(located.length, "claim")} located. Select one to see its finding.</li>
            </ul>
            {exhibit?.url ? (
              <p className="tiny muted" style={{ margin: "6px 0 0" }}>
                Pages rendered from{" "}
                <a href={exhibit.url} target="_blank" rel="noreferrer">
                  the exhibit FDA published
                </a>
                {piece.pages.some((p) => p.source !== "text_layer") ? "; text read with OCR where the PDF has no text layer." : "."}
              </p>
            ) : null}
            {view === "image" && unboxed ? (
              <p className="tiny muted" style={{ margin: "6px 0 0" }}>
                {plural(unboxed, "claim")} have no box on the image. Switch to Text to see them.
              </p>
            ) : null}
            <div style={{ height: 12 }} />
            {view === "image" && anyImage ? (
              piece.pages.map((page) =>
                page.image ? (
                  <PageImage
                    key={page.index}
                    page={page}
                    pageCount={piece.pages.length}
                    claims={located.filter((c) => c.page === page.index && c.bbox)}
                    model={model}
                    highlight={highlight}
                    selection={selection}
                    onSelect={onSelect}
                  />
                ) : (
                  <PageText key={page.index} piece={piece} pageIndex={page.index} model={model} highlight={highlight} selection={selection} onSelect={onSelect} />
                ),
              )
            ) : (
              piece.pages.map((page) => (
                <PageText key={page.index} piece={piece} pageIndex={page.index} model={model} highlight={highlight} selection={selection} onSelect={onSelect} />
              ))
            )}
            {unlocated.length ? (
              <p className="small muted">
                {plural(unlocated.length, "claim")} could not be located on the page and appear only in the findings.
              </p>
            ) : null}
          </>
        )}
      </div>
    </section>
  );
}

function PageImage({
  page,
  pageCount,
  claims,
  model,
  highlight,
  selection,
  onSelect,
}: {
  page: PageInfo;
  pageCount: number;
  claims: Claim[];
  model: CaseModel;
  highlight: Highlight;
  selection: Selection | null;
  onSelect: (s: Selection) => void;
}) {
  // reading order for keyboard users: top to bottom, then left to right
  const ordered = useMemo(
    () => [...claims].sort((a, b) => (a.bbox![1] - b.bbox![1]) || (a.bbox![0] - b.bbox![0])),
    [claims],
  );
  return (
    <figure className="page-figure">
      <figcaption>
        <span>
          Page {page.index + 1} of {pageCount}
        </span>
        <a href={pageImageUrl(page.image!)} target="_blank" rel="noreferrer">
          Open full size
        </a>
      </figcaption>
      <div className="page-canvas">
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img
          src={pageImageUrl(page.image!)}
          alt={`Page ${page.index + 1} of the promotional piece as published by FDA`}
          width={Math.round(page.width)}
          height={Math.round(page.height)}
          loading={page.index === 0 ? "eager" : "lazy"}
          decoding="async"
        />
        {ordered.map((c) => {
          const [x0, y0, x1, y1] = c.bbox!;
          const sev = model.claimSeverity.get(c.id) ?? "none";
          const selected = selection?.kind === "claim" && selection.id === c.id;
          const related = !selected && highlight.claims.has(c.id);
          const style = {
            left: `${(Math.max(0, x0 - PAD) / page.width) * 100}%`,
            top: `${(Math.max(0, y0 - PAD) / page.height) * 100}%`,
            width: `${((x1 - x0 + 2 * PAD) / page.width) * 100}%`,
            height: `${((y1 - y0 + 2 * PAD) / page.height) * 100}%`,
          };
          return (
            <button
              key={c.id}
              type="button"
              data-key={`claim:${c.id}`}
              className={`claim-box sev-${sev}${selected ? " is-selected" : ""}${related ? " is-related" : ""}`}
              style={style}
              aria-pressed={selected}
              aria-label={`Claim ${claimNumber(c.id)}, ${sevLabel(model, c.id)}: ${c.text}`}
              title={`Claim ${claimNumber(c.id)}: ${c.text}`}
              onClick={() => onSelect({ kind: "claim", id: c.id })}
            >
              <span className="claim-tag" aria-hidden="true">
                {claimNumber(c.id)}
              </span>
            </button>
          );
        })}
      </div>
    </figure>
  );
}

/** Text of one page with each located claim marked. Used when a page has no image, or on request. */
function PageText({
  piece,
  pageIndex,
  model,
  highlight,
  selection,
  onSelect,
}: {
  piece: WebPiece;
  pageIndex: number;
  model: CaseModel;
  highlight: Highlight;
  selection: Selection | null;
  onSelect: (s: Selection) => void;
}) {
  const span = piece.page_spans.find(([page]) => page === pageIndex);
  if (!span) return null;
  const [, start, end] = span;
  const claims = model.claims
    .filter((c) => c.start >= start && c.start < end)
    .sort((a, b) => a.start - b.start);
  const parts: React.ReactNode[] = [];
  let pos = start;
  for (const c of claims) {
    if (c.start < pos) continue; // overlapping claim, already covered
    if (c.start > pos) parts.push(piece.text.slice(pos, c.start));
    const sev = model.claimSeverity.get(c.id) ?? "none";
    const selected = selection?.kind === "claim" && selection.id === c.id;
    const related = !selected && highlight.claims.has(c.id);
    const stop = Math.min(c.end, end);
    // an inline span with button semantics, so a claim that spans lines wraps with the text
    parts.push(
      <span
        key={c.id}
        role="button"
        tabIndex={0}
        data-key={`claim:${c.id}`}
        className={`claim-mark sev-${sev}${selected ? " is-selected" : ""}${related ? " is-related" : ""}`}
        aria-pressed={selected}
        aria-label={`Claim ${claimNumber(c.id)}, ${sevLabel(model, c.id)}: ${c.text}`}
        onClick={() => onSelect({ kind: "claim", id: c.id })}
        onKeyDown={(e) => {
          if (e.key === "Enter" || e.key === " ") {
            e.preventDefault();
            onSelect({ kind: "claim", id: c.id });
          }
        }}
      >
        <sup aria-hidden="true">{claimNumber(c.id)}</sup>
        {piece.text.slice(c.start, stop)}
      </span>,
    );
    pos = stop;
  }
  if (pos < end) parts.push(piece.text.slice(pos, end));
  return (
    <div className="text-view">
      <h3>
        Page {pageIndex + 1} text ({SOURCE_LABEL[piece.pages[pageIndex]?.source ?? "ocr"]})
      </h3>
      {parts}
    </div>
  );
}
