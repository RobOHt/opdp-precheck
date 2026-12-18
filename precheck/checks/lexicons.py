"""Phrase lists for the measurement checks, as regular expressions (matched case-insensitively).

Each list is written from the language OPDP letters quote. Patterns are deliberately specific: "first"
alone is everywhere in a label ("first response", "first dose"), so only claim-like uses are listed.
"""
from __future__ import annotations

import re

EXCLUSIVITY = [
    r"\bfirst[\s-]+and[\s-]+only\b",
    r"\bfirst[\s-]+in[\s-]+class\b",
    r"\bfirst[\s-]+of[\s-]+its[\s-]+kind\b",
    r"\b(?:is\s+)?the\s+first\s+(?:and\s+only\s+)?(?:fda[\s-]+approved|approved|treatment|therapy|medicine|medication|drug|biologic|option|product)\b",
    r"\bfirst\s+(?:fda[\s-]+)?approved\b",
    r"\b(?:is\s+)?the\s+only\b(?!\s+(?:if|when|way|time))",
    r"\bonly\s+(?:fda[\s-]+)?approved\b",
    r"(?<!\w)#\s?1\b",
    r"\bnumber[\s-]+one\b",
    r"\bno\.\s?1\b",
    r"\bleading\b",
    r"\bunique(?:ly)?\b",
    r"\bunlike\s+(?:any|other)\b",
    r"\bone[\s-]+of[\s-]+a[\s-]+kind\b",
    r"\bunmatched\b",
    r"\bnothing\s+else\s+(?:like|works\s+like)\b",
]

ABSOLUTE_SAFETY = [
    r"\bsafe\b",
    r"\bsafely\b",
    r"\b(?:proven|demonstrated|established|favorable|excellent|reassuring|well[\s-]+established|consistent)\s+safety\b",
    r"\bno\s+(?:serious\s+)?(?:side\s+effects?|risks?|adverse\s+(?:events?|reactions?)|safety\s+(?:issues|concerns))\b",
    r"\bwithout\s+(?:side\s+effects?|risks?)\b",
    r"\b(?:side[\s-]+effect|risk)[\s-]+free\b",
    r"\bwell[\s-]+tolerated\b",
    r"\bgentle\b",
    r"\bharmless\b",
    r"\bnon[\s-]?toxic\b",
    r"\bnon[\s-]?(?:habit[\s-]?forming|addictive)\b",
    r"\bminimal\s+(?:side\s+effects?|risks?)\b",
]

SUPERLATIVES = [
    r"\bbest\b",
    r"\b(?:fastest|strongest|safest|greatest|most\s+(?:effective|powerful|potent|advanced|prescribed|trusted|recommended|complete|comprehensive))\b",
    r"\b(?:powerful|unparalleled|unprecedented|breakthrough|revolutionary|miracle|remarkable|exceptional|dramatic(?:ally)?|transformative|game[\s-]+chang\w+)\b",
    r"\bproven\b",
    r"\bguarantee[sd]?\b",
    r"\bcur(?:e|es|ed|ing)\b",
    r"\bheal(?:s|ed|ing)?\b",
    r"\beliminat(?:e|es|ed|ing)\b",
]

ONSET = [
    r"\b(?:fast|faster|rapid(?:ly)?|quick(?:ly)?|immediate(?:ly)?|instant(?:ly)?|right\s+away|speedy)\b",
    r"\bstarts?\s+(?:to\s+)?work(?:ing)?\b",
    r"\bworks?\s+(?:fast|quickly)\b",
    r"\bas\s+early\s+as\b",
    r"\b(?:in|within)\s+(?:as\s+(?:little|few)\s+as\s+)?\d+(?:\.\d+)?\s*(?:hours?|days?|weeks?)\b",
    r"\b\d+(?:\.\d+)?\s*(?:hours?|days?|weeks?|months?)\s+or\s+less\b",
]
DURABILITY = [
    r"\b(?:lasting|long[\s-]+lasting|long[\s-]+term|durable|durability|sustained|enduring)\b",
    r"\bcontinued\s+to\s+(?:respond|work|improve)\b",
    r"\b(?:for|through|over|up\s+to)\s+(?:at\s+least\s+)?\d+(?:\.\d+)?\s*(?:months?|years?)\b",
    r"\b(?:at|after)\s+\d+\s*(?:and\s+(?:even\s+)?\d+\s*)?years?\b",
]

COMPARATIVE = [
    r"(?<!-)\bvs\.?(?=\s)",
    r"(?<!-)\bversus\b(?!-)",  # not the "versus" inside "graft-versus-host"
    r"\bcompared\s+(?:with|to)\b",
    r"\bin\s+comparison\s+(?:with|to)\b",
    r"\bbetter\s+than\b",
    r"\bsuperior(?:ity)?\b",
    r"\boutperform\w*\b",
    r"\bhead[\s-]+to[\s-]+head\b",
    r"\b\d+(?:\.\d+)?\s*[x\u00d7]\s*(?:more|greater|better|higher|faster|the)\b",
    r"\b(?:more|greater|larger|higher|lower|fewer|less|faster)\b[^.;]{0,40}?\bthan\b(?!\s+(?:\d|half|one|two|three|a\s+(?:third|quarter)))",
]
COMPARATOR_AFTER = re.compile(
    r"\b(?:vs\.?|versus|compared\s+(?:with|to)|in\s+comparison\s+(?:with|to)|than|over)\s+((?:[A-Za-z][\w-]*\s*){1,3})",
    re.IGNORECASE)
NOT_COMPARATORS = frozenset({"the", "a", "an", "those", "people", "patients", "who", "with", "other", "at", "in",
                             "on", "of", "for", "week", "weeks", "month", "months", "year", "years", "time"})

RESPONDER_SUBSET = [
    r"\b(?:of|among|in)\s+(?:the\s+)?(?:people|patients|those|participants|adults|children)\s+(?:who|that)\s+"
    r"(?:responded|showed\s+a\s+response|achieved\s+(?:a\s+)?(?:response|remission|cr|pr)|had\s+a\s+response|were\s+responders)",
    r"\b(?:of|among)\s+(?:the\s+)?responders\b",
    r"\bwho\s+(?:responded|showed\s+a\s+response|achieved\s+(?:a\s+)?response)\b",
    r"\bresponders?\b",
    r"\bwho\s+completed\b",
    r"\bwho\s+(?:stayed|remained)\s+on\b",
]

PRO_LANGUAGE = [
    r"\bquality\s+of\s+life\b",
    r"\bqol\b",
    r"\bfeel(?:s|ing)?\s+(?:better|like|good|great|normal|yourself)\b",
    r"\b(?:live|living)\s+(?:your|a|more|life|fuller|well)\b",
    r"\b(?:everyday|daily)\s+(?:life|activities|living)\b",
    r"\bfreedom\b",
    r"\bfree\s+(?:from|of)\b",
    r"\bnormal(?:cy)?\b",
    r"\bremission\b",
    r"\bsymptom\s+(?:improvement|relief)\b",
    r"\bsymptom[\s-]+free\b",
    r"\b(?:reported|reporting)\s+(?:improvement|less|fewer|better)\b",
    r"\bpatient[\s-]+reported\b",
    r"\bget\s+back\s+to\b",
    r"\bdo\s+more\b",
    r"\benjoy\b",
    r"\bholding\s+you\s+back\b",
    r"\bgood\s+days\b",
    r"\bstay\s+(?:one\s+step\s+)?ahead\b",
    r"\b\w+[\s-]+free\s+(?:days?|months?)\b",
]

WEAK_EVIDENCE_CLAIM = [
    r"\bpost[\s-]?hoc\b",
    r"\bexploratory\b",
    r"\bsub[\s-]?group\b",
    r"\bopen[\s-]+label\b",
    r"\bsingle[\s-]+arm\b",
    r"\breal[\s-]+world\b",
    r"\bcase\s+(?:study|studies|report)\b",
    r"\bdata\s+on\s+file\b",
    r"\bobservational\b",
    r"\bretrospective\b",
    r"\binterim\b",
    r"\bpooled\s+analys[ie]s\b",
    r"\b(?:long[\s-]+term|open[\s-]+label)\s+extension\b",
    r"\bnot\s+(?:included\s+)?in\s+the\s+(?:full\s+)?prescribing\s+information\b",
    r"\bsurvey\b",
    r"\banecdotal\b",
]
WEAK_EVIDENCE_LABEL = [
    r"\bexploratory\b",
    r"\bpost[\s-]?hoc\b",
    r"\bnot\s+(?:adjusted|controlled|corrected)\s+for\s+multiplicity\b",
    r"\bdescriptive\b",
    r"\bnot\s+powered\b",
    r"\bnominal\b",
]

NEGATION_BEFORE = re.compile(
    r"(?:not\s+known|not\s+been\s+(?:established|shown|proven)|unknown|not\s+established|is\s+not|are\s+not|"
    r"may\s+not\s+be|whether|has\s+not|have\s+not|no\s+evidence)[^.]{0,40}$", re.IGNORECASE)

AGE_TERMS = {
    "adults": r"\badults?\b",
    "children": r"\b(?:child(?:ren)?|pediatric|kids?|adolescents?|teens?|teenagers?|infants?)\b",
    "older adults": r"\b(?:elderly|older\s+adults|seniors?)\b",
}
SEVERITY_TERMS = {"mild": r"\bmild(?:ly)?\b", "moderate": r"\bmoderate(?:ly)?\b", "severe": r"\bsever(?:e|ely)\b"}
LINE_TERMS = {
    "first-line": r"\b(?:first|1st)[\s-]+line\b",
    "second-line": r"\b(?:second|2nd)[\s-]+line\b",
    "treatment-naive": r"\btreatment[\s-]+na[i\u00ef]ve\b",
    "newly diagnosed": r"\bnewly\s+diagnosed\b",
    "previously treated": r"\bpreviously\s+treated\b",
    "refractory": r"\brefractory\b",
    "relapsed": r"\brelapsed\b",
}
COMBINATION_TERMS = {
    "monotherapy": r"\b(?:monotherapy|on\s+its\s+own|by\s+itself|alone)\b",
    "add-on": r"\badd[\s-]?on\b",
}
PRIOR_COUNT = re.compile(r"\b(?:at\s+least\s+|after\s+)?(\d+)\s+(?:or\s+more\s+)?(?:prior|previous)\b", re.IGNORECASE)
AGE_NUMBER = re.compile(
    r"\b(?:ages?|aged)\s+(\d+)\b|\b(\d+)\s+(?:years?\s+(?:of\s+age\s+)?)?(?:and|or)\s+(?:older|over|up)\b",
    re.IGNORECASE)

TIMING_SENTENCE = re.compile(
    r"\b(?:time\s+to\s+(?:first\s+)?(?:response|onset|improvement|relief|remission)|onset\s+of\s+(?:action|effect|response)|"
    r"duration\s+of\s+(?:response|remission|effect)|as\s+early\s+as|"
    r"(?:response|remission|improvement)s?\s+(?:was|were)\s+(?:observed|seen|maintained|sustained)|"
    r"(?:no\s+death|without\s+progression)[^.]{0,160}\bfor\s+at\s+least)\b", re.IGNORECASE)


def compile_all(patterns: list[str]) -> list[re.Pattern[str]]:
    return [re.compile(p, re.IGNORECASE) for p in patterns]
