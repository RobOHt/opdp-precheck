/**
 * The exported data (web/public/data, written by scripts/export_data.py) against the shapes the pages
 * read, and the cross references the case page relies on: every claim offset, finding, match row,
 * evidence quote, page image, label file and Vault file.
 */
import { existsSync, mkdirSync, mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { afterEach, describe, expect, it } from "vitest";
import { recordStatus } from "../../components/case/model";
import { containsVerbatim } from "../precheck/text";
import { pageImageUrl } from "./paths";
import { clearDataCache, dataDir, hasLabelFile, loadCase, loadIndex, loadLabel, loadResults } from "./server";
import { DataShapeError, validateCase, validateIndex } from "./validate";

afterEach(() => {
  delete process.env.PRECHECK_WEB_DATA_DIR;
  clearDataCache();
});

const hasData = existsSync(path.join(process.cwd(), "public", "data", "index.json"));

describe.skipIf(!hasData)("exported data in web/public/data", () => {
  it("lists every letter, newest first, with counts that match the case files", () => {
    const index = loadIndex();
    expect(index.cases.length).toBeGreaterThan(0);
    const dates = index.cases.map((c) => c.date);
    expect([...dates].sort().reverse()).toEqual(dates);
    for (const entry of index.cases) {
      const c = loadCase(entry.letter_id);
      expect(c.letter.letter_id).toBe(entry.letter_id);
      expect(c.graded).toBe(entry.graded);
      expect(c.exhibits.length).toBe(entry.exhibits);
      const rows = new Map(c.matches.map((m) => [m.record_id, m]));
      const statuses = c.records.map((r) => recordStatus(r, rows.get(r.record_id) ?? null, c.graded)[0]);
      expect(statuses.filter((s) => s === "caught").length).toBe(entry.counts.caught);
      expect(statuses.filter((s) => s === "missed").length).toBe(entry.counts.missed);
      expect(statuses.filter((s) => s === "not_assessed").length).toBe(entry.counts.not_assessed);
      const must = c.exhibits.reduce((n, e) => n + e.report.summary.must_fix, 0);
      expect(must).toBe(entry.counts.must_fix);
    }
  });

  it("gives every letter that was not graded a reason and no exhibits", () => {
    for (const entry of loadIndex().cases.filter((c) => !c.graded)) {
      const c = loadCase(entry.letter_id);
      expect(c.not_graded_reason, entry.letter_id).toBeTruthy();
      expect(c.exhibits).toEqual([]);
      expect(c.matches).toEqual([]);
    }
  });

  it("keeps each exhibit's claims, findings and page images consistent", () => {
    for (const entry of loadIndex().cases.filter((c) => c.graded)) {
      const c = loadCase(entry.letter_id);
      expect(c.exhibits.length, entry.letter_id).toBeGreaterThan(0);
      for (const ex of c.exhibits) {
        const where = `${entry.letter_id} ${ex.name}`;
        const piece = ex.piece;
        for (const page of piece.pages) {
          if (page.image) expect(existsSync(path.join(dataDir(), page.image)), `${where} page ${page.index}`).toBe(true);
        }
        for (const [, start, end] of piece.page_spans) expect(start <= end && end <= piece.text.length, where).toBe(true);
        const claimIds = new Set(ex.report.claims.map((x) => x.id));
        for (const claim of ex.report.claims) {
          if (claim.start >= 0) expect(piece.text.slice(claim.start, claim.end).replace(/\s+/g, " ").trim(), where).toBe(claim.text);
        }
        for (const f of ex.report.findings) if (f.claim_id) expect(claimIds.has(f.claim_id), `${where} ${f.id}`).toBe(true);
        if (ex.vault_path) expect(existsSync(path.join(dataDir(), ex.vault_path)), where).toBe(true);
      }
    }
  });

  it("points every match row at a claim and finding that exist", () => {
    for (const entry of loadIndex().cases.filter((c) => c.graded)) {
      const c = loadCase(entry.letter_id);
      const recordIds = new Set(c.records.map((r) => r.record_id));
      for (const m of c.matches) {
        expect(recordIds.has(m.record_id)).toBe(true);
        if (m.kind === "claim" && m.claim_id) {
          const ex = c.exhibits[m.exhibit ?? -1];
          expect(ex, `${m.record_id} exhibit`).toBeTruthy();
          expect(ex.report.claims.some((x) => x.id === m.claim_id), m.record_id).toBe(true);
          if (m.finding_id) expect(ex.report.findings.some((f) => f.id === m.finding_id && f.claim_id === m.claim_id), m.record_id).toBe(true);
        }
        if (m.kind === "omission" && m.finding_id) {
          // the exporter recovers the exhibit of the catching finding
          expect(m.exhibit, `${m.record_id} exhibit`).toBeTypeOf("number");
          const ex = c.exhibits[m.exhibit as number];
          expect(ex.report.findings.some((f) => f.id === m.finding_id && f.claim_id === null), m.record_id).toBe(true);
        }
      }
    }
  });

  it("finds every evidence quote verbatim in its label passage", () => {
    for (const entry of loadIndex().cases.filter((c) => c.graded)) {
      const c = loadCase(entry.letter_id);
      const passages = new Map((c.label_excerpt?.passages ?? []).map((p) => [p.id, p.text]));
      for (const ex of c.exhibits) {
        for (const f of ex.report.findings) {
          for (const l of f.evidence) {
            expect(passages.has(l.passage_id), `${entry.letter_id} ${f.id} ${l.passage_id}`).toBe(true);
            if (l.quote) expect(containsVerbatim(passages.get(l.passage_id)!, l.quote), `${entry.letter_id} ${f.id}`).toBe(true);
          }
        }
      }
    }
  });

  it("marks a label available exactly when its file was exported", () => {
    for (const entry of loadIndex().cases) {
      const c = loadCase(entry.letter_id);
      if (!c.label) continue;
      expect(hasLabelFile(c.label.setid, c.label.version), entry.letter_id).toBe(c.label.available);
    }
    const first = loadIndex().cases.map((e) => loadCase(e.letter_id)).find((c) => c.label?.available);
    if (first?.label) expect(loadLabel(first.label.setid, first.label.version)?.setid).toBe(first.label.setid);
  });

  it("has results whose web summaries agree with the core's rows", () => {
    const r = loadResults();
    expect(r).not.toBeNull();
    if (!r) return;
    const index = loadIndex();
    expect(index.cases.filter((c) => c.graded).length).toBe(r.summary.letters);
    expect(r.summary.claims.caught).toBeLessThanOrEqual(r.summary.claims.units);
    expect(r.web.pieces).toBe(r.summary.pieces);
    expect(r.web.unconfirmed_flags).toBe(r.letters.reduce((n, l) => n + l.unconfirmed_flags, 0));
    expect(r.web.must_fix.total).toBe(index.cases.reduce((n, c) => n + c.counts.must_fix, 0));
    expect(r.web.controls.n).toBe(r.controls.length);
    expect(r.web.dev_test.reduce((n, d) => n + d.letters, 0)).toBe(r.summary.letters);
    expect(r.web.dev_test.reduce((n, d) => n + d.claim_units, 0)).toBe(r.summary.claims.units);
    // the material groups partition the graded letters and their claims
    const groups = r.web.material_groups ?? [];
    expect(groups.reduce((n, g) => n + g.letters, 0)).toBe(r.summary.letters);
    expect(groups.reduce((n, g) => n + g.units, 0)).toBe(r.summary.claims.units);
    expect(groups.reduce((n, g) => n + g.caught, 0)).toBe(r.summary.claims.caught);
    const known = new Set(["TV ad", "Online video", "HCP webpage", "Consumer webpage", "Sales aid or deck", "Email or newsletter", "Social or search ad", "Exhibit panel or print", "Other"]);
    for (const c of index.cases) expect(known.has(c.material_group ?? ""), `${c.letter_id}: ${c.material_type}`).toBe(true);
    // a comparison run carries the counts and the development and test rows the pages show
    for (const row of r.compare?.runs ?? []) {
      expect(row.claims_caught).toBeLessThanOrEqual(row.claim_units);
      expect(row.dev_test?.reduce((n, d) => n + d.claim_units, 0)).toBe(row.claim_units);
    }
    // the core's own fields, when the run has them, must agree with the exporter's
    const core = r.summary as unknown as { must_fix?: { total: number }; controls: { no_must_fix?: number } };
    if (core.must_fix) expect(r.web.must_fix.total).toBe(core.must_fix.total);
    if (core.controls.no_must_fix !== undefined) expect(r.web.controls.no_must_fix).toBe(core.controls.no_must_fix);
  });
});

describe("shape checks", () => {
  it("rejects a case file with a missing key, naming the file and key", () => {
    expect(() => validateCase("cases/x.json", { letter: {}, records: [] })).toThrow(DataShapeError);
    expect(() => validateCase("cases/x.json", { letter: {}, records: [] })).toThrow(/cases\/x\.json: missing key "graded"/);
  });

  it("rejects an unknown verdict", () => {
    const finding = { id: "f1", claim_id: null, verdict: "great", categories: [], severity: "pass", message: "", measurements: [], evidence: [] };
    const bad = {
      letter: { letter_id: "a", date: "2026-01-01", brand: "B", letter_url: "u", material_type: "m", in_scope: true },
      records: [],
      graded: true,
      exhibits: [
        {
          file: "x.pdf",
          name: "Exhibit 1",
          piece: { id: "p", pages: [], text: "", page_spans: [] },
          report: { claims: [], findings: [finding], summary: { must_fix: 0, review: 0, pass: 0, by_category: {} } },
        },
      ],
      matches: [],
    };
    expect(() => validateCase("cases/a.json", bad)).toThrow(/not a known verdict/);
  });

  it("rejects letter ids that are not file safe", () => {
    const row = {
      letter_id: "../x",
      date: "d",
      brand: "b",
      company: "c",
      material_type: "m",
      in_scope: true,
      graded: false,
      counts: { must_fix: 0, review: 0, pass: 0, records: 0, caught: 0, missed: 0, not_assessed: 0 },
    };
    expect(() => validateIndex("index.json", { cases: [row] })).toThrow(/file safe/);
  });

  it("reads from PRECHECK_WEB_DATA_DIR and fills optional fields", () => {
    const dir = mkdtempSync(path.join(tmpdir(), "precheck-web-"));
    mkdirSync(path.join(dir, "cases"));
    writeFileSync(path.join(dir, "index.json"), JSON.stringify({ run_name: "x", model: null, generated_at: null, cases: [] }));
    const minimal = {
      letter: { letter_id: "a", date: "2026-01-01", brand: "B", letter_url: "u", material_type: "m", in_scope: false },
      records: [],
      graded: false,
      exhibits: [],
      matches: [],
    };
    writeFileSync(path.join(dir, "cases", "a.json"), JSON.stringify(minimal));
    process.env.PRECHECK_WEB_DATA_DIR = dir;
    clearDataCache();
    expect(loadIndex().cases).toEqual([]);
    const c = loadCase("a");
    expect([c.label, c.run, c.label_excerpt, c.not_graded_reason, c.error]).toEqual([null, null, null, null, null]);
    expect(loadResults()).toBeNull();
  });
});

describe("page image paths", () => {
  it("accepts data relative and repository relative paths", () => {
    expect(pageImageUrl("pages/x/0.jpg")).toMatch(/\/data\/pages\/x\/0\.jpg$/);
    expect(pageImageUrl("web/public/data/pages/x/0.jpg")).toMatch(/\/data\/pages\/x\/0\.jpg$/);
    expect(pageImageUrl("https://example.org/a.jpg")).toBe("https://example.org/a.jpg");
  });
});
