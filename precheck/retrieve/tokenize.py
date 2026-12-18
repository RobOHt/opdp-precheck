"""The retrieval tokenizer. The web app's TypeScript port must match it exactly (see `parity`).

Steps, in order:

1. Remove the trademark, registered, copyright and service mark signs (U+2122, U+00AE, U+00A9,
   U+2120). They must go before step 2, which would turn "TM" into letters.
2. Unicode NFKD, then delete combining marks U+0300 to U+036F ("naïve" -> "naive").
3. Lowercase.
4. Map the dashes U+2010 to U+2015 and U+2212 (minus) to "-".
5. Find tokens with the regular expression `[0-9]+(?:[.,][0-9]+)*%?|[a-z0-9]+(?:-[a-z0-9]+)*`, scanning
   left to right and trying the number pattern first: "75%", "1.5", "88.2", "graft-versus-host",
   "axatilimab-csfr". Only ASCII letters and digits count as word characters.
6. Drop stopwords (`STOPWORDS`) and one character tokens that are not digits.
7. Fold plurals of word tokens (tokens that start with a letter): a token longer than 4 characters
   ending in "ies" becomes "...y" ("therapies" -> "therapy"); otherwise a token longer than 3
   characters ending in "s", but not in "ss", "us" or "is", loses the "s" ("responses" -> "response").
8. After a hyphenated token, also emit its parts that survive steps 6 and 7, so "graft versus host"
   still matches "graft-versus-host".
"""
from __future__ import annotations

import re
import unicodedata

STOPWORDS = frozenset({
    "a", "an", "and", "are", "as", "at", "be", "been", "but", "by", "can", "for", "from", "had", "has",
    "have", "if", "in", "into", "is", "it", "its", "may", "of", "on", "or", "than", "that", "the",
    "their", "these", "they", "this", "those", "to", "was", "were", "which", "who", "will", "with",
    "you", "your",
})
_MARKS = re.compile("[\u2122\u00ae\u00a9\u2120]")
_COMBINING = re.compile("[\u0300-\u036f]")
_DASHES = re.compile("[\u2010-\u2015\u2212]")
TOKEN_PATTERN = r"[0-9]+(?:[.,][0-9]+)*%?|[a-z0-9]+(?:-[a-z0-9]+)*"
_TOKEN = re.compile(TOKEN_PATTERN)


def _keep(token: str) -> bool:
    return token not in STOPWORDS and (len(token) > 1 or token.isdigit())


def fold_plural(token: str) -> str:
    if not token[:1].isalpha():
        return token
    if len(token) > 4 and token.endswith("ies"):
        return token[:-3] + "y"
    if len(token) > 3 and token.endswith("s") and not token.endswith(("ss", "us", "is")):
        return token[:-1]
    return token


def normalize_for_tokens(text: str) -> str:
    text = _MARKS.sub("", text)
    text = _COMBINING.sub("", unicodedata.normalize("NFKD", text))
    return _DASHES.sub("-", text.lower())


def tokenize(text: str) -> list[str]:
    out: list[str] = []
    for token in _TOKEN.findall(normalize_for_tokens(text)):
        if _keep(token):
            out.append(fold_plural(token))
        if "-" in token:
            out.extend(fold_plural(part) for part in token.split("-") if _keep(part))
    return out
