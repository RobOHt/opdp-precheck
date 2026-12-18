/**
 * Python regular expressions as JavaScript RegExps, with Python's semantics for str patterns.
 *
 * Python's \b, \w and \d are Unicode aware: "²" and "é" are word characters, so "years²" has no word
 * boundary after "years". JavaScript's are ASCII only. pyToJs rewrites them to Unicode property classes
 * (\w as [\p{L}\p{N}_], \d as \p{Nd}, \b as the lookaround pair) and every pattern is compiled with the
 * u flag. The generator (scripts/gen_from_python.py) already rejects syntax JavaScript can not run.
 */

export interface PatternSpec {
  readonly source: string;
  readonly flags: string;
}

const WORD = "\\p{L}\\p{N}_";
const BOUNDARY = `(?:(?<=[${WORD}])(?![${WORD}])|(?<![${WORD}])(?=[${WORD}]))`;
const NOT_BOUNDARY = `(?:(?<=[${WORD}])(?=[${WORD}])|(?<![${WORD}])(?![${WORD}]))`;
const SYNTAX = "^$\\.*+?()[]{}|/";

/** Rewrite a Python pattern for a JavaScript RegExp with the u flag. */
export function pyToJs(src: string): string {
  let out = "";
  let inClass = false;
  for (let i = 0; i < src.length; i++) {
    const c = src[i];
    if (c === "\\" && i + 1 < src.length) {
      const n = src[++i];
      if (inClass) {
        if (n === "w") out += WORD;
        else if (n === "d") out += "\\p{Nd}";
        else if (/[A-Za-z0-9]/.test(n) || SYNTAX.includes(n) || n === "-") out += `\\${n}`;
        else out += n; // an identity escape the u flag forbids, such as \' or \#
        continue;
      }
      if (n === "b") out += BOUNDARY;
      else if (n === "B") out += NOT_BOUNDARY;
      else if (n === "w") out += `[${WORD}]`;
      else if (n === "W") out += `[^${WORD}]`;
      else if (n === "d") out += "\\p{Nd}";
      else if (n === "D") out += "\\P{Nd}";
      else if (/[A-Za-z0-9]/.test(n) || SYNTAX.includes(n)) out += `\\${n}`;
      else out += n;
      continue;
    }
    if (inClass) {
      if (c === "]") inClass = false;
      out += c;
      continue;
    }
    if (c === "[") {
      inClass = true;
      out += c;
      if (src[i + 1] === "^") out += src[++i];
      if (src[i + 1] === "]") {
        out += "\\]"; // a leading "]" is a literal in Python
        i++;
      }
      continue;
    }
    if (c === "{") {
      const q = /^\{\d+(?:,\d*)?\}/.exec(src.slice(i));
      if (q) {
        out += q[0];
        i += q[0].length - 1;
      } else out += "\\{";
      continue;
    }
    if (c === "}" || c === "]") {
      out += `\\${c}`; // lone brackets are literals in Python, errors under the u flag
      continue;
    }
    out += c;
  }
  return out;
}

function withU(flags: string): string {
  return flags.includes("u") ? flags : `${flags}u`;
}

const cache = new Map<string, RegExp>();

/** A fresh global RegExp from a Python pattern (safe for matchAll and exec loops). */
export function globalRe(source: string, flags = "i"): RegExp {
  const f = flags.includes("g") ? flags : `${flags}g`;
  return new RegExp(pyToJs(source), withU(f));
}

/** A cached non global RegExp from a Python pattern, for test() and search(). */
export function re(source: string, flags = "i"): RegExp {
  const key = `${flags}/${source}`;
  let r = cache.get(key);
  if (!r) {
    r = new RegExp(pyToJs(source), withU(flags.replace("g", "")));
    cache.set(key, r);
  }
  return r;
}

export function fromSpec(spec: PatternSpec, extraFlags = ""): RegExp {
  return re(spec.source, `${spec.flags}${extraFlags}`);
}

export function globalFromSpec(spec: PatternSpec): RegExp {
  return globalRe(spec.source, spec.flags);
}

/** Python's re.escape for literal phrases. */
export function escapeRe(s: string): string {
  return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}
