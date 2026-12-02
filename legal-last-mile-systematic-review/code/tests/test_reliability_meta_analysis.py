#!/usr/bin/env python3
"""The reliability meta-analysis (Claude vs blind Gemini agreement across seven audit samples) must reproduce from the judged sheets.

Checks: the by-sample counts equal a fresh count of the judged sheets; the pooled estimate re-derived from the by-sample CSV
equals the stored summary; and, where PyMARE is installed, an independent REML fit gives the same tau^2.
Run from legal-last-mile-systematic-review/."""
import csv, json, math, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'code/analysis/meta'))
import reliability_meta_analysis as rma  # noqa: E402

OUT = ROOT / '05_analysis/meta_analysis/reliability'


class TestReliabilityMetaAnalysis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import os
        os.chdir(ROOT)
        cls.rows = list(csv.DictReader(open(OUT / 'RELIABILITY_MA_BY_SAMPLE.csv', encoding='utf-8')))
        cls.summary = json.load(open(OUT / 'RELIABILITY_MA_SUMMARY.json'))

    def test_counts_match_sheets(self):
        for pr, row in zip(rma.ORDER, self.rows):
            e = rma.sample_effect(rma.read(pr))
            self.assertEqual(int(row['fields_scored']), e['fields'])
            self.assertEqual(int(row['fields_agree']), e['agree'])
            self.assertEqual(int(row['studies_scored']), e['studies'])
        self.assertEqual(sum(int(r['fields_scored']) for r in self.rows), 2053)  # all 7 sheets, raw, as in the concordance summary

    def test_pooled_rederives(self):
        r = rma.reml([float(x['logit']) for x in self.rows], [float(x['var_logit_cluster_robust']) for x in self.rows])
        self.assertAlmostEqual(r['est'], self.summary['main']['est'], places=3)
        self.assertAlmostEqual(r['tau2'], self.summary['main']['tau2'], places=3)

    def test_pymare_agrees(self):
        chk = self.summary.get('pymare_check') or {}
        if 'tau2' not in chk:
            self.skipTest('PyMARE not installed when the analysis ran')
        self.assertAlmostEqual(chk['tau2'], self.summary['main']['tau2'], places=4)
        self.assertAlmostEqual(1 / (1 + math.exp(-chk['mu'])), self.summary['main']['est'], places=4)


if __name__ == '__main__':
    unittest.main()
