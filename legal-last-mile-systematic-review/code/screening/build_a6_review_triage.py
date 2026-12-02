#!/usr/bin/env python3
"""Triage list for the human A6 review (tiers 2 and 3): which of the 152 records to read first.

Reads the reviewer-2 priority queue and the committed second-AI (Gemini) screening CSVs. It orders records by how much the second AI's blind reading
differs from the original AI decision. THIS FILE SHOWS THE SECOND AI'S VERDICTS: open it only after you have recorded your own verdict on a record,
or if you deliberately want a reading order and accept the anchoring risk. It records no human decision and no ruling.
Run from legal-last-mile-systematic-review/."""
import argparse, csv

Q = '02_screening/full_text/full_text_reviewer_2_priority_queue_2026-09-28.csv'
T3 = 'gemini_review/screening/GEMINI_SCREENING_tier3-blind-screen_2026-11-18.csv'
T2 = 'gemini_review/tier2_mixed_blind/GEMINI_SCREENING_tier2-blind_2026-11-20.csv'
CODE_ORDER = {'E05': 1, 'E04': 2, 'E03': 3, 'E01': 4, 'E07': 5}


def rd(p):
    with open(p, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def build():
    q = {r['record_id']: r for r in rd(Q) if r['priority_tier'] in ('2', '3')}
    rows = []
    for g in rd(T3):
        qq = q[g['record_id']]
        d = g['decision']
        grp = ('P3 second AI excludes an AI include', 'P4 second AI could not read the paper', 'P6 second AI agrees (include)')[('exclude', 'cannot_tell', 'include').index(d)]
        rows.append(dict(group=grp, tier='3', record_id=g['record_id'], study_id=qq['study_id'], year=qq['year'], title=qq['title'], doi=qq['doi'],
                         original_AI=qq['ai_decision'] + ' ' + qq['ai_exclusion_code'], second_AI_narrow=d + ' ' + g['exclusion_code'], second_AI_plain='',
                         confidence=g['confidence'], paper_read=g['paper_read'], sort=(CODE_ORDER.get(g['exclusion_code'], 9),)))
    for g in rd(T2):
        qq = q[g['record_id']]
        d, plain = g['decision'], g['plain_criterion2_decision']
        if d == 'include':
            grp = 'P1 second AI includes an AI exclude (narrow reading)'
        elif plain == 'include':
            grp = 'P2 includes only under the plain wording of criterion 2 (needs your scope ruling)'
        elif d == 'cannot_tell':
            grp = 'P4 second AI could not read the paper'
        else:
            grp = 'P5 second AI agrees (exclude)'
        rows.append(dict(group=grp, tier='2', record_id=g['record_id'], study_id=qq['study_id'], year=qq['year'], title=qq['title'], doi=qq['doi'],
                         original_AI=qq['ai_decision'] + ' ' + qq['ai_exclusion_code'], second_AI_narrow=d + ' ' + g['exclusion_code'], second_AI_plain=plain,
                         confidence=g['confidence'], paper_read=g['paper_read'], sort=(0,)))
    rows.sort(key=lambda r: (r['group'], r['sort'], r['record_id']))
    return rows


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); a = ap.parse_args()
    rows = build()
    fields = ['group', 'tier', 'record_id', 'study_id', 'year', 'title', 'doi', 'original_AI', 'second_AI_narrow', 'second_AI_plain', 'confidence', 'paper_read']
    with open(a.out, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore', lineterminator='\n'); w.writeheader(); w.writerows(rows)
    from collections import Counter
    for k, v in sorted(Counter(r['group'] for r in rows).items()): print(v, k)


if __name__ == '__main__':
    main()
