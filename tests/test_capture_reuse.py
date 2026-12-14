import tempfile, unittest
from pathlib import Path
from types import SimpleNamespace
from website_downloader.resource_ledger import ResourceLedger
from website_downloader.diagnostics import IssueLog

class ReuseTests(unittest.TestCase):
    def request(self,headers=None):return SimpleNamespace(url='https://example.test/a',method='GET',resource_type='stylesheet',headers=headers or {})
    def test_variants_nostore_and_context_partition(self):
        ledger=ResourceLedger('one');a=self.request({'x-theme':'light'});b=self.request({'x-theme':'dark'})
        ledger.record(a,b'light','text/css',200,headers={'cache-control':'max-age=100','vary':'X-Theme'})
        ledger.record(b,b'dark','text/css',200,headers={'cache-control':'max-age=100','vary':'X-Theme'})
        self.assertEqual(ledger.cached(a)['body'],b'light');self.assertEqual(ledger.cached(b)['body'],b'dark')
        self.assertEqual(ResourceLedger('two').cached(a)['decision'],'abort')
        no=ResourceLedger('no');no.record(a,b'private','text/css',200,headers={'cache-control':'no-store, max-age=100'})
        self.assertEqual(no.cached(a)['decision'],'abort')
        ledger.record(a,b'new light','text/css',200,headers={'cache-control':'max-age=100','vary':'X-Theme'})
        self.assertEqual(ledger.cached(a)['decision'],'abort','Conflicting observed bodies cannot be guessed')
    def test_lazy_body_integrity_and_issue_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'blob';path.write_bytes(b'body');ledger=ResourceLedger('one');r=self.request()
            ledger.record(r,b'body','text/css',200,headers={'cache-control':'max-age=100'},body_path=path)
            self.assertNotIn('body',ledger.entries[0]);self.assertEqual(ledger.cached(r)['body'],b'body')
            path.write_bytes(b'corrupt');self.assertEqual(ledger.cached(r)['decision'],'abort')
        issues=IssueLog();issues.extend([{'code':'missing','state_id':'s1'}]*4)
        self.assertEqual(len(issues),1);self.assertEqual(issues[0]['count'],4);self.assertEqual(len(issues[0]['occurrences']),4)
