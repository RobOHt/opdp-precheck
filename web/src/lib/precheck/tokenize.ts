/**
 * The retrieval tokenizer, a line for line port of precheck/retrieve/tokenize.py. The stopwords and the
 * token pattern come from generated/python.ts. Parity: src/lib/precheck/parity.test.ts.
 *
 * 1. Remove trademark, registered, copyright and service mark signs.
 * 2. Unicode NFKD, then delete combining marks U+0300 to U+036F.
 * 3. Lowercase.
 * 4. Map the dashes U+2010 to U+2015 and U+2212 to "-".
 * 5. Find tokens, trying the number pattern first.
 * 6. Drop stopwords and one character tokens that are not digits.
 * 7. Fold plurals of tokens that start with a letter.
 * 8. After a hyphenated token, also emit its parts that survive steps 6 and 7.
 */
import { TOKENIZER } from "./generated/python";

export const STOPWORDS: ReadonlySet<string> = new Set(TOKENIZER.STOPWORDS);
export const TOKEN_PATTERN: string = TOKENIZER.TOKEN_PATTERN;

const MARKS = /[\u2122\u00ae\u00a9\u2120]/g;
const COMBINING = /[\u0300-\u036f]/g;
const DASHES = /[\u2010-\u2015\u2212]/g;

function isDigits(token: string): boolean {
  return /^[0-9]+$/.test(token);
}

function keep(token: string): boolean {
  return !STOPWORDS.has(token) && (token.length > 1 || isDigits(token));
}

export function foldPlural(token: string): string {
  if (!/^[a-z]/.test(token)) return token;
  if (token.length > 4 && token.endsWith("ies")) return `${token.slice(0, -3)}y`;
  if (token.length > 3 && token.endsWith("s") && !token.endsWith("ss") && !token.endsWith("us") && !token.endsWith("is")) {
    return token.slice(0, -1);
  }
  return token;
}

export function normalizeForTokens(text: string): string {
  const noMarks = (text ?? "").replace(MARKS, "");
  const noAccents = noMarks.normalize("NFKD").replace(COMBINING, "");
  return noAccents.toLowerCase().replace(DASHES, "-");
}

export function tokenize(text: string): string[] {
  const out: string[] = [];
  const pattern = new RegExp(TOKEN_PATTERN, "g");
  for (const m of normalizeForTokens(text).matchAll(pattern)) {
    const token = m[0];
    if (keep(token)) out.push(foldPlural(token));
    if (token.includes("-")) {
      for (const part of token.split("-")) {
        if (keep(part)) out.push(foldPlural(part));
      }
    }
  }
  return out;
}
