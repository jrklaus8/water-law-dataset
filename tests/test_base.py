import io
import json
import tempfile
import unittest
import urllib.error
from pathlib import Path

from scrapers.base import (
    CASE_SCHEMA,
    BaseScraper,
    FetchError,
    ScraperError,
    ValidationError,
    deduplicate,
    preview,
    write_json_atomic,
)


def make_record(**overrides):
    record = {
        'num': '1', 'processDate': '01/02/2024', 'publicDate': '', 'classe': 'A', 'relator': 'R',
        'camara': 'C', 'comarca': '', 'ementa': 'Ementa text', 'tag': '2024-sc', 'court': 'TJSC', 'state': 'SC',
    }
    record.update(overrides)
    return record


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


class FakeOpener:
    """Replays a scripted list of results: bytes -> response, Exception -> raised."""

    def __init__(self, script):
        self.script = list(script)
        self.calls = 0

    def open(self, request, timeout=None):
        self.calls += 1
        item = self.script.pop(0)
        if isinstance(item, Exception):
            raise item
        return FakeResponse(item)


def make_scraper(script, **kwargs):
    sleeps = []
    scraper = BaseScraper('http://example.test/', sleep=sleeps.append, **kwargs)
    scraper._opener = FakeOpener(script)
    return scraper, sleeps


def http_error(code, headers=None):
    return urllib.error.HTTPError('http://example.test/', code, 'err', headers or {}, None)


class TestBaseScraper(unittest.TestCase):
    def test_valid_record_passes(self):
        self.assertEqual(CASE_SCHEMA.check(make_record()), ([], []))

    def test_empty_publicdate_and_comarca_are_allowed(self):
        errors, warnings = CASE_SCHEMA.check(make_record(publicDate='', comarca=''))
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_missing_required_field_is_error(self):
        errors, _ = CASE_SCHEMA.check(make_record(num='  '))
        self.assertEqual(errors, ['empty required field: num'])

    def test_empty_expected_field_is_warning_not_error(self):
        errors, warnings = CASE_SCHEMA.check(make_record(relator='', camara=''))
        self.assertEqual(errors, [])
        self.assertEqual(warnings, ['empty field: relator', 'empty field: camara'])

    def test_bad_date_is_error(self):
        errors, _ = CASE_SCHEMA.check(make_record(processDate='2024-02-01'))
        self.assertTrue(errors and errors[0].startswith('bad date in processDate'))

    def test_missing_key_and_wrong_type(self):
        record = make_record()
        del record['court']
        record['tag'] = 5
        errors, _ = CASE_SCHEMA.check(record)
        self.assertIn('missing key: court', errors)
        self.assertIn('tag is not a string', errors)

    def test_non_mapping_record(self):
        errors, _ = CASE_SCHEMA.check(['x'])
        self.assertTrue(errors)

    def test_validate_raises(self):
        with self.assertRaises(ValidationError):
            CASE_SCHEMA.validate(make_record(ementa=''))

    def test_deduplicate_keeps_first_and_counts(self):
        a, b = make_record(num='1', ementa='first'), make_record(num='1', ementa='second')
        kept, dropped = deduplicate([a, b, make_record(num='2')])
        self.assertEqual([r['num'] for r in kept], ['1', '2'])
        self.assertEqual(kept[0]['ementa'], 'first')
        self.assertEqual(dropped, 1)

    def test_deduplicate_rejects_keyless_record(self):
        with self.assertRaises(ValidationError):
            deduplicate([make_record(num='')])

    def test_fetch_returns_decoded_text(self):
        scraper, _ = make_scraper(['Órgão'.encode('utf-8')])
        self.assertEqual(scraper.fetch('http://example.test/'), 'Órgão')

    def test_fetch_retries_transient_errors_with_exponential_backoff(self):
        script = [http_error(503), urllib.error.URLError('reset'), b'ok']
        scraper, sleeps = make_scraper(script, backoff=2.0)
        self.assertEqual(scraper.fetch('http://example.test/'), 'ok')
        self.assertEqual(sleeps, [2.0, 4.0])

    def test_fetch_honours_retry_after_on_429(self):
        scraper, sleeps = make_scraper([http_error(429, {'Retry-After': '30'}), b'ok'], backoff=1.0)
        scraper.fetch('http://example.test/')
        self.assertEqual(sleeps, [30.0])

    def test_fetch_does_not_retry_404(self):
        scraper, sleeps = make_scraper([http_error(404), b'never reached'])
        with self.assertRaises(FetchError):
            scraper.fetch('http://example.test/')
        self.assertEqual(scraper._opener.calls, 1)
        self.assertEqual(sleeps, [])
        self.assertEqual(scraper.report.failed_requests, ['http://example.test/ (HTTP 404)'])

    def test_fetch_gives_up_after_max_retries(self):
        scraper, sleeps = make_scraper([TimeoutError('t')] * 3, max_retries=2)
        with self.assertRaises(FetchError):
            scraper.fetch('http://example.test/')
        self.assertEqual(scraper._opener.calls, 3)
        self.assertEqual(len(sleeps), 2)
        self.assertEqual(scraper.report.failed_requests, ['http://example.test/'])

    def test_fetch_treats_captcha_page_as_retryable_block(self):
        blocked = b'<title>Just a moment...</title>'
        scraper, sleeps = make_scraper([blocked, b'real data'])
        self.assertEqual(scraper.fetch('http://example.test/'), 'real data')
        self.assertEqual(len(sleeps), 1)

    def test_fetch_persistent_captcha_fails(self):
        scraper, _ = make_scraper([b'g-recaptcha'] * 2, max_retries=1)
        with self.assertRaises(FetchError):
            scraper.fetch('http://example.test/')

    def test_dry_run_writes_nothing(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / 'sub' / 'out.json'
            scraper = BaseScraper('http://example.test/', output_path=str(out), dry_run=True)
            scraper.save([make_record()])
            self.assertFalse(out.exists())
            self.assertFalse(out.parent.exists())

    def test_save_writes_utf8_json(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / 'sub' / 'out.json'
            scraper = BaseScraper('http://example.test/', output_path=str(out))
            scraper.save([make_record(relator='João')])
            self.assertEqual(json.loads(out.read_text(encoding='utf-8'))[0]['relator'], 'João')
            self.assertEqual([p.name for p in out.parent.iterdir()], ['out.json'])

    def test_atomic_write_keeps_old_file_on_failure(self):
        with tempfile.TemporaryDirectory() as td:
            tmp_path = Path(td)
            out = tmp_path / 'out.json'
            write_json_atomic([{'a': 1}], out)
            with self.assertRaises(TypeError):
                write_json_atomic([{'a': object()}], out)
            self.assertEqual(json.loads(out.read_text(encoding='utf-8')), [{'a': 1}])
            self.assertEqual([p.name for p in tmp_path.iterdir()], ['out.json'])

    def test_save_without_output_path_raises(self):
        with self.assertRaises(ScraperError):
            BaseScraper('http://example.test/').save([])

    def test_check_output_dir_fails_loudly(self):
        with tempfile.TemporaryDirectory() as td:
            blocker = Path(td) / 'file'
            blocker.write_text('x', encoding='utf-8')
            scraper = BaseScraper('http://example.test/', output_path=str(blocker / 'out.json'))
            with self.assertRaises(ScraperError):
                scraper.check_output_dir()

    def test_preview_truncates_long_values(self):
        self.assertIn('...', preview([make_record(ementa='x' * 500)]))


if __name__ == '__main__':
    unittest.main()
