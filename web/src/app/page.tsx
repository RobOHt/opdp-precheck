import Link from "next/link";
import { StatTile } from "@/components/charts/Charts";
import { comparedRuns, trades } from "@/lib/compare";
import { PageCrop } from "@/components/PageCrop";
import { loadCase, loadIndex, loadResults } from "@/lib/data/server";
import type { CaseFile, Claim, Exhibit, Finding, GoldRecord, Link as EvidenceLink, Severity } from "@/lib/data/types";
import { formatDate, formatPercent, formatUsd, modelName } from "@/lib/format";
import { SITE } from "@/lib/site";
import { SEVERITY_LABEL, VERDICT_LABEL } from "@/lib/vocab";

interface Featured {
  data: CaseFile;
  exhibit: Exhibit;
  record: GoldRecord;
  claim: Claim;
  finding: Finding;
  evidence: EvidenceLink[];
}

const RANK: Record<Severity, number> = { must_fix: 0, review: 1, pass: 2 };

/** Caught FDA cited claims of a case that the check located on the page and backed with a label quote. */
function candidates(data: CaseFile): Featured[] {
  const out: Featured[] = [];
  for (const row of data.matches) {
    if (row.kind !== "claim" || !row.caught || row.exhibit === null || row.exhibit === undefined) continue;
    const exhibit = data.exhibits[row.exhibit];
    const record = data.records.find((r) => r.record_id === row.record_id);
    const finding = exhibit?.report.findings.find((f) => f.id === row.finding_id);
    const claim = exhibit?.report.claims.find((c) => c.id === row.claim_id);
    if (!exhibit || !record || !finding || !claim?.bbox) continue;
    const page = exhibit.piece.pages.find((p) => p.index === claim.page);
    const evidence = finding.evidence.filter((l) => l.quote).slice(0, 2);
    if (page?.image && evidence.length) out.push({ data, exhibit, record, claim, finding, evidence });
  }
  return out;
}

/**
 * The worked example: SITE.featuredRecord when the run caught it, else a caught claim of the featured
 * case (must fix first, shortest FDA sentence), else the graded case with the most caught records.
 */
function pickFeatured(): Featured | null {
  const index = loadIndex();
  const graded = index.cases.filter((c) => c.graded);
  const order = [
    ...graded.filter((c) => c.letter_id === SITE.featuredCase),
    ...[...graded].sort((a, b) => b.counts.caught - a.counts.caught),
  ];
  for (const entry of order) {
    const list = candidates(loadCase(entry.letter_id));
    if (!list.length) continue;
    const pinned = list.find((c) => c.record.record_id === SITE.featuredRecord);
    if (pinned) return pinned;
    list.sort((a, b) => RANK[a.finding.severity] - RANK[b.finding.severity] || a.record.fda_quote.length - b.record.fda_quote.length);
    return list[0];
  }
  return null;
}

function severityOf(exhibit: Exhibit) {
  return (claimId: string) => {
    let best: Severity | null = null;
    for (const f of exhibit.report.findings) {
      if (f.claim_id === claimId && (best === null || RANK[f.severity] < RANK[best])) best = f.severity;
    }
    return best ?? "none";
  };
}

function perPiece(v: number | null | undefined): string {
  return v === null || v === undefined ? "n/a" : v.toFixed(1);
}

export default function OverviewPage() {
  const results = loadResults();
  const index = loadIndex();
  const featured = pickFeatured();
  const page = featured?.exhibit.piece.pages.find((p) => p.index === featured.claim.page && p.image);
  const graded = index.cases.filter((c) => c.graded).length;
  const years = index.cases.map((c) => c.date.slice(0, 4)).sort();
  const runs = results ? comparedRuns(results) : [];
  const testRow = results?.web.dev_test.find((d) => d.key === "test" && d.letters > 0);

  return (
    <>
      <section className="hero">
        <div className="container">
          <p className="eyebrow">Independent demo by {SITE.author}</p>
          <h1>A pre-MLR claim check, graded against the FDA&apos;s own letters</h1>
          <p className="lede">
            It reads a promotional piece, finds each claim on the page, links the claim to the label passage that supports or
            contradicts it, and flags problems in the terms OPDP uses. Then it is scored against the claims the FDA actually cited in
            its untitled and warning letters from {years[0]} to {years[years.length - 1]}.
          </p>
          <div className="hero-actions">
            {featured ? (
              <Link className="btn btn-primary" href={`/cases/${featured.data.letter.letter_id}/`}>
                Open the {featured.data.letter.brand} case
              </Link>
            ) : null}
            <Link className="btn" href="/results/">
              See the results
            </Link>
            <Link className="btn" href="/try/">
              Try it on your own copy
            </Link>
          </div>
        </div>
      </section>

      {results ? (
        <section className="section-tight" aria-labelledby="numbers">
          <div className="container">
            <h2 id="numbers" className="visually-hidden">
              Headline numbers
            </h2>
            <p className="small muted" style={{ margin: "0 0 12px", maxWidth: "60em" }}>
              With {modelName(results.run.model)} as the judge, on {graded} graded letters ({results.summary.pieces} pieces) and{" "}
              {results.web.controls.n} control claims the label supports:
            </p>
            <div className="kpis">
              <StatTile
                label="FDA cited claims caught"
                value={formatPercent(results.summary.claims.caught_rate)}
                sub={`${results.summary.claims.caught} of ${results.summary.claims.units} claims checkable from the label`}
              />
              <StatTile
                label="Omissions caught"
                value={formatPercent(results.summary.omissions.caught_rate)}
                sub={`${results.summary.omissions.caught} of ${results.summary.omissions.units} missing risks or limits`}
              />
              <StatTile
                label="Label supported controls passed"
                value={formatPercent(results.web.controls.supported_pass_rate)}
                sub={`${results.web.controls.supported_pass} of ${results.web.controls.n}; ${formatPercent(results.web.controls.no_must_fix_rate)} with no must fix`}
              />
              <StatTile
                label="Must fix findings per piece"
                value={perPiece(results.web.must_fix.per_piece)}
                sub={`${perPiece(results.web.must_fix.unconfirmed_per_piece)} on claims no letter cites. Letters are not exhaustive, so those are not scored.`}
              />
            </div>
            {testRow ? (
              <p style={{ marginTop: 14, maxWidth: "60em" }}>
                Prompts and rules were tuned only on letters dated before 2026. On the {testRow.letters} letters from 2026, held out from
                tuning, it caught {testRow.caught} of {testRow.claim_units} FDA cited claims and passed{" "}
                {testRow.controls_supported_pass !== undefined
                  ? `${testRow.controls_supported_pass} of ${testRow.controls_n} controls (${formatPercent(testRow.controls_supported_pass_rate)})`
                  : `${formatPercent(testRow.controls_supported_pass_rate)} of ${testRow.controls_n} controls`}
                .
              </p>
            ) : null}
            {runs.length > 1 ? (
              <div className="table-wrap" style={{ marginTop: 14, maxWidth: "52rem" }}>
                <table className="data wrap-head">
                  <caption className="visually-hidden">Two judges on the same letters: recall against precision</caption>
                  <thead>
                    <tr>
                      <th scope="col">Judge</th>
                      <th scope="col" className="num-cell">
                        FDA cited claims caught
                      </th>
                      <th scope="col" className="num-cell">
                        Controls passed
                      </th>
                      <th scope="col" className="num-cell">
                        Must fix per piece
                      </th>
                      <th scope="col" className="num-cell">
                        Cost per piece
                      </th>
                    </tr>
                  </thead>
                  <tbody>
                    {runs.map((r) => (
                      <tr key={r.run}>
                        <td>
                          {r.name}
                          {r.primary ? <div className="tiny muted">shown on this site</div> : null}
                        </td>
                        <td className="num-cell">{formatPercent(r.row.claims_caught_rate)}</td>
                        <td className="num-cell">{formatPercent(r.row.controls_supported_pass_rate)}</td>
                        <td className="num-cell">{perPiece(r.row.must_fix_per_piece)}</td>
                        <td className="num-cell">{r.row.cost_usd !== null && r.row.pieces ? formatUsd(r.row.cost_usd / r.row.pieces) : "n/a"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : null}
            <p className="small muted" style={{ marginTop: 12, maxWidth: "60em" }}>
              {runs.length > 1
                ? `${trades(runs[0], runs[1])
                    .filter((t) => t.kind === "recall" || t.kind === "precision")
                    .map((t) => t.text)
                    .join(" ")} `
                : ""}
              <Link href="/results/">Both sides of the numbers</Link>
            </p>
          </div>
        </section>
      ) : null}

      {featured ? (
        <section className="section" aria-labelledby="featured">
          <div className="container">
            <p className="eyebrow">One letter, end to end</p>
            <h2 id="featured">
              {featured.data.letter.brand}, {featured.data.letter.material_type}, FDA letter of {formatDate(featured.data.letter.date)}
            </h2>
            <div className="card feature" style={{ marginTop: 18 }}>
              {page ? (
                <Link href={`/cases/${featured.data.letter.letter_id}/`} aria-label={`Open the ${featured.data.letter.brand} case`}>
                  <PageCrop
                    page={page}
                    claims={featured.exhibit.report.claims}
                    focus={featured.claim}
                    severityOf={severityOf(featured.exhibit)}
                    alt={`Part of the ${featured.data.letter.brand} page FDA published, with the claims the check located outlined`}
                  />
                </Link>
              ) : (
                <div />
              )}
              <div>
                <p className="small muted" style={{ margin: 0 }}>
                  The check located this claim on the page, found the label passage that decides it, and flagged it{" "}
                  {SEVERITY_LABEL[featured.finding.severity].toLowerCase()} as {VERDICT_LABEL[featured.finding.verdict].toLowerCase()}. The
                  FDA cited the same claim. This is the {featured.data.run?.run_name ?? "recorded"} run&apos;s output, unedited.
                </p>
                <div className="trio">
                  <div className="trio-item trio-claim">
                    <p className="eyebrow">On the page</p>
                    <blockquote>“{featured.claim.text}”</blockquote>
                  </div>
                  <div className="trio-item trio-label">
                    <p className="eyebrow">In the label, {featured.evidence[0].section_title}</p>
                    {featured.evidence.map((e) => (
                      <blockquote key={e.anchor} style={{ marginBottom: 6 }}>
                        “{e.quote}”
                      </blockquote>
                    ))}
                  </div>
                  <div className="trio-item trio-check">
                    <p className="eyebrow">What the check said</p>
                    <p>{featured.finding.message}</p>
                  </div>
                  <div className="trio-item trio-fda">
                    <p className="eyebrow">What the FDA wrote</p>
                    <blockquote>“{featured.record.fda_quote}”</blockquote>
                  </div>
                </div>
                <p style={{ marginTop: 18, marginBottom: 0 }}>
                  <Link className="btn btn-primary" href={`/cases/${featured.data.letter.letter_id}/`}>
                    See every claim on this piece
                  </Link>
                </p>
              </div>
            </div>
          </div>
        </section>
      ) : null}

      <section className="section" aria-labelledby="how">
        <div className="container">
          <p className="eyebrow">How it works</p>
          <h2 id="how">Measure first, then judge, and always cite the label</h2>
          <ol className="steps" style={{ marginTop: 18 }}>
            <li>
              <h3>Locate</h3>
              <p>Reads the PDF text layer or OCR, and finds every claim as an exact span with its box on the page.</p>
            </li>
            <li>
              <h3>Link</h3>
              <p>Retrieves the passages of the label version in force on the piece&apos;s date that bear on each claim.</p>
            </li>
            <li>
              <h3>Measure</h3>
              <p>Runs deterministic checks first: numbers that do not match, “only”, “fast”, responder subsets, population scope.</p>
            </li>
            <li>
              <h3>Judge</h3>
              <p>Claude gives a verdict in OPDP&apos;s terms. Every verdict must quote the label verbatim or it is downgraded.</p>
            </li>
          </ol>
          <p className="small muted" style={{ marginTop: 16 }}>
            The links export as Veeva Vault PromoMats annotations. All {index.cases.length} letters are browsable in{" "}
            <Link href="/cases/">Cases</Link>; the <Link href="/method/">Method</Link> page explains the grading and its limits.
          </p>
        </div>
      </section>
    </>
  );
}
