import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from persona_lab.collect import collect, validate_url

class CollectionTests(unittest.TestCase):
    def test_restricts_scheme_domain_and_query(self):
        for url in ('http://example.org/a','https://other.org/a','https://example.org/a?token=x','https://127.0.0.1/a'):
            with self.assertRaises(ValueError): validate_url(url,'example.org')
    def test_robots_denial_stops_before_page_fetch(self):
        with tempfile.TemporaryDirectory() as t, patch('persona_lab.collect._get',return_value=(b'User-agent: *\nDisallow: /private\n','text/plain')) as get:
            with self.assertRaisesRegex(ValueError,'disallows'):collect('https://example.org/private','example.org','approved source','permitted reuse',Path(t)/'data.jsonl')
            self.assertEqual(get.call_count,1)
    def test_unsupported_wildcard_fails_closed(self):
        with tempfile.TemporaryDirectory() as t, patch('persona_lab.collect._get',return_value=(b'User-agent: *\nDisallow: /private*\n','text/plain')):
            with self.assertRaisesRegex(ValueError,'more capable parser'):collect('https://example.org/a','example.org','approved source','permitted reuse',Path(t)/'data.jsonl')
    def test_collect_is_exclusive_and_records_provenance(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'private'/'source.jsonl'
            with patch('persona_lab.collect._get',side_effect=[(b'User-agent: *\nAllow: /\n','text/plain'),(b'Public example','text/plain')]):
                result=collect('https://example.org/a','example.org','approved source','permitted reuse',p)
            row=json.loads(p.read_text())
            self.assertEqual(row['text'],'Public example')
            self.assertEqual(len(result['sha256']),64)
            self.assertEqual(p.stat().st_mode & 0o777,0o600)
            with patch('persona_lab.collect._get',side_effect=[(b'User-agent: *\nAllow: /\n','text/plain'),(b'Other','text/plain')]):
                with self.assertRaises(FileExistsError):collect('https://example.org/a','example.org','approved source','permitted reuse',p)
            self.assertEqual(json.loads(p.read_text())['text'],'Public example')
if __name__=='__main__': unittest.main()
