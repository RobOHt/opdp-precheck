"use client";

import { useMemo, useRef, useState } from "react";
import { CategoryChips, SeverityBadge } from "@/components/Badges";
import { HighlightedText } from "@/components/HighlightedText";
import { MeasurementIcon, MissedIcon, PassIcon } from "@/components/icons";
import { dailyMedSetUrl } from "@/lib/data/paths";
import type { Finding, Passage } from "@/lib/data/types";
import { claimNumber, formatDate, plural } from "@/lib/format";
import { runLocalCheck, type LocalCheck, type LocalClaimResult } from "@/lib/precheck/check";
import { JUDGE } from "@/lib/precheck/generated/python";
import { JudgeError, MAX_JUDGE_BATCHES, MAX_JUDGE_CALLS, runJudge, type JudgeRun } from "@/lib/precheck/judge";
import { JUDGE_MODEL } from "@/lib/precheck/judgePrompt";
import { fetchOpenFdaLabel, OpenFdaError, type OpenFdaLabel } from "@/lib/precheck/openfda";
import { MEASUREMENT_STATUS_LABEL, VERDICT_LABEL, checkLabel } from "@/lib/vocab";

const EXAMPLES = [
  {
    id: "niktimvo",
    label: "NIKTIMVO webpage",
    brand: "Niktimvo",
    copy: `In a study of people experiencing chronic GVHD symptoms after taking at least 2 therapies, Niktimvo delivered fast and lasting responses.
Most people achieved a response with Niktimvo. 75% of people (59 out of 79) experienced a response.
Of the people who responded to treatment, half saw their first response in 6 weeks or less.
More than half (60%) of the people who showed a response to Niktimvo continued to respond for at least 1 year.
44 out of 79 people who received Niktimvo (56%) reported improvement in the specific chronic GVHD symptoms assessed in the study.
Niktimvo is the FIRST and ONLY treatment that takes a different approach to treat chronic GVHD.`,
  },
  {
    id: "alymsys",
    label: "ALYMSYS brochure",
    brand: "Alymsys",
    copy: `Your doctor may prescribe ALYMSYS on its own, or in combination with other medication, to treat any of the following cancers.
ALYMSYS is given as an IV infusion every 2 or 3 weeks, depending on your diagnosis.
All infusions from that point until the end of your treatment will be administered over 30 minutes.
It's likely that you will experience side effects from your ALYMSYS treatment. This is normal, and most side effects will resolve over time.`,
  },
];

type Status = { kind: "idle" } | { kind: "busy"; text: string } | { kind: "error"; text: string } | { kind: "done"; text: string };

export function TryIt() {
  const [copy, setCopy] = useState("");
  const [brand, setBrand] = useState("");
  const [label, setLabel] = useState<OpenFdaLabel | null>(null);
  const [labelFor, setLabelFor] = useState<string>("");
  const [check, setCheck] = useState<LocalCheck | null>(null);
  const [status, setStatus] = useState<Status>({ kind: "idle" });
  // The API key lives only in this component's state: never in storage, cookies, logs or the URL.
  const [apiKey, setApiKey] = useState("");
  const [judge, setJudge] = useState<JudgeRun | null>(null);
  const [judgeStatus, setJudgeStatus] = useState<Status>({ kind: "idle" });
  const runId = useRef(0);

  const findings = useMemo(() => new Map((judge?.findings ?? []).map((f) => [f.claim_id ?? "", f])), [judge]);
  const titles = useMemo(() => new Map((label?.sections ?? []).map((s) => [s.id, s.title])), [label]);
  const passageById = useMemo(() => new Map((label?.passages ?? []).map((p) => [p.id, p])), [label]);

  const loadExample = (id: string) => {
    const ex = EXAMPLES.find((e) => e.id === id);
    if (!ex) return;
    setCopy(ex.copy);
    setBrand(ex.brand);
    setCheck(null);
    setJudge(null);
    setStatus({ kind: "idle" });
    setJudgeStatus({ kind: "idle" });
  };

  const run = async () => {
    const id = ++runId.current;
    const name = brand.trim();
    if (!copy.trim()) return setStatus({ kind: "error", text: "Paste some promotional copy first." });
    if (!name) return setStatus({ kind: "error", text: "Enter the drug's brand name." });
    setJudge(null);
    setJudgeStatus({ kind: "idle" });
    let current = label;
    try {
      if (!current || labelFor.toLowerCase() !== name.toLowerCase()) {
        setStatus({ kind: "busy", text: `Fetching the ${name} label from openFDA` });
        current = await fetchOpenFdaLabel(name);
        if (id !== runId.current) return;
        setLabel(current);
        setLabelFor(name);
      }
      setStatus({ kind: "busy", text: "Finding claims and checking them against the label" });
      const out = runLocalCheck(copy, current);
      if (id !== runId.current) return;
      setCheck(out);
      const n = out.results.length;
      const flagged = out.results.filter((r) => r.flags > 0).length;
      setStatus({
        kind: "done",
        text: n ? `${plural(n, "claim")} found, ${flagged} with flags.` : "No claims found. Try longer sentences.",
      });
    } catch (err) {
      if (id !== runId.current) return;
      setCheck(null);
      setStatus({ kind: "error", text: err instanceof OpenFdaError ? err.message : `Something went wrong: ${(err as Error).message}` });
    }
  };

  const runJudgeStep = async () => {
    if (!check || !label) return;
    setJudgeStatus({ kind: "busy", text: "Asking Claude to judge the claims" });
    try {
      const out = await runJudge(apiKey, label, check.piece, check.contexts, (text) => setJudgeStatus({ kind: "busy", text }));
      setJudge(out);
      let text =
        `${plural(out.findings.length, "claim")} judged in ${plural(out.calls, "call")}, ` +
        `${out.inputTokens.toLocaleString("en-US")} input and ${out.outputTokens.toLocaleString("en-US")} output tokens, about $${out.costUsd.toFixed(4)}.`;
      if (out.rejudged) text += ` ${plural(out.rejudged, "batch", "batches")} judged again after quotes failed the verbatim check.`;
      if (out.lookedAgain) text += ` ${plural(out.lookedAgain, "claim")} given a second look with more label passages.`;
      if (out.dropped.length) {
        text += ` ${plural(out.dropped.length, "quote")} failed the verbatim check and ${out.dropped.length === 1 ? "was" : "were"} dropped.`;
      }
      if (out.skippedClaims) text += ` ${plural(out.skippedClaims, "claim")} not judged: the browser judges at most ${MAX_JUDGE_BATCHES * JUDGE.BATCH_SIZE}.`;
      setJudgeStatus({ kind: "done", text });
    } catch (err) {
      setJudgeStatus({ kind: "error", text: err instanceof JudgeError ? err.message : `Something went wrong: ${(err as Error).message}` });
    }
  };

  const results = check?.results ?? null;

  return (
    <div className="try-grid">
      <div className="try-input">
        <div className="card">
          <div className="form-row">
            <label className="field" htmlFor="try-copy">
              1. Promotional copy
            </label>
            <textarea
              id="try-copy"
              value={copy}
              onChange={(e) => setCopy(e.target.value)}
              placeholder="Paste the text of a webpage, brochure or ad. One claim per sentence or line works best."
            />
            <div className="examples">
              <span className="small muted">Or load an example from a piece the FDA cited:</span>
              {EXAMPLES.map((e) => (
                <button key={e.id} type="button" className="btn btn-small" onClick={() => loadExample(e.id)}>
                  {e.label}
                </button>
              ))}
            </div>
          </div>
          <div className="form-row">
            <label className="field" htmlFor="try-brand">
              2. Drug brand name
            </label>
            <input
              id="try-brand"
              type="text"
              value={brand}
              onChange={(e) => setBrand(e.target.value)}
              placeholder="For example Niktimvo"
              autoComplete="off"
              onKeyDown={(e) => {
                if (e.key === "Enter") void run();
              }}
            />
            <p className="field-help">The current label comes from openFDA. Cases on this site use labels pinned to the letter date instead.</p>
            {label && labelFor.toLowerCase() === brand.trim().toLowerCase() ? (
              <p className="label-found">
                Using {label.brand}
                {label.generic ? ` (${label.generic.toLowerCase()})` : ""}
                {label.manufacturer ? `, ${label.manufacturer}` : ""}. Label version {label.version || "unknown"}
                {label.effective_date ? `, effective ${formatDate(label.effective_date)}` : ""}, {plural(label.passages.length, "passage")}.{" "}
                {label.setid ? (
                  <a href={dailyMedSetUrl(label.setid)} target="_blank" rel="noreferrer">
                    DailyMed
                  </a>
                ) : null}
              </p>
            ) : null}
          </div>
          <div className="form-row">
            <button type="button" className="btn btn-primary" onClick={() => void run()} disabled={status.kind === "busy"}>
              3. Run the check
            </button>
          </div>
          <hr className="rule" style={{ margin: "20px 0 16px" }} />
          <div className="form-row">
            <label className="field" htmlFor="try-key">
              4. Optional: judge with Claude
            </label>
            <input
              id="try-key"
              type="password"
              value={apiKey}
              onChange={(e) => setApiKey(e.target.value)}
              placeholder="Your Anthropic API key"
              autoComplete="off"
              spellCheck={false}
              data-1p-ignore="true"
              data-lpignore="true"
            />
            <p className="key-note">
              Your key stays in this tab&apos;s memory only. It is not saved to storage, cookies or the address bar, and it goes
              straight from your browser to api.anthropic.com. Reloading the page forgets it. The judge uses {JUDGE_MODEL} with the same
              prompt and steps as the recorded runs: {JUDGE.BATCH_SIZE} claims per call, up to {MAX_JUDGE_BATCHES} batches, a retry when
              quotes fail the verbatim check, and a second look for claims the label seemed not to support, at most{" "}
              {MAX_JUDGE_CALLS} calls in all. The status line reports the tokens and the cost.
            </p>
            <div style={{ display: "flex", gap: 8, marginTop: 10, flexWrap: "wrap" }}>
              <button
                type="button"
                className="btn"
                onClick={() => void runJudgeStep()}
                disabled={!results || results.length === 0 || !apiKey.trim() || judgeStatus.kind === "busy"}
              >
                Run the judge
              </button>
              {apiKey ? (
                <button type="button" className="btn" onClick={() => setApiKey("")}>
                  Forget key
                </button>
              ) : null}
            </div>
            <StatusLine status={judgeStatus} />
          </div>
        </div>
      </div>

      <div className="try-output" aria-live="polite">
        <StatusLine status={status} />
        {!results ? (
          <div className="card" style={{ padding: 18 }}>
            <h2 style={{ fontFamily: "var(--font-sans)", fontSize: "1.05rem" }}>What you will see</h2>
            <p className="small muted">
              Each claim in your copy, the label passages it links to, the passages that state its own figures or name its trial,
              and the measurement checks that flag numbers missing from the label, “only” and “first”, speed and duration claims,
              responder subsets, population scope and quality of life language.
            </p>
            <p className="small muted" style={{ marginBottom: 0 }}>
              Without a key this is the core&apos;s first pass, run in your browser: the same search, figure anchored passages, section
              openings and checks as the recorded runs, with BM25 only, since the browser has no embedding model. The verdict, the
              re-judge and the second look need a model, so they run only when you add a key. A second look happens only after the
              judge finds a claim unsupported or needing another reference.
            </p>
          </div>
        ) : (
          results.map((r) => (
            <ClaimResult
              key={r.claim.id}
              result={r}
              finding={findings.get(r.claim.id)}
              dropped={(judge?.dropped ?? []).filter((d) => d.startsWith(`${r.claim.id} `))}
              titles={titles}
              passages={passageById}
            />
          ))
        )}
      </div>
    </div>
  );
}

function StatusLine({ status }: { status: Status }) {
  if (status.kind === "idle") return null;
  if (status.kind === "busy")
    return (
      <p className="progress" role="status">
        <span className="spinner" aria-hidden="true" /> {status.text}
      </p>
    );
  if (status.kind === "error")
    return (
      <p className="notice notice-error" role="alert" style={{ marginTop: 10 }}>
        {status.text}
      </p>
    );
  return (
    <p className="small" role="status" style={{ marginTop: 10, color: "var(--ink-2)" }}>
      {status.text}
    </p>
  );
}

function ClaimResult({
  result,
  finding,
  dropped,
  titles,
  passages,
}: {
  result: LocalClaimResult;
  finding?: Finding;
  dropped: string[];
  titles: Map<string, string>;
  passages: Map<string, Passage>;
}) {
  const flagged = result.measurements.filter((m) => m.status === "flag");
  const others = result.measurements.filter((m) => m.status !== "flag");
  // without the judge, checks alone never mean "pass": no flags stays neutral
  const severity = finding?.severity ?? (flagged.length ? "review" : "none");
  const cited = finding?.evidence.filter((l) => l.quote) ?? [];
  const quotes = new Map<string, string[]>();
  for (const l of cited) quotes.set(l.passage_id, [...(quotes.get(l.passage_id) ?? []), l.quote as string]);
  const downgraded =
    finding && (finding.verdict === "overstated" || finding.verdict === "unsupported") && finding.severity === "review" && cited.length === 0;
  return (
    <article className={`item sev-${severity}`} style={{ marginBottom: 12 }}>
      <div className="item-head" style={{ cursor: "default" }}>
        <span className={`num sev-${severity}`}>{claimNumber(result.claim.id)}</span>
        <span className="item-title" style={{ fontFamily: "var(--font-serif)", fontWeight: 500, fontSize: "1rem" }}>
          “{result.claim.text}”
        </span>
        {finding ? (
          <SeverityBadge severity={finding.severity} label={VERDICT_LABEL[finding.verdict]} />
        ) : (
          <span className={`badge ${flagged.length ? "badge-review" : "badge-neutral"}`}>
            {flagged.length ? plural(flagged.length, "flag") : "No flags"}
          </span>
        )}
      </div>
      <div className="item-body">
        {finding ? (
          <>
            <CategoryChips categories={finding.categories} />
            <p className="message">{finding.message}</p>
            {downgraded ? <p className="xref">Review, not must fix: none of its quotes were found verbatim in the label.</p> : null}
            {cited.length || dropped.length ? (
              <ul className="checks">
                {cited.map((l) => (
                  <li key={l.anchor} className="check st-pass">
                    <span style={{ color: "var(--pass-line)" }}>
                      <PassIcon />
                    </span>
                    <span>
                      <strong>Verbatim in the label</strong>, {l.section_title || "label passage"}
                      <br />“{l.quote}”
                    </span>
                  </li>
                ))}
                {dropped.map((d) => (
                  <li key={d} className="check st-flag">
                    <span style={{ color: "var(--must-line)" }}>
                      <MissedIcon />
                    </span>
                    <span>
                      <strong>Not found verbatim, dropped</strong>
                      <br />
                      {d.replace(/^\S+ cited /, "")}
                    </span>
                  </li>
                ))}
              </ul>
            ) : null}
            {finding.suggestion ? (
              <div className="suggestion">
                <strong>Suggested rewording.</strong> {finding.suggestion}
              </div>
            ) : null}
          </>
        ) : null}
        {flagged.length ? (
          <ul className="checks">
            {flagged.map((m) => (
              <li key={m.check} className="check st-flag">
                <MeasurementIcon status="flag" />
                <span>
                  <strong>{checkLabel(m.check)}</strong>
                  <br />
                  {m.detail}
                </span>
              </li>
            ))}
          </ul>
        ) : null}
        <div>
          <h4>Linked label passages</h4>
          {result.hits.length === 0 ? (
            <p className="small muted">No passage shares terms with this claim.</p>
          ) : (
            <ul className="evidence">
              {result.hits.slice(0, 3).map((h) => (
                <li key={h.passage.id} className="passage">
                  <div className="passage-head">
                    <span>{titles.get(h.passage.section_id) ?? "Label passage"}</span>
                    <span className="muted">
                      rank {h.rank}, BM25 {h.score.toFixed(2)}
                    </span>
                  </div>
                  <HighlightedText text={h.passage.text} quotes={quotes.get(h.passage.id) ?? []} />
                </li>
              ))}
            </ul>
          )}
        </div>
        {result.anchors.length ? (
          <div>
            <h4>Passages that state the claim&apos;s figures</h4>
            <ul className="evidence">
              {result.anchors.map((pid) => {
                const p = passages.get(pid);
                if (!p) return null;
                return (
                  <li key={pid} className="passage">
                    <div className="passage-head">
                      <span>{titles.get(p.section_id) ?? "Label passage"}</span>
                      <span className="muted">anchored by a figure or trial name</span>
                    </div>
                    <HighlightedText text={p.text} quotes={quotes.get(pid) ?? []} />
                  </li>
                );
              })}
            </ul>
          </div>
        ) : null}
        {result.context.length ? (
          <details>
            <summary className="small" style={{ cursor: "pointer", color: "var(--accent)" }}>
              {result.context.length === 1 ? "1 section opening" : `${result.context.length} section openings`} also shown to the judge
            </summary>
            <ul className="evidence">
              {result.context.map((pid) => {
                const p = passages.get(pid);
                if (!p) return null;
                return (
                  <li key={pid} className="passage">
                    <div className="passage-head">
                      <span>{titles.get(p.section_id) ?? "Label passage"}</span>
                    </div>
                    {p.text}
                  </li>
                );
              })}
            </ul>
          </details>
        ) : null}
        <details>
          <summary className="small" style={{ cursor: "pointer", color: "var(--accent)" }}>
            All {result.measurements.length} checks
          </summary>
          <ul className="checks">
            {[...flagged, ...others].map((m) => (
              <li key={m.check} className={`check st-${m.status}`}>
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
        </details>
      </div>
    </article>
  );
}
