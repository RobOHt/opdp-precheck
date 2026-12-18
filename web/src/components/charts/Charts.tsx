/**
 * Hand rolled HTML bar charts, following the dataviz skill: thin bars (14px) from one baseline,
 * 4px rounded data end, one hue for a single series (slot 1 blue), the emphasis form (accent vs the
 * de-emphasis gray) for Precheck against the BM25 baseline, a legend whenever there are two series,
 * direct value labels, hover and keyboard tooltips with the counts, and a table view for each chart.
 * The gray fails the chroma floor by design (it is de-emphasis, not a category) and sits below 3:1,
 * which the visible labels and the table view relieve.
 */
import { formatPercent } from "@/lib/format";

/** k of n, and k / n (null when n is 0). */
export interface Rate {
  k: number;
  n: number;
  value: number | null;
}

export function rateOf(k: number, n: number): Rate {
  return { k, n, value: n ? k / n : null };
}

export interface BarDatum {
  key: string;
  label: string;
  rate: Rate;
  note?: string;
}

function pct(rate: Rate): number {
  return rate.value === null ? 0 : Math.max(0, Math.min(1, rate.value)) * 100;
}

function Axis() {
  return (
    <div className="chart-axis" aria-hidden="true">
      <span />
      <div className="ticks">
        <span>0%</span>
        <span>50%</span>
        <span>100%</span>
      </div>
    </div>
  );
}

function RateTable({
  caption,
  rows,
  kName = "Caught",
  nName = "Graded",
}: {
  caption: string;
  rows: { label: string; rate: Rate; extra?: string }[];
  kName?: string;
  nName?: string;
}) {
  return (
    <details className="table-view">
      <summary>Table view</summary>
      <div className="table-wrap" style={{ marginTop: 8 }}>
        <table className="data">
          <caption className="visually-hidden">{caption}</caption>
          <thead>
            <tr>
              <th scope="col">Group</th>
              <th scope="col" className="num-cell">
                {kName}
              </th>
              <th scope="col" className="num-cell">
                {nName}
              </th>
              <th scope="col" className="num-cell">
                Rate
              </th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r, i) => (
              <tr key={`${r.label}-${i}`}>
                <th scope="row" style={{ fontWeight: 500, textTransform: "none", letterSpacing: 0, color: "var(--ink-2)", background: "none", fontSize: "0.86rem" }}>
                  {r.label}
                  {r.extra ? <span className="muted"> {r.extra}</span> : null}
                </th>
                <td className="num-cell">{r.rate.k}</td>
                <td className="num-cell">{r.rate.n}</td>
                <td className="num-cell">{formatPercent(r.rate.value)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </details>
  );
}

/** One series of rates as horizontal bars. Sorted by the caller. */
export function BarList({ id, title, subtitle, data }: { id: string; title: string; subtitle?: string; data: BarDatum[] }) {
  return (
    <figure className="chart" aria-labelledby={`${id}-title`}>
      <h3 id={`${id}-title`}>{title}</h3>
      {subtitle ? <p className="chart-sub">{subtitle}</p> : null}
      <ul className="bars">
        {data.map((d) => (
          <li
            key={d.key}
            className="bar-row"
            tabIndex={0}
            aria-label={`${d.label}: ${formatPercent(d.rate.value)}, ${d.rate.k} of ${d.rate.n}`}
          >
            <span className="bar-name" aria-hidden="true">
              {d.label} <span className="n">n={d.rate.n}</span>
            </span>
            <span className="bar-track" aria-hidden="true">
              <span className="bar" style={{ width: `${pct(d.rate)}%` }} />
              <span className="bar-value">{formatPercent(d.rate.value)}</span>
              <span className="bar-tip" role="tooltip">
                {d.rate.k} of {d.rate.n}
                {d.note ? `, ${d.note}` : ""}
              </span>
            </span>
          </li>
        ))}
      </ul>
      <Axis />
      <RateTable caption={title} rows={data.map((d) => ({ label: d.label, rate: d.rate }))} />
    </figure>
  );
}

export interface PairDatum {
  key: string;
  label: string;
  primary: Rate;
  baseline: Rate;
}

/** Precheck (accent) against a baseline (gray) for each row. */
export function PairedBars({
  id,
  title,
  subtitle,
  primaryName,
  baselineName,
  data,
}: {
  id: string;
  title: string;
  subtitle?: string;
  primaryName: string;
  baselineName: string;
  data: PairDatum[];
}) {
  return (
    <figure className="chart" aria-labelledby={`${id}-title`}>
      <h3 id={`${id}-title`}>{title}</h3>
      {subtitle ? <p className="chart-sub">{subtitle}</p> : null}
      <ul className="chart-legend" aria-label="Legend">
        <li>
          <span className="sw" aria-hidden="true" /> {primaryName}
        </li>
        <li>
          <span className="sw muted" aria-hidden="true" /> {baselineName}
        </li>
      </ul>
      <ul className="bars">
        {data.map((d) => (
          <li
            key={d.key}
            className="bar-row"
            tabIndex={0}
            aria-label={`${d.label}: ${primaryName} ${formatPercent(d.primary.value)}, ${baselineName} ${formatPercent(d.baseline.value)}`}
          >
            <span className="bar-name" aria-hidden="true">
              {d.label} <span className="n">n={d.primary.n}</span>
            </span>
            <span className="bar-group" aria-hidden="true">
              <span className="bar-track">
                <span className="bar" style={{ width: `${pct(d.primary)}%` }} />
                <span className="bar-value">{formatPercent(d.primary.value)}</span>
              </span>
              <span className="bar-track">
                <span className="bar muted" style={{ width: `${pct(d.baseline)}%` }} />
                <span className="bar-value" style={{ fontWeight: 500, color: "var(--ink-2)" }}>
                  {formatPercent(d.baseline.value)}
                </span>
              </span>
              <span className="bar-tip" role="tooltip">
                {primaryName} {d.primary.k} of {d.primary.n}; {baselineName} {d.baseline.k} of {d.baseline.n}
              </span>
            </span>
          </li>
        ))}
      </ul>
      <Axis />
      <RateTable
        caption={title}
        rows={data.flatMap((d) => [
          { label: `${d.label}`, rate: d.primary, extra: `(${primaryName})` },
          { label: `${d.label}`, rate: d.baseline, extra: `(${baselineName})` },
        ])}
      />
    </figure>
  );
}

export function StatTile({ label, value, sub }: { label: string; value: string; sub?: React.ReactNode }) {
  return (
    <div className="kpi">
      <p className="kpi-label">{label}</p>
      <p className="kpi-value">{value}</p>
      {sub ? <p className="kpi-sub">{sub}</p> : null}
    </div>
  );
}
