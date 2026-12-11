"""Opt-in acquisition hypothesis, never a production capture pool or a speed claim."""
import argparse,asyncio,hashlib,json,statistics,threading,time,tracemalloc,uuid
from http.server import ThreadingHTTPServer
from pathlib import Path
from benchmark_capture import Fixture,ROOT
from website_downloader.browser_scripts import STYLES
from playwright.async_api import async_playwright

async def experiment(origin):
    records=[]
    async with async_playwright() as pw:
        async def job(width):
            browser=await pw.chromium.launch();semaphore=asyncio.Semaphore(width)
            try:
                async def page_job(path):
                    async with semaphore:
                        context=await browser.new_context(viewport={'width':1280,'height':720},service_workers='block')
                        try:
                            page=await context.new_page();await page.goto(origin+path,wait_until='load');await page.evaluate('()=>document.fonts.ready')
                            text=await page.locator('body').inner_text();styles=await page.evaluate(STYLES);png=await page.screenshot()
                            return hashlib.sha256(json.dumps([text,styles],sort_keys=True).encode()+png).hexdigest()
                        finally:await context.close()
                return await asyncio.gather(*(page_job(path) for path in ('/','/next')))
            finally:await browser.close()
        for jobs in (1,2):
            for width in (1,2):
                rows=[]
                for index in range(4):
                    tracemalloc.start();start=time.monotonic();cpu=time.process_time();proof=await asyncio.gather(*(job(width) for _ in range(jobs)))
                    elapsed=time.monotonic()-start;peak=tracemalloc.get_traced_memory()[1];tracemalloc.stop()
                    rows.append({'warmup':index==0,'seconds':round(elapsed,4),'python_cpu_seconds':round(time.process_time()-cpu,4),'python_heap_peak_bytes':peak,'proofs':proof,'page_contexts':jobs*2})
                records.append({'jobs':jobs,'internal_width':width,'median_seconds':statistics.median(r['seconds'] for r in rows[1:]),'spread_seconds':max(r['seconds'] for r in rows[1:])-min(r['seconds'] for r in rows[1:]),'runs':rows})
    return records

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--experiment',action='store_true',required=True);parser.parse_args()
    server=ThreadingHTTPServer(('127.0.0.1',0),Fixture);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    try:records=asyncio.run(experiment(f'http://127.0.0.1:{server.server_port}'))
    finally:server.shutdown();server.server_close();thread.join()
    hashes={h for record in records for run in record['runs'] for job in run['proofs'] for h in job}
    output={'variants':records,'equivalent_acquisition':len(hashes)==1,'decision':'keep_sequential','reason':'Acquisition-only hypothesis excludes restoration, motion, persistence and full validation. It does not demonstrate an integrated gain with equivalent feature coverage. No production adapter/context ownership changed.','measurement_limits':'Python CPU and heap only; Chromium RSS/CPU and disk I/O are not measured. Full pipeline counters and bytes are in the separate capture benchmark.'}
    out=ROOT/'.cache/capture-components/benchmark'/('concurrency-'+time.strftime('%Y%m%dT%H%M%S')+'-'+uuid.uuid4().hex[:8]);out.mkdir(parents=True,exist_ok=False)
    (out/'experiment.json').write_text(json.dumps(output,indent=2),encoding='utf-8');print(out/'experiment.json')
    return 0 if output['equivalent_acquisition'] else 1

if __name__=='__main__':raise SystemExit(main())
