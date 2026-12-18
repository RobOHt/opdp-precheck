import { describe, expect, it } from "vitest";
import recorded from "./__fixtures__/openfda-niktimvo.json";
import { runLocalCheck } from "./check";
import { LabelIndex } from "./labelIndex";
import { labelFromOpenFda, openFdaLabelUrl, sentences, tableRows } from "./openfda";
import { boxedWarningText, indicationText } from "./spl";

const result = recorded.results[0] as unknown as Record<string, unknown>;

describe("openFDA label adapter", () => {
  it("builds the query URL the task specifies", () => {
    expect(openFdaLabelUrl("Niktimvo")).toBe('https://api.fda.gov/drug/label.json?search=openfda.brand_name:%22Niktimvo%22&limit=1');
    expect(openFdaLabelUrl(' Breztri "Aerosphere" ')).toBe("https://api.fda.gov/drug/label.json?search=openfda.brand_name:%22Breztri%20Aerosphere%22&limit=1");
  });

  it("reads metadata and splits sections into numbered subsections", () => {
    const label = labelFromOpenFda(result);
    expect(label.setid).toBe("bb6dba23-e7a6-4765-a1e6-b9e277ce0381");
    expect(label.version).toBe(9);
    expect(label.brand).toBe("NIKTIMVO");
    const titles = label.sections.map((s) => s.title);
    expect(titles).toContain("14 CLINICAL STUDIES");
    expect(titles.some((t) => t.startsWith("5.1 Infusion-Related Reactions"))).toBe(true);
    // the SPL section codes let the ported checks find the indication, as precheck/labels/spl.py does
    expect(indicationText(label)).toContain("at least two prior lines of systemic therapy");
    expect(boxedWarningText(label)).toBe("");
    for (const p of label.passages) {
      expect(p.text.length).toBeGreaterThan(0);
      expect(p.id.startsWith(p.section_id)).toBe(true);
    }
  });

  it("turns table rows into passages", () => {
    const rows = tableRows("<table><caption>Table 5: Efficacy</caption><tr><td>Complete response</td><td>0 (0%)</td></tr></table>");
    expect(rows).toEqual(["Table 5: Efficacy | Complete response | 0 (0%)"]);
    const label = labelFromOpenFda(result);
    expect(label.passages.some((p) => p.kind === "table_row" && p.text.includes("Complete response"))).toBe(true);
  });

  it("keeps decimals and abbreviations inside sentences", () => {
    expect(sentences("The median was 1.5 months (range, 0.9 to 5.1 months). See e.g. Table 5. Done.")).toEqual([
      "The median was 1.5 months (range, 0.9 to 5.1 months).",
      "See e.g. Table 5.",
      "Done.",
    ]);
  });

  it("retrieves the efficacy passages for a response claim", () => {
    const label = labelFromOpenFda(result);
    const hits = new LabelIndex(label).search("75% of people (59 out of 79) experienced a response", 5);
    expect(hits.length).toBeGreaterThan(0);
    const titles = new Map(label.sections.map((s) => [s.id, s.title]));
    expect(titles.get(hits[0].passage.section_id)).toMatch(/^14/);
    expect(hits.map((h) => h.passage.text).join(" ")).toContain("75%");
  });

  it("runs the whole local check on pasted copy", () => {
    const label = labelFromOpenFda(result);
    const out = runLocalCheck("Niktimvo may offer fast and lasting responses.\nMost people achieved a response with Niktimvo.", label);
    expect(out.results.map((r) => r.claim.text)).toEqual([
      "Niktimvo may offer fast and lasting responses.",
      "Most people achieved a response with Niktimvo.",
    ]);
    expect(out.contexts.map((c) => c.claim.id)).toEqual(out.results.map((r) => r.claim.id));
    const timing = out.results[0].measurements.find((m) => m.check === "timing_claim");
    expect(timing?.status).toBe("flag");
  });
});
