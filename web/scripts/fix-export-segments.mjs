// Post-build fix for a Windows-only Next.js static export bug (seen in 16.5.3).
//
// The client router prefetches per-segment payloads from dotted file names such as
//   out/cases/__next.cases.__PAGE__.txt
// but on Windows the export joins the segment path with backslashes, so it writes
//   out/cases/__next.cases/__PAGE__.txt
// (a folder), and every prefetch 404s. This script moves each such file to the dotted name the
// client asks for. On Linux and macOS the export is already correct and this does nothing.
import { readdirSync, renameSync, rmSync, statSync } from "node:fs";
import { join, relative, sep } from "node:path";
import { fileURLToPath } from "node:url";

const out = fileURLToPath(new URL("../out", import.meta.url));

function filesUnder(dir) {
  const found = [];
  for (const name of readdirSync(dir)) {
    const full = join(dir, name);
    if (statSync(full).isDirectory()) found.push(...filesUnder(full));
    else found.push(full);
  }
  return found;
}

let moved = 0;
function walk(dir) {
  for (const name of readdirSync(dir)) {
    const full = join(dir, name);
    if (!statSync(full).isDirectory()) continue;
    if (name.startsWith("__next.")) {
      for (const file of filesUnder(full)) {
        const parts = relative(full, file).split(sep);
        renameSync(file, join(dir, [name, ...parts].join(".")));
        moved += 1;
      }
      rmSync(full, { recursive: true, force: true });
    } else {
      walk(full);
    }
  }
}

try {
  walk(out);
  console.log(moved ? `fix-export-segments: renamed ${moved} segment files to their dotted names` : "fix-export-segments: nothing to fix");
} catch (err) {
  console.error(`fix-export-segments: ${err.message}`);
  process.exit(1);
}
