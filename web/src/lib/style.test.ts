/** House style: no em or en dashes and no emojis in UI copy (verbatim quotes in the data keep their own). */
import { readdirSync, readFileSync, statSync } from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";

function files(dir: string): string[] {
  return readdirSync(dir).flatMap((name) => {
    const full = path.join(dir, name);
    if (statSync(full).isDirectory()) return name === "generated" || name === "__fixtures__" ? [] : files(full);
    return /\.(tsx?|css)$/.test(name) && !name.endsWith(".test.ts") ? [full] : [];
  });
}

describe("UI copy", () => {
  const src = path.resolve(process.cwd(), "src");
  const sources = [...files(path.join(src, "app")), ...files(path.join(src, "components")), path.join(src, "lib", "site.ts"), path.join(src, "lib", "vocab.ts")];

  it("has no em or en dashes", () => {
    const hits = sources.flatMap((f) =>
      readFileSync(f, "utf8")
        .split("\n")
        .map((line, i) => [line, i] as const)
        .filter(([line]) => /[–—]/.test(line))
        .map(([, i]) => `${path.relative(src, f)}:${i + 1}`),
    );
    expect(hits).toEqual([]);
  });

  it("has no emojis", () => {
    const hits = sources.filter((f) => /\p{Emoji_Presentation}/u.test(readFileSync(f, "utf8"))).map((f) => path.relative(src, f));
    expect(hits).toEqual([]);
  });
});
