import type { Metadata } from "next";
import Link from "next/link";
import { MatchBadge, SeverityBadge } from "@/components/Badges";
import { CaseWorkspace } from "@/components/case/CaseWorkspace";
import { recordStatus } from "@/components/case/model";
import { loadCase, loadIndex } from "@/lib/data/server";
import type { CaseFile } from "@/lib/data/types";
import { formatDate, formatUsd, plural } from "@/lib/format";
import { letterTypeLabel } from "@/lib/vocab";

export const dynamicParams = false;

type Params = { params: Promise<{ id: string }> };

export function generateStaticParams() {
  return loadIndex().cases.map((c) => ({ id: c.letter_id }));
}

export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const { id } = await params;
  const data = loadCase(id);
  return {
    title: `${data.letter.brand} (${formatDate(data.letter.date)})`,
    description: data.graded
      ? `${data.letter.brand}: the ${data.letter.material_type} FDA cited, checked claim by claim against the pinned label.`
      : `${data.letter.brand}: the FDA letter's records. This letter was not graded.`,
  };
}

function stepsSummary(steps: string[]): { name: string; count: number }[] {
  const out: { name: string; count: number }[] = [];
  for (const s of steps) {
    const last = out[out.length - 1];
    if (last && last.name === s) last.count += 1;
    else out.push({ name: s, count: 1 });
  }
  return out;
}

function runFacts(data: CaseFile) {
  const runs = data.exhibits.map((e) => e.report.run);
  return {
    calls: runs.reduce((n, r) => n + r.llm_calls, 0),
    cost: runs.some((r) => r.cost_usd !== null) ? runs.reduce((n, r) => n + (r.cost_usd ?? 0), 0) : null,
    replayed: runs.length > 0 && runs.every((r) => r.provider === "replay"),
    steps: runs[0]?.steps ?? [],
  };
}

export default async function CasePage({ params }: Params) {
  const { id } = await params;
  const data = loadCase(id);
  const { letter, run } = data;
  const rows = new Map(data.matches.map((m) => [m.record_id, m]));
  const statuses = data.records.map((r) => recordStatus(r, rows.get(r.record_id) ?? null, data.graded)[0]);
  const caught = statuses.filter((s) => s === "caught").length;
  const missed = statuses.filter((s) => s === "missed").length;
  const notAssessed = statuses.filter((s) => s === "not_assessed").length;
  const sum = (key: "must_fix" | "review" | "pass") => data.exhibits.reduce((n, e) => n + e.report.summary[key], 0);
  const facts = runFacts(data);
  const many = data.exhibits.length > 1;
  // a graded case needs the wide workspace; a letter that was not graded reads better at text width
  const container = data.graded ? "container container-wide" : "container";

  return (
    <>
      <div className={`${container} case-head`}>
        <p className="breadcrumb">
          <Link href="/cases/">Cases</Link> / {letter.brand}
        </p>
        <h1>
          {letter.brand} {letter.generic ? <span className="generic">({letter.generic})</span> : null}
        </h1>
        <ul className="meta-line">
          <li>{letterTypeLabel(letter.letter_type)}</li>
          <li aria-hidden="true">·</li>
          <li>{formatDate(letter.date)}</li>
          <li aria-hidden="true">·</li>
          <li>{letter.company}</li>
          <li aria-hidden="true">·</li>
          <li>{letter.material_type}</li>
        </ul>
        <p className="small muted" style={{ margin: "8px 0 0", maxWidth: "60em" }}>
          {letter.material_description}
        </p>
        <div className="source-links">
          <a href={letter.letter_url} target="_blank" rel="noreferrer">
            FDA letter (PDF)
          </a>
          {letter.exhibit_urls.map((u, i) => (
            <a key={u} href={u} target="_blank" rel="noreferrer">
              Exhibit FDA published{letter.exhibit_urls.length > 1 ? ` ${i + 1}` : ""}
            </a>
          ))}
          {data.label ? (
            <a href="#label-heading">
              Label: {data.label.brand} version {data.label.version}
              {data.label.effective_date ? `, effective ${formatDate(data.label.effective_date)}` : ""}
            </a>
          ) : null}
        </div>

        {!data.graded ? (
          <div className="notice notice-info scope-note">
            <p style={{ margin: 0 }}>
              <strong>{letter.in_scope ? "Not in this run." : "Not graded: out of scope."}</strong> {data.not_graded_reason}
            </p>
            <p className="small" style={{ margin: "8px 0 0" }}>
              The FDA records are below, marked not assessed. They do not count in the results.{" "}
              <Link href="/method/#scope">What makes a letter in scope</Link>
            </p>
          </div>
        ) : null}
        {data.error ? (
          <div className="notice notice-error scope-note">
            <strong>The check did not finish on this letter.</strong> {data.error}
          </div>
        ) : null}

        {data.graded ? (
          <div className="summary-strip">
            <section className="summary-box" aria-labelledby="sum-check">
              <h2 id="sum-check">Pre-MLR check{many ? `, ${data.exhibits.length} exhibits` : ""}</h2>
              <ul className="summary-counts">
                <li>
                  <strong>{sum("must_fix")}</strong> <SeverityBadge severity="must_fix" />
                </li>
                <li>
                  <strong>{sum("review")}</strong> <SeverityBadge severity="review" />
                </li>
                <li>
                  <strong>{sum("pass")}</strong> <SeverityBadge severity="pass" />
                </li>
              </ul>
            </section>
            <section className="summary-box" aria-labelledby="sum-letter">
              <h2 id="sum-letter">Against the FDA letter</h2>
              <ul className="summary-counts">
                <li>
                  <strong>
                    {caught}
                    {caught + missed ? <span className="small muted" style={{ fontWeight: 400 }}> of {caught + missed}</span> : null}
                  </strong>{" "}
                  <MatchBadge status="caught" />
                </li>
                <li>
                  <strong>{missed}</strong> <MatchBadge status="missed" />
                </li>
                <li>
                  <strong>{notAssessed}</strong> <MatchBadge status="not_assessed" />
                </li>
              </ul>
            </section>
            <section className="summary-box" aria-labelledby="sum-run">
              <h2 id="sum-run">Run</h2>
              <p className="small" style={{ margin: 0 }}>
                {run?.mode === "rules" ? "Rules only" : `${run?.model ?? "Model"} judge`}, {plural(facts.calls, "model call")}
                {facts.cost !== null ? `, ${formatUsd(facts.cost)}` : ""}.{" "}
                {facts.replayed ? "Replayed from recorded model responses." : ""}
              </p>
              <ol className="run-steps" aria-label="Pipeline steps in order">
                {stepsSummary(facts.steps).map((s, i) => (
                  <li key={`${s.name}-${i}`}>
                    {s.name}
                    {s.count > 1 ? ` x${s.count}` : ""}
                  </li>
                ))}
              </ol>
              {run ? (
                <p className="tiny muted" style={{ margin: "6px 0 0" }}>
                  Evaluation run {run.run_name}, pipeline {run.pipeline_version}.
                </p>
              ) : null}
            </section>
          </div>
        ) : null}

        {data.graded && letter.scope_note ? (
          <details className="case-note">
            <summary>Notes on this case from the gold set</summary>
            <p>{letter.scope_note}</p>
          </details>
        ) : null}
      </div>
      <div className={container}>
        <CaseWorkspace data={data} />
      </div>
    </>
  );
}
