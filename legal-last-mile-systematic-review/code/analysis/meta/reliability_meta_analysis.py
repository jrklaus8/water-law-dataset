"""Random-effects meta-analysis of Claude-Gemini extraction agreement across the seven blind audit samples.

What it estimates: the proportion of scored fields on which a blind second model (Gemini) agreed with the
first extractor (Claude). It is an AI-versus-AI reliability measure, not accuracy, and it says nothing about
the substantive water and sanitation question.

Model (fixed in META_ANALYSIS_PROTOCOL_AMENDMENT_2026-12-01.md, addendum A, written after a pilot run; see D24):
- one effect per audit sample: logit of the share of scored fields that agree ("cannot_tell" unscored);
- within-sample variance: cluster-robust (ratio estimator, studies as clusters, small-sample factor k/(k-1)),
  because the nine fields of one study are not independent; delta method to the logit scale;
- random effects, REML estimate of tau^2, Hartung-Knapp-Sidik-Jonkman CI with t(k-1), prediction interval with
  t(k-1) on sqrt(tau^2 + SE^2) (the metafor convention for test = "knha");
- I^2 from the REML tau^2 and the typical within-sample variance (Higgins & Thompson 2002), plus Cochran's Q.
Sensitivity: leave-one-out; studies scored in two samples kept only in the first; naive binomial variances;
common-effect model. By field: each of the nine fields pooled across samples with the same model
(one row per study per field, binomial variance, 0.5 continuity correction when a sample is all-agree).

Run from legal-last-mile-systematic-review/:  python3 code/analysis/meta/reliability_meta_analysis.py
"""
import csv, glob, math, os, collections, json
import numpy as np
from scipy import stats

SRC = 'gemini_review/dual_ai_concordance_2026-12-01'
OUT = '05_analysis/meta_analysis/reliability'
FIG = '06_outputs/figures'
ORDER = ['14', '20', '23', '26', '31', '38', '40']
LABEL = {'14': 'Random draw, S001-S200', '20': 'Stratified draw, S201 onwards', '23': 'Sparse extractions',
         '26': 'Causal designs', '31': 'SWiM core (remaining)', '38': 'Non-English studies',
         '40': 'Recovered open-access texts'}
COL = 'agrees (Y/N/cannot_tell)'
FIELDS = ['country', 'publication_year', 'mechanism_flags', 'outcome_flags', 'study_design', 'effect_estimate',
          'sample_size', 'risk_of_bias_tool', 'mechanism_certainty']
logit = lambda p: math.log(p / (1 - p))
inv = lambda x: 1 / (1 + math.exp(-x))


def read(pr):
    fn = glob.glob(f'{SRC}/prpr{pr}_second_extractor_JUDGED_*.csv')[0]
    rows = []
    for r in csv.DictReader(open(fn, encoding='utf-8')):
        a = r[COL].strip().upper()
        if a in ('Y', 'N'):
            rows.append((r['study_id'], r['field'], a == 'Y'))
    return rows


def sample_effect(rows, cluster=True):
    by = collections.defaultdict(lambda: [0, 0])
    for s, _, ok in rows:
        by[s][0] += ok; by[s][1] += 1
    y = np.array([v[0] for v in by.values()], float); n = np.array([v[1] for v in by.values()], float)
    k = len(n); p = y.sum() / n.sum()
    if cluster:
        var_p = (k / (k - 1)) * np.sum((y - p * n) ** 2) / n.sum() ** 2
    else:
        var_p = p * (1 - p) / n.sum()
    return dict(p=p, yi=logit(p), vi=var_p / (p * (1 - p)) ** 2, studies=k, fields=int(n.sum()),
                agree=int(y.sum()), deff=var_p / (p * (1 - p) / n.sum()))


def reml(yi, vi):
    yi, vi = np.asarray(yi, float), np.asarray(vi, float); k = len(yi)
    tau2 = max(0.0, np.var(yi, ddof=1) - vi.mean())
    for _ in range(500):
        w = 1 / (vi + tau2); mu = (w * yi).sum() / w.sum()
        new = max(0.0, (w ** 2 * ((yi - mu) ** 2 - vi)).sum() / (w ** 2).sum() + 1 / w.sum())
        if abs(new - tau2) < 1e-12: tau2 = new; break
        tau2 = new
    w = 1 / (vi + tau2); mu = (w * yi).sum() / w.sum()
    q_hk = (w * (yi - mu) ** 2).sum() / (k - 1)
    se = math.sqrt(q_hk / w.sum())
    t = stats.t.ppf(0.975, k - 1)
    wf = 1 / vi; mu_f = (wf * yi).sum() / wf.sum(); Q = (wf * (yi - mu_f) ** 2).sum()
    s2 = (k - 1) * wf.sum() / (wf.sum() ** 2 - (wf ** 2).sum())
    I2 = tau2 / (tau2 + s2)
    pi_half = t * math.sqrt(tau2 + se ** 2)
    return dict(k=k, mu=mu, est=inv(mu), lo=inv(mu - t * se), hi=inv(mu + t * se), pi_lo=inv(mu - pi_half),
                pi_hi=inv(mu + pi_half), tau2=tau2, I2=I2, Q=Q, Q_df=k - 1, Q_p=1 - stats.chi2.cdf(Q, k - 1),
                fe_est=inv(mu_f), fe_lo=inv(mu_f - 1.96 / math.sqrt(wf.sum())), fe_hi=inv(mu_f + 1.96 / math.sqrt(wf.sum())),
                weights=list(w / w.sum()))


def main():
    os.makedirs(OUT, exist_ok=True); os.makedirs(FIG, exist_ok=True)
    data = {pr: read(pr) for pr in ORDER}
    eff = {pr: sample_effect(data[pr]) for pr in ORDER}
    res = reml([eff[p]['yi'] for p in ORDER], [eff[p]['vi'] for p in ORDER])

    # sensitivity 1: naive binomial variances
    naive = reml([eff[p]['yi'] for p in ORDER], [sample_effect(data[p], cluster=False)['vi'] for p in ORDER])
    # sensitivity 2: studies scored in more than one sample kept only in the first sample (ORDER)
    seen, dedup = set(), {}
    for pr in ORDER:
        ids = {s for s, _, _ in data[pr]}
        dedup[pr] = [r for r in data[pr] if r[0] not in seen]; seen |= ids
    repeated = sum(len(data[p]) - len(dedup[p]) for p in ORDER)
    rep_studies = len({s for p in ORDER for s, _, _ in data[p]} )
    de = {p: sample_effect(dedup[p]) for p in ORDER}
    dedup_res = reml([de[p]['yi'] for p in ORDER], [de[p]['vi'] for p in ORDER])
    n_repeat = sum(1 for v in collections.Counter(s for p in ORDER for s in {r[0] for r in data[p]}).values() if v > 1)
    # sensitivity 3: leave-one-out
    loo = []
    for drop in ORDER:
        keep = [p for p in ORDER if p != drop]
        r = reml([eff[p]['yi'] for p in keep], [eff[p]['vi'] for p in keep])
        loo.append(dict(dropped=LABEL[drop], est=r['est'], lo=r['lo'], hi=r['hi'], I2=r['I2'], tau2=r['tau2']))

    # by field
    by_field = []
    for f in FIELDS:
        ys, vs, used = [], [], 0
        for pr in ORDER:
            rr = [ok for _, fld, ok in data[pr] if fld == f]
            n = len(rr)
            if n < 5: continue
            a = sum(rr); used += 1
            if a in (0, n): a, n = a + 0.5, n + 1
            p = a / n; ys.append(logit(p)); vs.append(1 / (n * p * (1 - p)))
        r = reml(ys, vs)
        by_field.append(dict(field=f, samples=used, est=r['est'], lo=r['lo'], hi=r['hi'], pi_lo=r['pi_lo'], pi_hi=r['pi_hi'], I2=r['I2'], tau2=r['tau2']))

    # cross-check against PyMARE when installed
    check = None
    try:
        from pymare import Dataset
        from pymare.estimators import VarianceBasedLikelihoodEstimator
        ds = Dataset(y=np.array([eff[p]['yi'] for p in ORDER]), v=np.array([eff[p]['vi'] for p in ORDER]))
        est = VarianceBasedLikelihoodEstimator(method='REML').fit_dataset(ds)
        s = est.summary(); check = dict(tau2=float(np.ravel(s.tau2)[0]), mu=float(np.ravel(s.fe_params)[0]))
    except Exception as e:
        check = dict(error=str(e)[:120])

    # write tables
    with open(f'{OUT}/RELIABILITY_MA_BY_SAMPLE.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh); w.writerow(['sample', 'source_pr', 'studies_scored', 'fields_scored', 'fields_agree', 'agreement', 'logit', 'var_logit_cluster_robust', 'design_effect', 'weight_random_effects'])
        for i, p in enumerate(ORDER):
            e = eff[p]; w.writerow([LABEL[p], f'#{p}', e['studies'], e['fields'], e['agree'], f"{e['p']:.4f}", f"{e['yi']:.4f}", f"{e['vi']:.5f}", f"{e['deff']:.2f}", f"{res['weights'][i]:.4f}"])
    with open(f'{OUT}/RELIABILITY_MA_BY_FIELD.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh); w.writerow(['field', 'samples', 'pooled_agreement', 'ci_low', 'ci_high', 'pi_low', 'pi_high', 'I2', 'tau2'])
        for r in by_field: w.writerow([r['field'], r['samples']] + [f"{r[k]:.4f}" for k in ('est', 'lo', 'hi', 'pi_lo', 'pi_hi', 'I2', 'tau2')])
    with open(f'{OUT}/RELIABILITY_MA_LEAVE_ONE_OUT.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh); w.writerow(['dropped_sample', 'pooled_agreement', 'ci_low', 'ci_high', 'I2', 'tau2'])
        for r in loo: w.writerow([r['dropped']] + [f"{r[k]:.4f}" for k in ('est', 'lo', 'hi', 'I2', 'tau2')])
    summary = dict(main=res, naive_binomial=naive, dedup=dedup_res, studies_in_two_samples=n_repeat, pymare_check=check)
    json.dump(summary, open(f'{OUT}/RELIABILITY_MA_SUMMARY.json', 'w'), indent=2, default=float)

    pct = lambda x: f'{100 * x:.1f}%'
    lines = ['# Reliability meta-analysis: results (generated, do not edit)', '',
             '*AI-versus-AI agreement (Claude vs blind Gemini re-extraction). Not accuracy; not the water-access question. Generated by `code/analysis/meta/reliability_meta_analysis.py`.*', '',
             f"**Main model (k = {res['k']} samples, REML, Hartung-Knapp):** pooled agreement {pct(res['est'])} (95% CI {pct(res['lo'])} to {pct(res['hi'])}); 95% prediction interval {pct(res['pi_lo'])} to {pct(res['pi_hi'])}; tau^2 = {res['tau2']:.3f}; I^2 = {100*res['I2']:.0f}%; Q = {res['Q']:.1f} on {res['Q_df']} df (p = {res['Q_p']:.4f}).", '',
             f"**Common-effect model:** {pct(res['fe_est'])} ({pct(res['fe_lo'])} to {pct(res['fe_hi'])}).",
             f"**Naive binomial variances (ignoring clustering):** {pct(naive['est'])} ({pct(naive['lo'])} to {pct(naive['hi'])}); I^2 = {100*naive['I2']:.0f}%.",
             f"**{n_repeat} studies scored in two samples kept only in the first:** {pct(dedup_res['est'])} ({pct(dedup_res['lo'])} to {pct(dedup_res['hi'])}); prediction interval {pct(dedup_res['pi_lo'])} to {pct(dedup_res['pi_hi'])}; I^2 = {100*dedup_res['I2']:.0f}%.",
             f"**Leave-one-out range:** {pct(min(r['est'] for r in loo))} to {pct(max(r['est'] for r in loo))}.",
             f"**PyMARE cross-check (REML):** {check}.", '', '## By sample', '', '| Sample | Studies | Fields | Agreement | Design effect | Weight |', '| --- | --- | --- | --- | --- | --- |']
    for i, p in enumerate(ORDER):
        e = eff[p]; lines.append(f"| {LABEL[p]} | {e['studies']} | {e['fields']} | {pct(e['p'])} | {e['deff']:.2f} | {100*res['weights'][i]:.1f}% |")
    lines += ['', '## By field (pooled across samples)', '', '| Field | Samples | Agreement | 95% CI | Prediction interval | I^2 |', '| --- | --- | --- | --- | --- | --- |']
    for r in by_field:
        lines.append(f"| {r['field']} | {r['samples']} | {pct(r['est'])} | {pct(r['lo'])} to {pct(r['hi'])} | {pct(r['pi_lo'])} to {pct(r['pi_hi'])} | {100*r['I2']:.0f}% |")
    lines += ['', '## Leave-one-out', '', '| Sample dropped | Agreement | 95% CI | I^2 |', '| --- | --- | --- | --- |']
    for r in loo: lines.append(f"| {r['dropped']} | {pct(r['est'])} | {pct(r['lo'])} to {pct(r['hi'])} | {100*r['I2']:.0f}% |")
    open(f'{OUT}/RELIABILITY_MA_RESULTS.md', 'w', encoding='utf-8').write('\n'.join(lines) + '\n')

    forest(eff, res)
    print('\n'.join(lines[4:10]))


def forest(eff, res):
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.family': 'DejaVu Serif', 'font.size': 9, 'svg.hashsalt': 'legal-last-mile'})
    k = len(ORDER); fig, ax = plt.subplots(figsize=(7.8, 3.9), dpi=300)
    order = sorted(ORDER, key=lambda p: -eff[p]['p'])
    t = stats.t.ppf(0.975, eff[order[0]]['studies'] - 1)
    for i, p in enumerate(order):
        e = eff[p]; se = math.sqrt(e['vi']); tt = stats.t.ppf(0.975, e['studies'] - 1)
        lo, hi = inv(e['yi'] - tt * se), inv(e['yi'] + tt * se); y = k - i
        wgt = res['weights'][ORDER.index(p)]
        ax.plot([lo, hi], [y, y], color='0.35', lw=1)
        ax.plot(e['p'], y, 's', color='0.25', ms=3 + 14 * wgt)
        ax.text(-0.02, y, f"{LABEL[p]} (n = {e['studies']})", ha='right', va='center', transform=ax.get_yaxis_transform())
        ax.text(1.01, y, f"{100*e['p']:.1f} [{100*lo:.1f}, {100*hi:.1f}]", ha='left', va='center', transform=ax.get_yaxis_transform())
    yd = 0
    ax.fill([res['lo'], res['est'], res['hi'], res['est']], [yd, yd + 0.3, yd, yd - 0.3], color='#1f5fbf')
    ax.plot([res['pi_lo'], res['pi_hi']], [yd - 0.55, yd - 0.55], color='#1f5fbf', lw=1.2)
    ax.text(-0.02, yd - 0.1, 'Random-effects pooled', ha='right', va='center', fontweight='bold', transform=ax.get_yaxis_transform())
    ax.text(-0.02, yd - 0.6, 'Prediction interval', ha='right', va='center', color='0.3', transform=ax.get_yaxis_transform())
    ax.text(1.01, yd - 0.1, f"{100*res['est']:.1f} [{100*res['lo']:.1f}, {100*res['hi']:.1f}]", ha='left', va='center', fontweight='bold', transform=ax.get_yaxis_transform())
    ax.text(1.01, yd - 0.6, f"[{100*res['pi_lo']:.1f}, {100*res['pi_hi']:.1f}]", ha='left', va='center', color='0.3', transform=ax.get_yaxis_transform())
    ax.axvline(res['est'], color='#1f5fbf', lw=0.6, ls=':')
    ax.set_xlim(0.55, 1.0); ax.set_ylim(-1.1, k + 0.7); ax.set_yticks([])
    ax.set_xticks([0.6, 0.7, 0.8, 0.9, 1.0]); ax.set_xticklabels(['60%', '70%', '80%', '90%', '100%'])
    ax.set_xlabel('Share of scored fields on which the two models agreed')
    for s in ('top', 'right', 'left'): ax.spines[s].set_visible(False)
    ax.text(1.01, k + 0.55, 'Agreement % [95% CI]', ha='left', va='center', fontsize=8, color='0.3', transform=ax.get_yaxis_transform())
    ax.set_title(f"I² = {100*res['I2']:.0f}%, τ² = {res['tau2']:.3f}, Q = {res['Q']:.1f} (df = {res['Q_df']}, p {'< 0.001' if res['Q_p'] < 0.001 else '= ' + format(res['Q_p'], '.3f')})", fontsize=8, color='0.3', loc='left')
    fig.subplots_adjust(left=0.37, right=0.79, top=0.9, bottom=0.14)
    for ext in ('png', 'svg'):
        fig.savefig(f'{FIG}/fig6_reliability_forest.{ext}', metadata={'Date': None} if ext == 'svg' else {'Software': None})


if __name__ == '__main__':
    main()
