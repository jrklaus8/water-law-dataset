import contextlib
import io
import json
import tempfile
import unittest
import unittest.mock
import urllib.parse
from pathlib import Path

from scrapers.base import FetchError, LayoutChangeError
from scrapers.brazil import tjsc_scraper
from scrapers.brazil.tjsc_scraper import AJAX, BASE, TJSCScraper, extract_cases, parse_blocks, parse_totals

FIXTURES = Path(__file__).parent / 'fixtures'


def fixture(name):
    return (FIXTURES / name).read_text(encoding='utf-8')


def make_scraper(**kwargs):
    kwargs.setdefault('sleep', lambda s: None)
    return TJSCScraper(**kwargs)


class Stub:
    def __init__(self, scraper, pages):
        self.pages = pages
        self.requested = []
        scraper.fetch = self

    def __call__(self, url, data=None, headers=None):
        self.requested.append((url, data))
        for key, html in self.pages.items():
            if key == 'POST' and data is not None:
                return html
            if key != 'POST' and key in url:
                return html
        raise AssertionError('unexpected request: %s' % url)


def run_scraper(tmp_path, dry_run, pages=None):
    out = tmp_path / 'out' / 'tjsc.json'
    scraper = make_scraper(output_path=str(out), dry_run=dry_run)
    Stub(scraper, pages or {'POST': fixture('tjsc_page_good.html'), BASE: '<html></html>'})
    return scraper, out, scraper.run([2024], 'CASAN')


class TestTJSCScraper(unittest.TestCase):
    def test_parse_good_page_extracts_all_fields(self):
        scraper = make_scraper()
        cases = extract_cases(fixture('tjsc_page_good.html'), '2024-sc', scraper)
        self.assertEqual([c['num'] for c in cases], ['2016.012345-6', '2017.000777-1'])
        first = cases[0]
        self.assertEqual(first['processDate'], '01/02/2024')
        self.assertEqual(first['relator'], 'João Silva')
        self.assertEqual(first['camara'], '1ª Câmara de Direito Público')
        self.assertEqual(first['classe'], 'Apelação Civel')
        self.assertTrue(first['ementa'].startswith('APELACAO CIVEL. CASAN'))
        self.assertEqual((first['court'], first['state'], first['tag']), ('TJSC', 'SC', '2024-sc'))
        self.assertEqual(scraper.report.duplicates, 1)

    def test_parse_totals(self):
        self.assertEqual(parse_totals(fixture('tjsc_page_good.html')), (3, 1))
        self.assertEqual(parse_totals(fixture('tjsc_page_changed_layout.html')), (41, 3))
        self.assertEqual(parse_totals('<b>2.251</b> resultados Página 1 de 113'), (2251, 113))
        self.assertEqual(parse_totals('nothing here'), (0, 1))

    def test_partial_page_keeps_cases_with_empty_optional_fields_and_counts_warnings(self):
        scraper = make_scraper()
        cases = extract_cases(fixture('tjsc_page_partial.html'), '2020-sc', scraper)
        nums = [c['num'] for c in cases]
        self.assertIn('2020.000001-1', nums)
        self.assertGreaterEqual(scraper.report.warnings['empty field: relator'], 1)
        self.assertGreaterEqual(scraper.report.warnings['empty field: camara'], 1)

    def test_block_without_process_number_is_ignored(self):
        records = parse_blocks(fixture('tjsc_page_partial.html'), '2020-sc')
        self.assertTrue(all(r['num'] for r in records))
        self.assertEqual(len(records), 2)

    def test_record_with_bad_date_is_rejected_and_counted(self):
        html = ('<div class="resultados"><a onclick="openLinkAcompanhamento(\'SC\',\'1.2\')"></a>'
                '<textarea>Ementa long enough</textarea></div>')
        scraper = make_scraper()
        monkey = parse_blocks(html, 't')
        monkey[0]['processDate'] = '2024-01-01'
        self.assertFalse(scraper.accept(monkey[0]))
        self.assertEqual(scraper.report.rejected['bad date in processDate'], 1)

    def test_search_year_posts_query_and_returns_cases(self):
        scraper = make_scraper()
        stub = Stub(scraper, {'POST': fixture('tjsc_page_good.html')})
        cases = scraper.search_year(2024, 'CASAN')
        self.assertEqual([c['num'] for c in cases], ['2016.012345-6', '2017.000777-1'])
        url, data = stub.requested[0]
        self.assertEqual(url, AJAX)
        sent = urllib.parse.parse_qs(data.decode())
        self.assertEqual(sent['frase'], ['CASAN'])
        self.assertEqual(sent['datainicial'], ['01/01/2024'])

    def test_search_year_raises_when_layout_changed(self):
        scraper = make_scraper()
        Stub(scraper, {'POST': fixture('tjsc_page_changed_layout.html')})
        with self.assertRaises(LayoutChangeError):
            scraper.search_year(2016, 'CASAN')

    def test_search_year_paginates_and_records_failed_page(self):
        page1 = fixture('tjsc_page_good.html').replace('Página 1 de 1', 'Página 1 de 3').replace(
            '<b>3</b>', '<b>40</b>')
        scraper = make_scraper()

        def fetch(url, data=None, headers=None):
            if data is not None:
                return page1
            if 'pg=2' in url:
                raise FetchError('boom')
            return fixture('tjsc_page_partial.html')

        scraper.fetch = fetch
        cases = scraper.search_year(2024, 'CASAN')
        self.assertEqual(len(cases), 4)
        self.assertEqual(len(scraper.report.failed_units), 1)
        self.assertIn('page 2', scraper.report.failed_units[0])
        self.assertFalse(scraper.report.ok)

    def test_run_writes_deduplicated_json(self):
        with tempfile.TemporaryDirectory() as td:
            scraper, out, cases = run_scraper(Path(td), dry_run=False)
            self.assertEqual(len(cases), 2)
            self.assertEqual([c['num'] for c in json.loads(out.read_text(encoding='utf-8'))], ['2016.012345-6', '2017.000777-1'])
            self.assertTrue(scraper.report.ok)

    def test_run_dry_run_writes_nothing(self):
        with tempfile.TemporaryDirectory() as td:
            scraper, out, cases = run_scraper(Path(td), dry_run=True)
            self.assertEqual(len(cases), 2)
            self.assertFalse(out.exists())
            self.assertFalse(out.parent.exists())

    def test_run_reports_failed_year_instead_of_saving_silently(self):
        with tempfile.TemporaryDirectory() as td:
            scraper, out, cases = run_scraper(
                Path(td), dry_run=False,
                pages={'POST': fixture('tjsc_page_changed_layout.html'), BASE: '<html></html>'})
            self.assertEqual(cases, [])
            self.assertFalse(scraper.report.ok)
            self.assertIn('markup changed', scraper.report.failed_units[0])

    def test_main_dry_run_exit_code_and_output(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / 'never.json'

            def fake_fetch(self_scraper, url, data=None, headers=None):
                return fixture('tjsc_page_good.html') if data is not None else '<html></html>'

            buf = io.StringIO()
            with unittest.mock.patch.object(TJSCScraper, 'fetch', fake_fetch), \
                    unittest.mock.patch.object(TJSCScraper, '_sleep', lambda self_scraper, s: None, create=True), \
                    contextlib.redirect_stdout(buf):
                code = tjsc_scraper.main(['--start-year', '2024', '--end-year', '2024', '--output', str(out), '--dry-run'])
            printed = buf.getvalue()
            self.assertEqual(code, 0)
            self.assertIn('2 unique cases', printed)
            self.assertIn('[dry-run]', printed)
            self.assertFalse(out.exists())


if __name__ == '__main__':
    unittest.main()
