"""Classify meta-analysis candidates against the frozen PECO (amendment 2026-12-01).
Uses exposure/outcome definitions, design and metric type only. Database-only: full_text_checked = no."""
import csv, sys
D = {  # (question, study) -> (classification, reason)
 # ---- Q1 recognition -> household water access
 (1,'S765'):('eligible_primary','Legal land title (PETT, Peru); household water access; quasi-experimental; percentage-point metric'),
 (1,'S398'):('eligible_primary','ZEIS zoning designation (Brazil); household water connection; difference-in-differences; percentage-point metric'),
 (1,'S1122'):('not_convertible','Zoning status matches E, but the estimate is a hazard ratio from an event-history model; HRs excluded from Q1 by rule 5'),
 (1,'S142'):('not_convertible','Municipal incorporation matches E, but the estimate is an incidence rate ratio on infrastructure counts; IRRs excluded from Q1'),
 (1,'S084'):('ineligible','Slum notification matches E, but the outcome is water quantity per person; Q1 outcome is access (binary or proportion)'),
 (1,'S104'):('ineligible','Home ownership as tenure, but the outcome is piped-water interruption; reliability outcomes excluded from Q1'),
 (1,'S121'):('pending_full_text','Quasi-experimental study of exclusionary municipal policies toward migrant households (Brazil); need to confirm household-level exposure and a convertible access estimate'),
 (1,'S169'):('pending_full_text','Quasi-experimental study of cadastral updating (property registration) and municipal services (Colombia); need to confirm unit of analysis and outcome'),
 (1,'S908'):('pending_full_text','Quasi-experimental dissertation chapter; exposure definition not recorded in the database'),
 (1,'S129'):('pending_full_text_secondary','Observational study of determinants of access to urban infrastructure in Sao Paulo; may report tenure or favela status with an access estimate'),
 (1,'S037'):('ineligible','Exposure is location inside an irrigation-district boundary, not recognition of tenure or settlement'),
 (1,'S404'):('ineligible','Exposure is membership of a water users association, not recognition of tenure or settlement'),
 (1,'S920'):('ineligible','Exposure is community water-user association management, not recognition of tenure or settlement'),
 (1,'S930'):('ineligible','Exposure is a municipal customary-governance regime; outcome sanitation'),
 (1,'S606'):('ineligible','Exposure is the city-level share of residents without hukou registration; ecological unit, not households'),
 (1,'S1162'):('ineligible','Exposure is the type of local body (municipality vs town panchayat), not incorporation or tenure'),
 (1,'S780'):('ineligible','Exposure is autonomous-county ethnic status, not tenure or settlement recognition; county-level outcome'),
 (1,'S358'):('ineligible','Exposure is tribal regulatory primacy over groundwater, not tenure or settlement recognition'),
 # ---- Q2 ownership -> price
 (2,'S539'):('eligible_secondary','Investor-owned vs public utility (US); annual residential bill; cross-sectional regression (observational only)'),
 (2,'S749'):('eligible_secondary','Private vs public ownership of the utility company (Brazil); tariff per m3; panel regression (observational only)'),
 (2,'S526'):('ineligible','Ownership matches E, but the outcome is tariff progressivity, not price level; probably overlaps the S539 US utility sample'),
 (2,'S353'):('ineligible','Ownership matches E, but the outcome is regulatory violations, not price'),
 (2,'S795'):('ineligible','Privatisation matches E, but the outcome is household water access, not price'),
 (2,'S413'):('pending_full_text','Quasi-experimental study of privatisation of state water companies (Brazil); need to confirm a price or tariff outcome'),
 (2,'S117'):('pending_full_text_secondary','Comparative analysis of public and private water companies (Brazil); need to confirm a tariff outcome and an estimate with uncertainty'),
 # ---- Q3 assistance / subsidy -> connection or sanitation acquisition
 (3,'S085'):('eligible_primary','Randomised bureaucratic assistance with formalisation paperwork (Mumbai); formal connection; percentage-point metric'),
 (3,'S057'):('eligible_primary','Randomised offer of a targeted sanitation subsidy (Cambodia); latrine purchase; percentage-point metric'),
 (3,'S366'):('ineligible','Community-driven development programme building infrastructure; not help with an application, payment or connection procedure'),
 (3,'S879'):('ineligible','Exposure is enforcement of disconnection, the reverse of assistance'),
 (3,'S1102'):('ineligible','Exposure is household participation (cost contribution, meetings), not assistance'),
 (3,'S882'):('ineligible','Exposure is holding a formal connection, which is the Q3 outcome'),
 (3,'S577'):('ineligible','Subsidy matches E, but the outcome is affordability, not connection'),
 (3,'S295'):('ineligible','Social-tariff benefit; outcome is tariff operation, not connection'),
 (3,'S143'):('ineligible','Exposure is a water safety plan, not assistance to households'),
 (3,'S213'):('ineligible','Exposure is social accountability and communication, not assistance with a connection procedure'),
}
q = int(sys.argv[2]); path = f'{sys.argv[1]}/CANDIDATES_Q{q}.csv'
L = list(csv.DictReader(open(path, encoding='utf-8'))); fn = list(L[0].keys())
for r in L:
    k = (q, r['study_id'])
    if k in D: r['classification'], r['reason'] = D[k]
    elif r['design_class'] in ('qualitative', 'doctrinal', 'jurimetric', 'systematic_review_secondary'):
        r['classification'], r['reason'] = 'ineligible', f"Design class {r['design_class']}: no household-level effect estimate of the Q{q} type"
    elif r['metric_type'].startswith(('HR', 'IRR')):
        r['classification'], r['reason'] = 'not_convertible', 'Metric excluded by rule 5'
    elif r['has_effect_row'] == 'yes':
        r['classification'], r['reason'] = 'ineligible', 'Recorded exposure or outcome does not match the PECO (see exposure_definition)'
    else:
        r['classification'], r['reason'] = 'unlikely_pending_full_text', 'Flags match, but no effect row was extracted for a legal mechanism; an eligible estimate is unlikely and unconfirmed'
with open(path, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=fn); w.writeheader(); w.writerows(L)
import collections; print(f'Q{q}', dict(collections.Counter(r['classification'] for r in L)))
