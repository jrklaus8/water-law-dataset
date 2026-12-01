#!/usr/bin/env python3
"""
post_marco_legal_analysis.py
============================
Pure Python standard-library implementation of the Priority 6 Marco Legal do
Saneamento (Lei 14.026/2020, sanctioned 15 July 2020) pre/post cross-tabulation.

Usage:
  export DATA_DIR=./data
  python utils/post_marco_legal_analysis.py [--input data/water_law_global_coded_v0.3.1.csv] [--out-csv OUT.csv]
"""
import argparse
import csv
import math
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

csv.field_size_limit(min(sys.maxsize, 2**31 - 1))

FOCUS_CATS = [
    'tariff_dispute',
    'connection_refusal',
    'other_water',
    'sanitation_sewage',
    'pipe_leak_damage',
    'water_infrastructure_contract',
    'water_quality',
    'informal_settlement',
]


def wilson_ci(k, n, z=1.959963984540054):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def default_csv_path():
    coded_env = os.getenv('CODED_CSV', '').strip()
    if coded_env:
        return Path(coded_env)
    dl = Path(os.getenv('DATA_DIR', './data'))
    v031 = dl / 'water_law_global_coded_v0.3.1.csv'
    if v031.exists():
        return v031
    return dl / 'water_law_global_coded.csv'


def analyze(csv_path):
    pre_all, post_all = [], []
    pre_water, post_water = [], []
    missing_date = 0
    with Path(csv_path).open('r', encoding='utf-8-sig', errors='replace', newline='') as f:
        for row in csv.DictReader(f):
            country = str(row.get('country') or row.get('pais') or '').strip()
            if country not in ('Brazil', 'BR'):
                continue
            pml = str(row.get('post_marco_legal') or '').strip()
            if pml not in ('0', '1'):
                missing_date += 1
                continue
            is_post = pml == '1'
            (post_all if is_post else pre_all).append(row)
            if row.get('governance_cat') != 'not_water_related':
                (post_water if is_post else pre_water).append(row)
    return {
        'pre_all': pre_all,
        'post_all': post_all,
        'pre_water': pre_water,
        'post_water': post_water,
        'missing_date': missing_date,
    }


def build_summary_rows(res):
    pre_w = res['pre_water']
    post_w = res['post_water']
    n_pre = len(pre_w)
    n_post = len(post_w)
    c_pre = Counter(r['governance_cat'] for r in pre_w)
    c_post = Counter(r['governance_cat'] for r in post_w)

    rows = []
    for cat in FOCUS_CATS:
        k_pre = c_pre[cat]
        k_post = c_post[cat]
        p_pre = (100.0 * k_pre / n_pre) if n_pre else 0.0
        p_post = (100.0 * k_post / n_post) if n_post else 0.0
        shift = p_post - p_pre

        # User win rate among decided rows in this category
        pre_dec = [r for r in pre_w if r['governance_cat'] == cat and r.get('win_loss') in ('user_wins', 'utility_wins', 'mixed')]
        post_dec = [r for r in post_w if r['governance_cat'] == cat and r.get('win_loss') in ('user_wins', 'utility_wins', 'mixed')]
        pre_uw = sum(1 for r in pre_dec if r.get('win_loss') == 'user_wins')
        post_uw = sum(1 for r in post_dec if r.get('win_loss') == 'user_wins')
        uw_pre_pct = (100.0 * pre_uw / len(pre_dec)) if pre_dec else None
        uw_post_pct = (100.0 * post_uw / len(post_dec)) if post_dec else None

        rows.append({
            'governance_cat': cat,
            'pre_n': k_pre,
            'pre_share_water_pct': round(p_pre, 2),
            'post_n': k_post,
            'post_share_water_pct': round(p_post, 2),
            'pp_shift': round(shift, 2),
            'pre_coded_outcomes': len(pre_dec),
            'pre_user_wins': pre_uw,
            'pre_user_win_pct': '' if uw_pre_pct is None else round(uw_pre_pct, 1),
            'post_coded_outcomes': len(post_dec),
            'post_user_wins': post_uw,
            'post_user_win_pct': '' if uw_post_pct is None else round(uw_post_pct, 1),
        })
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description='Pre/post Marco Legal do Saneamento (Lei 14.026/2020) analysis.')
    ap.add_argument('--input', type=Path, default=default_csv_path())
    ap.add_argument('--out-csv', type=Path, default=None)
    args = ap.parse_args(argv)

    if not args.input.exists():
        raise SystemExit(f'Not found: {args.input}\nPass --input PATH or set DATA_DIR / CODED_CSV.')

    res = analyze(args.input)
    n_pre_all, n_post_all = len(res['pre_all']), len(res['post_all'])
    n_pre_w, n_post_w = len(res['pre_water']), len(res['post_water'])

    print(f'Loaded Brazil decisions from {args.input}:')
    print(f'  Dated rows: {n_pre_all + n_post_all:,} (pre-2020-07-15: {n_pre_all:,}; post-2020-07-15: {n_post_all:,}; missing date: {res["missing_date"]:,})')
    print(f'  Water-relevant dated rows: {n_pre_w + n_post_w:,} (pre: {n_pre_w:,}; post: {n_post_w:,})')

    if n_pre_w == 0 or n_post_w == 0:
        print('Only one side of the Marco Legal split is populated; skipping shift table.')
        return 0

    summary_rows = build_summary_rows(res)
    print('\n' + '=' * 86)
    print('Share of Water-Relevant Brazilian Litigation: Pre vs. Post Lei 14.026/2020 (15 Jul 2020)')
    print('=' * 86)
    for r in summary_rows:
        uw_str = ''
        if r['pre_user_win_pct'] != '' and r['post_user_win_pct'] != '':
            uw_str = f" | user_wins: {r['pre_user_win_pct']}% -> {r['post_user_win_pct']}%"
        print(
            f"  {r['governance_cat']:30s} "
            f"{r['pre_n']:4d} ({r['pre_share_water_pct']:5.2f}%) -> "
            f"{r['post_n']:4d} ({r['post_share_water_pct']:5.2f}%)  "
            f"[{r['pp_shift']:+5.2f} pp]{uw_str}"
        )

    if args.out_csv:
        args.out_csv.parent.mkdir(parents=True, exist_ok=True)
        with args.out_csv.open('w', encoding='utf-8', newline='\n') as fout:
            w = csv.DictWriter(fout, fieldnames=list(summary_rows[0].keys()))
            w.writeheader()
            w.writerows(summary_rows)
        print(f'\nWrote summary table: {args.out_csv}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
