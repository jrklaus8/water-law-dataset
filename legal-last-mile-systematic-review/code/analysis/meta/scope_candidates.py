"""Scoping for meta-analysis Q1-Q3: selects on exposure/outcome flags, design class and metric TYPE only.
Never reads effect_estimate, CIs, SE, p-values, direction or substantive coding."""
import csv, re, sys, collections
root = sys.argv[1]
E = {r['study_id']: r for r in csv.DictReader(open(f'{root}/03_extraction/extracted_data/extraction_database.csv', encoding='utf-8'))}
M = {r['study_id']: r for r in csv.DictReader(open(f'{root}/05_analysis/descriptive/evidence_map.csv', encoding='utf-8'))}
ES = {}
for r in csv.DictReader(open(f'{root}/05_analysis/effect_sizes/effect_sizes.csv', encoding='utf-8')):
    ES[r['study_id']] = {k: r[k] for k in ('exposure_definition', 'comparator_definition', 'outcome_family', 'effect_measure', 'synthesis_family')}
T = lambda r, c: r.get(c, '').strip().upper() == 'TRUE'
def metric_type(text):
    t = text.lower()
    if re.search(r'hazard', t): return 'HR (excluded Q1/Q3)'
    if re.search(r'incidence rate|negative binomial|poisson', t): return 'IRR (excluded Q1/Q3)'
    if re.search(r'odds ratio|\bor\b', t): return 'OR'
    if re.search(r'percentage[- ]point|linear probability|\blpm\b|difference in (the )?(proportion|share|percentage)|risk difference|itt|intention[- ]to[- ]treat|marginal effect|average treatment effect|\batt\b|difference-in-differences|\bdid\b', t): return 'RD-compatible'
    if re.search(r'tobit|ols|linear regression|coefficient|gls|panel', t): return 'coefficient (scale to check)'
    if not t: return 'none recorded'
    return 'other'
qe = [s for s in E if M[s]['quantitative_synthesis_eligible'].upper() == 'TRUE']
rows = {1: [], 2: [], 3: []}
for s in sorted(qe, key=lambda x: int(x[1:])):
    r, m = E[s], M[s]
    design = m['study_design_class']; es = ES.get(s)
    metric = metric_type(es['effect_measure'] if es else r.get('effect_measure', ''))
    wat = T(r, 'water_access') or T(r, 'formal_connection') or T(r, 'service_coverage')
    conn = T(r, 'formal_connection') or T(r, 'sanitation_access') or T(r, 'water_access')
    recog = [c for c in ('tenure', 'legal_status', 'zoning', 'documentation', 'property', 'service_area') if T(r, c)]
    own_txt = ' '.join([r.get('regulatory_model', ''), r.get('service_provider', ''), m.get('mechanism_family', '')]).lower()
    own = bool(re.search(r'privat|investor|ownership|concession|corporati', own_txt))
    price = T(r, 'affordability') or T(r, 'fees')
    assist = [c for c in ('bureaucratic_assistance', 'fees') if T(r, c)]
    base = dict(study_id=s, citation=r['citation'][:140], design_class=design, metric_type=metric,
                has_effect_row='yes' if es else 'no',
                exposure_definition=(es['exposure_definition'] if es else ''),
                outcome_family=(es['outcome_family'] if es else m['outcome_family']))
    if recog and wat: rows[1].append({**base, 'flags': '+'.join(recog)})
    if own and price: rows[2].append({**base, 'flags': 'ownership text + ' + ('affordability' if T(r,'affordability') else 'fees')})
    if assist and conn: rows[3].append({**base, 'flags': '+'.join(assist)})
out = sys.argv[2]
for q, L in rows.items():
    with open(f'{out}/CANDIDATES_Q{q}.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(L[0].keys()) + ['classification', 'reason', 'full_text_checked', 'reviewer'])
        w.writeheader()
        for x in L: w.writerow({**x, 'classification': '', 'reason': '', 'full_text_checked': 'no', 'reviewer': 'Claude-AI-meta-2026-12-01'})
    print(f'Q{q}: {len(L)} candidates;', dict(collections.Counter(x["design_class"] for x in L)), dict(collections.Counter(x["metric_type"] for x in L)), 'with effect row:', sum(x['has_effect_row']=='yes' for x in L))
