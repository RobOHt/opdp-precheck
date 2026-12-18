import type { Metadata } from "next";
import Link from "next/link";
import { BarList, PairedBars, StatTile, rateOf, type BarDatum } from "@/components/charts/Charts";
import { better, comparedRuns, tradeSentences, type ComparedRun } from "@/lib/compare";
import { loadIndex, loadResults } from "@/lib/data/server";
import type { ClaimSummary, CompareRow, ControlsBlock, DevTestRow } from "@/lib/data/types";
import { capitalize, formatDate, formatPercent, formatUsd, modelName } from "@/lib/format";
import { CATEGORY_LABEL } from "@/lib/vocab";

export const metadata: Metadata = {
  title: "Results",
  description: "How the check does against the claims and omissions the FDA cited in its letters, and what else it flags.",
};

function perPiece(v: number | null | undefined): string {
  return v === null || v === undefined ? "n/a" : v.toFixed(1);
}

function kOfN(k: number | null | undefined, n: number | null | undefined): string {
  return n ? `${k ?? 0} of ${n} (${formatPercent((k ?? 0) / n)})` : "none";
}

type SplitGroups = Record<string, ClaimSummary & { letters: number }>;

function splitBars(groups: SplitGroups | undefined): BarDatum[] {
  if (!groups) return [];
  return Object.entries(groups)
    .filter(([, g]) => g.units > 0)
    .sort(([a], [b]) => a.localeCompare(b))
    .map(([name, g]) => ({
      key: name,
      label: capitalize(name),
      rate: rateOf(g.caught, g.units),
      note: `${g.letters} ${g.letters === 1 ? "letter" : "letters"}`,
    }));
}

const PERIOD_LABEL: Record<string, string> = { before: "Before July 1, 2026", after: "From July 1, 2026" };

const KIND_LABEL: Record<string, { name: string; help: string }> = {
  label_faithful: { name: "Label faithful claims", help: "written to stay within the pinned label" },
  repaired_pair: { name: "Repaired claims", help: "an FDA cited claim rewritten so the label supports it" },
};

function controlCells(c: ControlsBlock) {
  return (
    <>
      <td className="num-cell">{c.n}</td>
      <td className="num-cell">{kOfN(c.supported_pass, c.n)}</td>
      <td className="num-cell">{kOfN(c.no_must_fix, c.n)}</td>
    </>
  );
}

/** The small table: the measures that show the trade, grouped by side, the better value of each in bold. */
/** "81%" over "127 of 156", so the two judges fit side by side on a phone. */
function share(k: number | null | undefined, n: number | null | undefined): React.ReactNode {
  if (!n) return "none";
  return (
    <>
      {formatPercent((k ?? 0) / n)}
      <span className="tiny muted" style={{ display: "block", fontWeight: 400 }}>
        {k ?? 0} of {n}
      </span>
    </>
  );
}

const TRADE_ROWS: {
  side: string;
  rows: { label: string; value: (r: CompareRow) => React.ReactNode; score: (r: CompareRow) => number | null | undefined; higher: boolean }[];
}[] = [
  {
    side: "Recall: what the FDA cited",
    rows: [
      { label: "FDA cited claims caught", value: (r) => share(r.claims_caught, r.claim_units), score: (r) => r.claims_caught, higher: true },
      { label: "Omissions caught", value: (r) => share(r.omissions_caught, r.omission_units), score: (r) => r.omissions_caught, higher: true },
    ],
  },
  {
    side: "Precision: what else it flags",
    rows: [
      {
        label: "Controls judged supported",
        value: (r) => share(r.controls_supported_pass, r.controls_n),
        score: (r) => r.controls_supported_pass,
        higher: true,
      },
      {
        label: "Controls with no must fix",
        value: (r) => share(r.controls_no_must_fix, r.controls_n),
        score: (r) => r.controls_no_must_fix,
        higher: true,
      },
      { label: "Must fix findings per piece", value: (r) => perPiece(r.must_fix_per_piece), score: (r) => r.must_fix_per_piece, higher: false },
      {
        label: "Of those, on claims no letter cites",
        value: (r) => perPiece(r.unconfirmed_must_fix_per_piece),
        score: (r) => r.unconfirmed_must_fix_per_piece,
        higher: false,
      },
    ],
  },
  {
    side: "Cost",
    rows: [
      {
        label: "Model cost per piece",
        value: (r) => (r.cost_usd !== null && r.pieces ? formatUsd(r.cost_usd / r.pieces) : "n/a"),
        score: (r) => (r.cost_usd !== null && r.pieces ? r.cost_usd / r.pieces : null),
        higher: false,
      },
    ],
  },
];

const ALL_ROWS: { label: string; value: (r: CompareRow) => string }[] = [
  { label: "Letters graded (pieces)", value: (r) => `${r.letters} (${r.pieces})` },
  { label: "FDA cited claims caught", value: (r) => formatPercent(r.claims_caught_rate) },
  { label: "Claims found on the page", value: (r) => formatPercent(r.extraction_recall) },
  { label: "Category agreement", value: (r) => formatPercent(r.category_agreement) },
  { label: "Omissions caught", value: (r) => formatPercent(r.omissions_caught_rate) },
  { label: "Evidence in the cited section, top 1", value: (r) => formatPercent(r.linking_top1) },
  { label: "Evidence in the cited section, top 3", value: (r) => formatPercent(r.linking_top3) },
  { label: "Controls judged supported", value: (r) => formatPercent(r.controls_supported_pass_rate) },
  { label: "Controls with no must fix", value: (r) => formatPercent(r.controls_no_must_fix_rate) },
  { label: "Must fix per piece", value: (r) => perPiece(r.must_fix_per_piece) },
  { label: "Must fix per piece on claims no letter cites", value: (r) => perPiece(r.unconfirmed_must_fix_per_piece) },
  { label: "Unconfirmed flags per piece", value: (r) => perPiece(r.unconfirmed_per_piece) },
  { label: "Share of flags on claims FDA cited", value: (r) => formatPercent(r.confirmed_share) },
  { label: "Cost of the run", value: (r) => formatUsd(r.cost_usd) },
  { label: "Model calls", value: (r) => (r.llm_calls === null ? "n/a" : String(r.llm_calls)) },
  { label: "Mean time per letter", value: (r) => (r.mean_duration_s === null ? "n/a" : `${r.mean_duration_s.toFixed(0)} s`) },
];

function DevTestRows({ name, rows }: { name: string | null; rows: DevTestRow[] }) {
  return (
    <>
      {rows.map((d) => (
        <tr key={`${name}-${d.key}`}>
          {name ? <td style={{ whiteSpace: "nowrap" }}>{name}</td> : null}
          <td>
            {d.key === "test" ? "Test: 2026 letters, held out" : "Development: before 2026"}
            <div className="tiny muted">
              {d.letters} letters, {d.pieces} pieces
            </div>
          </td>
          <td className="num-cell">{kOfN(d.caught, d.claim_units)}</td>
          <td className="num-cell">{kOfN(d.omissions_caught, d.omission_units)}</td>
          <td className="num-cell">
            {formatPercent(d.controls_supported_pass_rate)}
            <div className="tiny muted">of {d.controls_n}</div>
          </td>
          <td className="num-cell">{formatPercent(d.controls_no_must_fix_rate)}</td>
          <td className="num-cell">
            {perPiece(d.must_fix_per_piece)}
            <div className="tiny muted">{perPiece(d.unconfirmed_must_fix_per_piece)} unconfirmed</div>
          </td>
        </tr>
      ))}
    </>
  );
}

export default function ResultsPage() {
  const results = loadResults();
  const index = loadIndex();

  if (!results) {
    return (
      <div className="container section">
        <h1>Results</h1>
        <p className="lede">No evaluation run has been exported yet.</p>
      </div>
    );
  }

  const { run, summary: s, web: w } = results;
  const entries = new Map(index.cases.map((c) => [c.letter_id, c]));
  const notGraded = index.cases.filter((c) => !c.graded).length;
  const c = s.claims;
  const ctl = w.controls;
  const runs = comparedRuns(results);
  const [primary, other] = runs as [ComparedRun | undefined, ComparedRun | undefined];
  const judge = modelName(run.model);
  const byCategory = [...w.by_category]
    .filter((x) => x.units > 0)
    .sort((a, b) => (b.rate ?? 0) - (a.rate ?? 0) || b.units - a.units)
    .map((x) => ({ key: x.category, label: CATEGORY_LABEL[x.category], rate: rateOf(x.caught, x.units) }));
  const link = s.linking;
  // the same units as the core's linking measure: found claims whose record names a label section
  const linked = results.records.filter((r) => r.link_top1 !== undefined && r.matched);
  const linkRate = (key: "link_top1" | "link_top3" | "baseline_top1" | "baseline_top3") =>
    rateOf(linked.filter((r) => r[key]).length, linked.length);
  const periodBars = splitBars(s.splits.period).map((d) => ({ ...d, label: PERIOD_LABEL[d.key] ?? d.label }));
  const periodOrder = ["before", "after"];
  periodBars.sort((a, b) => periodOrder.indexOf(a.key) - periodOrder.indexOf(b.key));
  const groupBars: BarDatum[] = (w.material_groups ?? [])
    .filter((g) => g.units > 0)
    .map((g) => ({ key: g.group, label: g.group, rate: rateOf(g.caught, g.units), note: `${g.letters} ${g.letters === 1 ? "letter" : "letters"}` }));
  const devTest = w.dev_test.filter((d) => d.letters > 0);
  const testRow = devTest.find((d) => d.key === "test");
  const otherDevTest = (other?.row.dev_test ?? []).filter((d) => d.letters > 0);

  return (
    <div className="container section">
      <p className="eyebrow">Results</p>
      <h1>Graded against what the FDA cited</h1>
      <p className="lede">
        Each FDA letter quotes the claims it objects to and says why. Recall counts how many of those the check flags on its own.
        Precision is harder to measure, because a letter cites examples, not every problem, so the check is also run on control
        claims the label supports, and everything else it flags is counted per piece.
      </p>
      <p className="small muted" style={{ marginTop: 14, maxWidth: "60em" }}>
        These numbers are run {run.run_name}, with {judge} as the judge
        {run.finished_at ? `, finished ${formatDate(run.finished_at)}` : ""}
        {other ? `; run ${other.run} with ${other.name} is compared below` : ""}. {s.letters} letters graded ({s.pieces} pieces);{" "}
        {notGraded} more letters in the gold set were not graded (<Link href="/cases/?show=not-graded">see why</Link>). {c.units} FDA
        cited claims checkable from the label, {s.omissions.units} omissions and {ctl.n} controls; {s.presentation_not_assessed}{" "}
        presentation records not assessed. <Link href="/method/#grading">How grading works</Link>
      </p>
      {s.letters_with_errors.length ? (
        <p className="notice notice-error" style={{ marginTop: 14 }}>
          The check did not finish on {s.letters_with_errors.length} letters; they count as missed: {s.letters_with_errors.join(", ")}.
        </p>
      ) : null}

      <div className="sides" style={{ marginTop: 28 }}>
        <section aria-labelledby="recall">
          <h2 id="recall">Recall: what the FDA cited</h2>
          <div className="kpis">
            <StatTile label="FDA cited claims caught" value={formatPercent(c.caught_rate)} sub={`${c.caught} of ${c.units} flagged as not supported as written`} />
            <StatTile
              label="Omissions caught"
              value={formatPercent(s.omissions.caught_rate)}
              sub={`${s.omissions.caught} of ${s.omissions.units} missing risks or indication limits named`}
            />
            <StatTile label="Claims found on the page" value={formatPercent(c.extraction_recall)} sub={`${c.matched} of ${c.units} extracted, whatever the verdict`} />
            <StatTile label="Caught when found" value={formatPercent(c.caught_given_matched)} sub={`${c.caught} of the ${c.matched} claims found`} />
          </div>
        </section>
        <section aria-labelledby="precision">
          <h2 id="precision">Precision: what else it flags</h2>
          <div className="kpis">
            <StatTile
              label="Controls judged supported"
              value={formatPercent(ctl.supported_pass_rate)}
              sub={`${ctl.supported_pass} of ${ctl.n} claims the label supports passed`}
            />
            <StatTile label="Controls with no must fix" value={formatPercent(ctl.no_must_fix_rate)} sub={`${ctl.no_must_fix} of ${ctl.n} would not block submission`} />
            <StatTile
              label="Must fix findings per piece"
              value={perPiece(w.must_fix.per_piece)}
              sub={`${perPiece(w.must_fix.unconfirmed_per_piece)} of them on claims no letter cites`}
            />
            <StatTile
              label="Unconfirmed flags per piece"
              value={perPiece(w.unconfirmed_per_piece)}
              sub={`Of ${perPiece(w.flags_per_piece)} flags per piece; ${formatPercent(w.confirmed_share)} are on claims FDA cited`}
            />
          </div>
        </section>
      </div>
      <div className="explainer">
        <h3>Why an unconfirmed flag is not counted as wrong</h3>
        <p>
          FDA letters are not exhaustive. A letter cites the claims that make its case and says nothing about the rest of the piece.
          A flag on a claim the letter does not mention may be a real problem FDA did not list, or a false positive; the gold set
          cannot tell which. So unconfirmed flags are reported as a rate per piece rather than scored, and the controls carry the
          precision measure: claims the pinned label supports, which the check should pass.
        </p>
        <p>
          Read the two sides together. The check finds most of what FDA objects to, and it also flags more than any letter cites:
          about {perPiece(w.flags_per_piece)} flags per piece, {perPiece(w.must_fix.per_piece)} of them must fix. A reviewer still
          triages those, and {formatPercent(ctl.supported_pass_rate === null ? null : 1 - ctl.supported_pass_rate)} of the controls,
          claims the label supports, were not judged supported.
        </p>
      </div>

      {primary && other ? (
        <section aria-labelledby="judges" style={{ marginTop: 40 }}>
          <h2 id="judges">Two judges: recall against precision</h2>
          <p className="small muted" style={{ maxWidth: "60em" }}>
            The same letters, controls and pipeline, with a different model as the judge. Everything before the judge (extraction,
            retrieval and the measurement checks) is the same code. The better value in each row is in bold.
          </p>
          <div className="table-wrap" style={{ marginTop: 12, maxWidth: "52rem" }}>
            <table className="data compare-table wrap-head">
              <caption className="visually-hidden">The two judge runs compared on recall, precision and cost</caption>
              <thead>
                <tr>
                  <th scope="col">Measure</th>
                  {runs.map((r) => (
                    <th key={r.run} scope="col" className="num-cell" style={{ textTransform: "none", letterSpacing: 0 }}>
                      {r.name}
                      <div className="tiny muted" style={{ fontWeight: 400 }}>
                        {r.run}
                        {r.primary ? ", shown here" : ""}
                      </div>
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {TRADE_ROWS.map((group) => [
                  <tr key={group.side} className="group-row">
                    <th scope="colgroup" colSpan={runs.length + 1}>
                      {group.side}
                    </th>
                  </tr>,
                  ...group.rows.map((row) => {
                    const best = better(row.score(primary.row), row.score(other.row), row.higher);
                    return (
                      <tr key={row.label}>
                        <td>{row.label}</td>
                        <td className="num-cell">{best === "a" ? <strong>{row.value(primary.row)}</strong> : row.value(primary.row)}</td>
                        <td className="num-cell">{best === "b" ? <strong>{row.value(other.row)}</strong> : row.value(other.row)}</td>
                      </tr>
                    );
                  }),
                ])}
              </tbody>
            </table>
          </div>
          <p style={{ maxWidth: "60em", marginTop: 14 }}>{tradeSentences(primary, other).join(" ")}</p>
          <details className="table-view">
            <summary>Every measure, both runs</summary>
            <div className="table-wrap" style={{ marginTop: 8, maxWidth: "52rem" }}>
              <table className="data">
                <caption className="visually-hidden">Both runs, measure by measure</caption>
                <thead>
                  <tr>
                    <th scope="col">Measure</th>
                    {runs.map((r) => (
                      <th key={r.run} scope="col" className="num-cell" style={{ textTransform: "none", letterSpacing: 0 }}>
                        {r.name}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {ALL_ROWS.map((row) => (
                    <tr key={row.label}>
                      <td>{row.label}</td>
                      {runs.map((r) => (
                        <td key={r.run} className="num-cell">
                          {row.value(r.row)}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </details>
        </section>
      ) : null}

      {devTest.length ? (
        <section aria-labelledby="dev-test" style={{ marginTop: 40 }}>
          <h2 id="dev-test">Development and test letters</h2>
          <p style={{ maxWidth: "60em" }}>
            Prompts and rules were tuned only on the development letters, those dated before 2026, and their controls. The 2026
            letters were held out: nothing was tuned on them, so they are the fairer estimate of how the check does on letters it
            has not seen.{" "}
            {testRow
              ? `They are few (${testRow.letters} letters, ${testRow.claim_units} cited claims, ${testRow.controls_n} controls), so a few points either way is noise.`
              : "This run has no test letters, so it shows the development set only."}
          </p>
          <div className="table-wrap" style={{ marginTop: 12 }}>
            <table className="data wrap-head">
              <caption className="visually-hidden">Results on development and test letters</caption>
              <thead>
                <tr>
                  {other ? <th scope="col">Judge</th> : null}
                  <th scope="col">Letters</th>
                  <th scope="col" className="num-cell">
                    Claims caught
                  </th>
                  <th scope="col" className="num-cell">
                    Omissions caught
                  </th>
                  <th scope="col" className="num-cell">
                    Controls supported
                  </th>
                  <th scope="col" className="num-cell">
                    Controls no must fix
                  </th>
                  <th scope="col" className="num-cell">
                    Must fix per piece
                  </th>
                </tr>
              </thead>
              <tbody>
                <DevTestRows name={other ? judge : null} rows={devTest} />
                {other && otherDevTest.length ? <DevTestRows name={other.name} rows={otherDevTest} /> : null}
              </tbody>
            </table>
          </div>
        </section>
      ) : null}

      <section aria-labelledby="detail" style={{ marginTop: 40 }}>
        <h2 id="detail">Where it catches and where it misses</h2>
        <p className="small muted" style={{ maxWidth: "60em" }}>
          {judge}, all graded letters.
        </p>
        <div className="chart-grid two" style={{ marginTop: 16 }}>
          <BarList
            id="by-category"
            title="FDA cited claims caught, by category"
            subtitle="Share of claims in each OPDP category that the check flagged. A claim can carry more than one category."
            data={byCategory}
          />
          <PairedBars
            id="linking"
            title="Evidence in the section the FDA cited"
            subtitle={`Share of ${link.units} found claims whose linked passages fall in the label section the letter names, against BM25 retrieval alone on the same claims.`}
            primaryName="Precheck"
            baselineName="BM25 alone"
            data={[
              { key: "top1", label: "Top 1 link", primary: linkRate("link_top1"), baseline: linkRate("baseline_top1") },
              { key: "top3", label: "Any of top 3", primary: linkRate("link_top3"), baseline: linkRate("baseline_top3") },
            ]}
          />
        </div>
        <p className="small muted" style={{ marginTop: 12, maxWidth: "60em" }}>
          Category agreement: on {formatPercent(c.category_agreement)} of caught claims, at least one category the check gave matches one
          FDA gave.
        </p>
      </section>

      <section aria-labelledby="controls" style={{ marginTop: 40 }}>
        <h2 id="controls">Controls</h2>
        <p className="small muted" style={{ maxWidth: "60em" }}>
          Each control is one claim checked on its own against its pinned label. &ldquo;Judged supported&rdquo; means verdict supported
          with severity pass; &ldquo;no must fix&rdquo; also counts a review, which would not block submission.
          {ctl.errors ? ` ${ctl.errors} controls errored and count as not passed.` : ""}
        </p>
        <div className="table-wrap" style={{ marginTop: 12 }}>
          <table className="data">
            <caption className="visually-hidden">Control claims by kind</caption>
            <thead>
              <tr>
                <th scope="col">Kind</th>
                <th scope="col" className="num-cell">
                  Controls
                </th>
                <th scope="col" className="num-cell">
                  Judged supported
                </th>
                <th scope="col" className="num-cell">
                  No must fix
                </th>
              </tr>
            </thead>
            <tbody>
              {Object.entries(ctl.by_kind).map(([kind, block]) => (
                <tr key={kind}>
                  <td>
                    {KIND_LABEL[kind]?.name ?? kind}
                    {KIND_LABEL[kind] ? <div className="tiny muted">{capitalize(KIND_LABEL[kind].help)}</div> : null}
                  </td>
                  {controlCells(block)}
                </tr>
              ))}
              <tr>
                <td>
                  <strong>All controls</strong>
                </td>
                {controlCells(ctl)}
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <section aria-labelledby="splits" style={{ marginTop: 40 }}>
        <h2 id="splits">Splits</h2>
        <p className="small muted" style={{ maxWidth: "60em" }}>
          FDA cited claims caught, split three ways. Letters from before July 1, 2026 may be in the model&apos;s training data, so the
          later group is the cleaner test, but it is small. Material types are grouped; each case page keeps the type as FDA
          describes it.
        </p>
        <div className="chart-grid three" style={{ marginTop: 16 }}>
          <BarList id="split-year" title="By year" data={splitBars(s.splits.year)} />
          <BarList id="split-period" title="Before and after July 1, 2026" data={periodBars} />
          <BarList id="split-material" title="By material" data={groupBars} />
        </div>
        {w.material_groups?.length ? (
          <details className="table-view">
            <summary>Which material types are in each group</summary>
            <ul className="small" style={{ marginTop: 8 }}>
              {w.material_groups.map((g) => (
                <li key={g.group}>
                  <strong>{g.group}:</strong> {g.types.join(", ")}
                </li>
              ))}
            </ul>
          </details>
        ) : null}
      </section>

      <section aria-labelledby="per-letter" style={{ marginTop: 40 }}>
        <h2 id="per-letter">Per letter</h2>
        <p className="small muted" style={{ maxWidth: "60em" }}>
          The {s.letters} graded letters, {judge} as the judge. Flags are claims judged overstated, unsupported or needing another
          source; unconfirmed flags are on claims the letter does not cite.
        </p>
        <div className="table-wrap" style={{ marginTop: 12 }}>
          <table className="data wrap-head">
            <caption className="visually-hidden">Results for each graded letter</caption>
            <thead>
              <tr>
                <th scope="col">Letter</th>
                <th scope="col">Material</th>
                <th scope="col" className="num-cell">
                  Claims caught
                </th>
                <th scope="col" className="num-cell">
                  Omissions caught
                </th>
                <th scope="col" className="num-cell">
                  Must fix
                </th>
                <th scope="col" className="num-cell">
                  Flags
                </th>
                <th scope="col" className="num-cell">
                  Unconfirmed
                </th>
                <th scope="col" className="num-cell">
                  Cost
                </th>
              </tr>
            </thead>
            <tbody>
              {[...results.letters]
                .sort((a, b) => b.date.localeCompare(a.date))
                .map((l) => {
                  const e = entries.get(l.letter_id);
                  return (
                    <tr key={l.letter_id}>
                      <td>
                        <Link href={`/cases/${l.letter_id}/`}>{e?.brand ?? l.letter_id}</Link>
                        <div className="tiny muted">
                          {formatDate(l.date)}
                          {l.exhibits > 1 ? `, ${l.exhibits} exhibits` : ""}
                        </div>
                      </td>
                      <td>
                        {capitalize(l.material_type)}
                        {l.error ? <div className="tiny" style={{ color: "var(--must)" }}>Did not finish</div> : null}
                      </td>
                      <td className="num-cell">{l.claim_units ? `${l.claim_units_caught} of ${l.claim_units}` : "none"}</td>
                      <td className="num-cell">{l.omission_units ? `${l.omission_units_caught} of ${l.omission_units}` : "none"}</td>
                      <td className="num-cell">{e?.counts.must_fix ?? "n/a"}</td>
                      <td className="num-cell">{l.flags}</td>
                      <td className="num-cell">{l.unconfirmed_flags}</td>
                      <td className="num-cell">{formatUsd(l.cost_usd)}</td>
                    </tr>
                  );
                })}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
