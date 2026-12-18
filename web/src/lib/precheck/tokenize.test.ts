import { describe, expect, it } from "vitest";
import { foldPlural, normalizeForTokens, tokenize } from "./tokenize";

describe("tokenize (port of precheck/retrieve/tokenize.py)", () => {
  it("keeps numbers, decimals and percents, tries the number pattern first", () => {
    expect(tokenize("75% of people (59 out of 79) weigh 88.2 pounds")).toEqual(["75%", "people", "59", "out", "79", "weigh", "88.2", "pound"]);
  });

  it("keeps hyphenated terms and also emits their parts", () => {
    expect(tokenize("chronic graft-versus-host disease")).toEqual(["chronic", "graft-versus-host", "graft", "versus", "host", "disease"]);
    expect(tokenize("axatilimab-csfr")).toEqual(["axatilimab-csfr", "axatilimab", "csfr"]);
  });

  it("drops stopwords and one letter tokens but keeps single digits", () => {
    expect(tokenize("It is a 2 week course of therapy")).toEqual(["2", "week", "course", "therapy"]);
  });

  it("folds plurals the way the core does", () => {
    expect(foldPlural("therapies")).toBe("therapy");
    expect(foldPlural("responses")).toBe("response");
    expect(foldPlural("class")).toBe("class");
    expect(foldPlural("status")).toBe("status");
    expect(foldPlural("analysis")).toBe("analysis");
    expect(foldPlural("ties")).toBe("tie");
    expect(foldPlural("75%")).toBe("75%");
  });

  it("removes trademark signs, accents and maps dashes", () => {
    expect(normalizeForTokens("Niktimvo™ naïve 1–2")).toBe("niktimvo naive 1-2");
    expect(tokenize("Niktimvo™ (axatilimab‑csfr)")).toEqual(["niktimvo", "axatilimab-csfr", "axatilimab", "csfr"]);
  });

  it("keeps thousands separators inside a number token", () => {
    expect(tokenize("4,463 patients")).toEqual(["4,463", "patient"]);
  });
});
