import asyncio,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from website_downloader.resource_ledger import ResourceLedger
from website_downloader.diagnostics import IssueLog
from website_downloader import browser_scripts as scripts
from website_downloader.browser_state import NODES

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
    def test_incremental_invalidation_ancestor_rule_viewport_and_font(self):
        from playwright.async_api import async_playwright
        async def scenario():
            async with async_playwright() as pw:
                browser=await pw.chromium.launch()
                try:
                    page=await browser.new_page(viewport={'width':900,'height':600});await page.add_init_script(scripts.INSTRUMENT)
                    await page.goto('data:text/html,<style>.active p{color:rgb(1,2,3)}@media(max-width:500px){p{font-size:30px}}</style><div><p>Text</p></div>')
                    await page.evaluate(NODES);first=await page.evaluate(scripts.STYLES);second=await page.evaluate(scripts.STYLES)
                    self.assertFalse(first['cache_hit']);self.assertTrue(second['cache_hit'])
                    await page.locator('div').evaluate("e=>e.classList.add('active')");third=await page.evaluate(scripts.STYLES)
                    self.assertFalse(third['cache_hit']);self.assertTrue(any(r['properties']['color']=='rgb(1, 2, 3)' for r in third['observations']))
                    await page.evaluate("()=>document.styleSheets[0].insertRule('p{font-weight:900}',0)");self.assertFalse((await page.evaluate(scripts.STYLES))['cache_hit'])
                    await page.set_viewport_size({'width':390,'height':600});self.assertFalse((await page.evaluate(scripts.STYLES))['cache_hit'])
                    await page.evaluate("()=>document.fonts.dispatchEvent(new Event('loadingdone'))");self.assertFalse((await page.evaluate(scripts.STYLES))['cache_hit'])
                finally:await browser.close()
        asyncio.run(scenario())
