#!/usr/bin/env python3
"""Rule-based coding of WHO brought the challenge (appellant identity) and WHO defended it (respondent identity)
in Dutch Rechtspraak.nl decisions.

Input: the `opening` text kept by utils/nl_text_features.py (caption and procedural history).
Method: find the first party-role word (appellant, eiser, verzoeker, ...) in the caption, take the party description that
precedes it (back to the last 'tussen', 'beroep van' or 'verzoek van' marker), and match entity patterns. Also extracts the
respondent (`verweerder` / administrative authority after `tegen het besluit van`).

Types: MUNICIPALITY, WATER_BOARD, PROVINCE, STATE_BODY, WATER_UTILITY, ENERGY_UTILITY, COMPANY, NGO_ASSOCIATION,
PRIVATE_ANONYMISED, UNKNOWN, MIXED(a+b).
IMPORTANT LIMIT: Rechtspraak.nl anonymises natural persons as "[naam]", and often companies too. PRIVATE_ANONYMISED therefore
means "a party shown only as a placeholder": a natural person, or an entity whose name was removed. It must NOT be read as
"household" or "individual". Only an explicit legal-form word (B.V., V.O.F., Maatschap, Stichting, ...) identifies an entity.
"""
import re

ROLE = re.compile(
    r"\b(appellant(?:e|en|es)?|eiser(?:es|s)?|eisers|verzoek(?:er|ster|ers|sters)|klager(?:s|es)?|reclamant(?:e|en)?|"
    r"belanghebbende(?:n)?|indiener(?:s)?|verweerder(?:s)?)\b",
    re.I,
)
MARK = re.compile(
    r"(?:in\s+de\s+zaken?\s+tussen|in\s+de\s+zaak\s+van|in\s+het\s+geding\s+tussen:?|tussen:?|"
    r"hoger\s+beroep\s+van:?|beroep\s+van:?|verzoek\s+van:?|bezwaar\s+van:?|op\s+het\s+(?:hoger\s+)?beroep\s+van:?|van:)",
    re.I,
)

PRIVATE_CORP_RE = re.compile(r"\bb\.?v\.?\b|\bn\.?v\.?\b|\bv\.?o\.?f\.?\b|\bmaatschap\b|\bc\.?v\.?\b|\bgmbh\b|\bltd\b", re.I)

PATTERNS = [
    ("WATER_BOARD", re.compile(r"waterschap|hoogheemraadschap|dijkgraaf|water\s*board", re.I)),
    ("MUNICIPALITY", re.compile(r"college\s+van\s+burgemeester|burgemeester\s+en\s+wethouders|\bburgemeester\b|\bgemeenteraad\b|\braad\s+van\s+de\s+gemeente|^\s*(?:\d\.\s*)?(?:de\s+)?gemeente\b|\bheffingsambtenaar\s+van\s+de\s+gemeente\b", re.I)),
    ("PROVINCE", re.compile(r"gedeputeerde\s+staten|\bprovincie\b|provinciale\s+staten", re.I)),
    ("STATE_BODY", re.compile(r"\bminister\b|\brijksdienst\b|\bdienst\s+(?:voor|wegverkeer|uitvoering|landelijk|terugkeer)\b|\bagentschap\s+(?:nl|telecom)\b|\bcbr\b|\bnvwa\b|staatssecretaris|\bstaat\s+der\s+nederlanden\b|\bde\s+staat\b|belastingdienst|rijkswaterstaat|\bctgb\b|nederlandse\s+voedsel|\bautoriteit\b|inspectie|\bcollege\s+van\s+beroep|\bUWV\b|\bRVO\b|raad\s+voor|\bind\b|immigratie-\s*en\s+naturalisatiedienst|centraal\s+orgaan\s+opvang", re.I)),
    ("WATER_UTILITY", re.compile(r"\bvitens\b|\bdunea\b|\bevides\b|\bpwn\b|\bwaternet\b|brabant\s*water|\boasen\b|waterleiding\w*|waterbedrijf|drinkwaterbedrijf|\bwml\b|\bwbl\b|\bwmd\b", re.I)),
    ("ENERGY_UTILITY", re.compile(r"\bliander\b|\bstedin\b|\benexis\b|\bnetbeheerder\b|\balliander\b|\btennet\b|\bcoteq\b|\brendo\b|\bwestland\s+infra\b", re.I)),
    ("NGO_ASSOCIATION", re.compile(r"stichting|vereniging|\bfederatie\b|\bbond\b|\bcomit[eé]\b|\bbelangen\w*\b|\bvve\b|\bmilieu\w*\s+(?:defensie|federatie)|\bgreenpeace\b|\bnatuur\w*\b(?=.*\bvereniging)", re.I)),
    ("COMPANY", re.compile(r"\bb\.?v\.?\b|\bn\.?v\.?\b|\bv\.?o\.?f\.?\b|\bmaatschap\b|\bc\.?v\.?\b|\bholding\b|\bcoöperatie\b|\bcooperatie\b|\bvennootschap\b|\bonderneming\b|\bgroep\b|\bgmbh\b|\bltd\b|\bfirma\b|\bhandelsnaam\b|\bmanagement\b|\bexploitatie\b", re.I)),
]
RESIDENCE = re.compile(r"(?:wonend|woonachtig|gewoond\s+hebbend|gevestigd|uit|te)\s+(?:te|in)?\s*[^,;]{0,60}(?:,\s*gemeente\s+[^,;]{1,40})", re.I)
PLACEHOLDER = re.compile(r"\[[^\]]{1,40}\]")
ORDER = ["WATER_BOARD", "MUNICIPALITY", "PROVINCE", "STATE_BODY", "WATER_UTILITY", "ENERGY_UTILITY", "NGO_ASSOCIATION", "COMPANY"]


def party_segment(opening):
    """Return the text describing the first appellant/applicant-type party, or ''."""
    head = PLACEHOLDER.sub("[X]", opening[:2200])[:1800]
    m = re.search(r"(?:hoger\s+beroep|beroep|verzoek)\s+van:\s+(.{3,350}?)(?:,\s*(?:tegen|gemachtigde)|\s+tegen\s+de\s+uitspraak|\s+in\s+het\s+geding)", head[:900], re.I)
    if m:
        return m.group(1).strip(" ,;:()")
    for m in ROLE.finditer(head[:900]):
        if m.group(1).lower().startswith("verweerder"):
            continue
        before = head[max(0, m.start() - 450):m.start()]
        marks = list(MARK.finditer(before))
        seg = before[marks[-1].end():] if marks else before[-200:]
        return seg.strip(" ,;:()")
    return ""


def respondent_segment(opening):
    """Return the text describing the respondent (`verweerder` or administrative body whose decision is challenged), or ''."""
    head = PLACEHOLDER.sub("[X]", opening[:2600])[:2200]
    m_verw = re.search(r"\ben\s+(.{3,320}?),\s*verweerder\b", head[:1400], re.I)
    if m_verw:
        return m_verw.group(1).strip(" ,;:()")
    m_besl = re.search(r"\btegen\s+het\s+besluit\s+van\s+(.{3,240}?)(?:\s+van\s+\d|\.|,|;)", head[:1600], re.I)
    if m_besl:
        return m_besl.group(1).strip(" ,;:()")
    return ""


def code_party(seg):
    if not seg:
        return "UNKNOWN", "no party role word in caption"
    seg_clean = RESIDENCE.sub("", seg)
    is_private_corp = bool(PRIVATE_CORP_RE.search(seg_clean))
    found = []
    for label, rx in PATTERNS:
        if label == "STATE_BODY" and is_private_corp and not re.search(r"\bminister\b|staatssecretaris|\bstaat\s+der\s+nederlanden\b", seg_clean, re.I):
            continue
        if rx.search(seg_clean):
            found.append(label)
    if found:
        uniq = []
        for f in found:
            if f not in uniq:
                uniq.append(f)
        # If a known water/energy utility is incorporated as N.V./B.V. (e.g. Vitens N.V., Liander N.V.), report the specific utility class
        if "WATER_UTILITY" in uniq and "COMPANY" in uniq and len(uniq) == 2:
            return "WATER_UTILITY", "pattern: WATER_UTILITY"
        if "ENERGY_UTILITY" in uniq and "COMPANY" in uniq and len(uniq) == 2:
            return "ENERGY_UTILITY", "pattern: ENERGY_UTILITY"
        if len(uniq) == 1:
            return uniq[0], "pattern: " + uniq[0]
        uniq.sort(key=ORDER.index)
        return "MIXED(" + "+".join(uniq) + ")", "several patterns in the party group"
    if PLACEHOLDER.search(seg_clean) or seg_clean.strip() == "[X]":
        return "PRIVATE_ANONYMISED", "placeholder only"
    return "UNKNOWN", "no pattern matched"


def code_respondent(opening):
    rseg = respondent_segment(opening)
    rlabel, rrule = code_party(rseg)
    return {"respondent_type": rlabel, "respondent_rule": rrule, "respondent_segment": rseg[:300]}


def code_opening(opening):
    seg = party_segment(opening)
    label, rule = code_party(seg)
    resp = code_respondent(opening)
    return {
        "appellant_type": label,
        "appellant_rule": rule,
        "appellant_segment": seg[:300],
        **resp,
    }
