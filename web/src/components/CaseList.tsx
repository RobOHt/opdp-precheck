"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import type { CaseIndexEntry } from "@/lib/data/types";
import { capitalize, firstSentence, formatDate, plural } from "@/lib/format";
import { CATEGORY_LABEL, letterTypeLabel } from "@/lib/vocab";
import { MatchBadge, SeverityBadge } from "./Badges";

type Show = "graded" | "not-graded" | "all";

/** A name as a sentence: "Janssen Biotech, Inc." keeps its own period. */
function sentence(s: string): string {
  return /[.!?]$/.test(s) ? s : `${s}.`;
}

const SHOW_LABEL: Record<Show, string> = { graded: "Graded", "not-graded": "Not graded", all: "All" };

export function CaseList({ cases }: { cases: CaseIndexEntry[] }) {
  const [query, setQuery] = useState("");
  const [show, setShow] = useState<Show>("graded");

  // /cases/?show=not-graded opens that list (links from the Results page)
  useEffect(() => {
    const value = new URLSearchParams(window.location.search).get("show");
    if (value === "graded" || value === "not-graded" || value === "all") setShow(value);
  }, []);

  const choose = (value: Show) => {
    setShow(value);
    const url = new URL(window.location.href);
    if (value === "graded") url.searchParams.delete("show");
    else url.searchParams.set("show", value);
    window.history.replaceState(window.history.state, "", url);
  };

  const counts: Record<Show, number> = {
    graded: cases.filter((c) => c.graded).length,
    "not-graded": cases.filter((c) => !c.graded).length,
    all: cases.length,
  };

  const shown = useMemo(() => {
    const q = query.trim().toLowerCase();
    return cases.filter(
      (c) =>
        (show === "all" || (show === "graded") === c.graded) &&
        (!q || [c.brand, c.company, c.generic ?? "", c.material_type, c.date].some((v) => v.toLowerCase().includes(q))),
    );
  }, [cases, query, show]);

  return (
    <>
      <div className="case-filters">
        <label className="visually-hidden" htmlFor="case-search">
          Search cases
        </label>
        <input
          id="case-search"
          type="search"
          placeholder="Search by brand, company or material"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <div className="segmented" role="group" aria-label="Which letters">
          {(Object.keys(SHOW_LABEL) as Show[]).map((key) => (
            <button key={key} type="button" aria-pressed={show === key} onClick={() => choose(key)}>
              {SHOW_LABEL[key]} <span className="muted">{counts[key]}</span>
            </button>
          ))}
        </div>
        <span className="small muted" role="status" aria-live="polite">
          {shown.length} of {cases.length} letters
        </span>
      </div>
      <ul className="case-list">
        {shown.map((c) => (
          <li key={c.letter_id} className="case-row">
            <div>
              <div className="case-title">
                <Link href={`/cases/${c.letter_id}/`}>{c.brand}</Link>
                {c.generic ? <span className="muted small" style={{ fontFamily: "var(--font-sans)", fontWeight: 400 }}> {c.generic}</span> : null}
              </div>
              <p className="case-meta">
                {letterTypeLabel(c.letter_type)}, {formatDate(c.date)}. {sentence(c.company)} {capitalize(c.material_type)}
                {c.exhibits > 1 ? `, ${c.exhibits} exhibits` : ""}.
              </p>
              {c.categories.length ? <p className="case-meta">{c.categories.map((k) => CATEGORY_LABEL[k]).join(", ")}</p> : null}
            </div>
            <div className="case-stat">
              {c.graded ? (
                <>
                  FDA letter: <strong>{c.counts.caught}</strong> caught of {c.counts.caught + c.counts.missed} graded
                  <div className="badges">
                    {c.counts.missed ? <MatchBadge status="missed" label={`${c.counts.missed} missed`} /> : null}
                    {c.counts.not_assessed ? (
                      <span className="badge badge-not_assessed">{c.counts.not_assessed} not assessed</span>
                    ) : null}
                  </div>
                </>
              ) : (
                <>
                  <span className="badge badge-not_assessed">{c.in_scope ? "Not in this run" : "Not graded"}</span>
                  <p className="case-meta" style={{ marginTop: 4 }}>
                    {firstSentence(c.scope_note)}
                  </p>
                </>
              )}
            </div>
            <div className="case-stat">
              {c.graded ? (
                <>
                  Check: {plural(c.counts.must_fix + c.counts.review + c.counts.pass, "finding")}
                  <div className="badges">
                    <SeverityBadge severity="must_fix" label={`${c.counts.must_fix} must fix`} />
                    <SeverityBadge severity="review" label={`${c.counts.review} review`} />
                    <SeverityBadge severity="pass" label={`${c.counts.pass} pass`} />
                  </div>
                </>
              ) : (
                <span className="muted">{plural(c.counts.records, "FDA record")}</span>
              )}
            </div>
          </li>
        ))}
      </ul>
      {shown.length === 0 ? <p className="muted">No letters match.</p> : null}
    </>
  );
}
