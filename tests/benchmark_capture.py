"""Fixed local comparison for feature003. Public sites are never used here."""
import argparse
import hashlib
import json
import statistics
import sys
import threading
import time
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from website_downloader.capture import CaptureOptions
from website_downloader.service import capture_with_options

CSS=b'body{font:18px Arial,sans-serif;background:white;color:#162234;padding:32px}button:hover{background:#aaddff}button:focus{outline:3px solid #164477}'
HTML=b'''<!doctype html><html><head><link rel="stylesheet" href="/fixture.css"></head><body>
<h1>Fixed capture benchmark</h1><p>Two pages, two modes and two extra states.</p>
<a href="/next">Another page</a>
<button type="button" aria-expanded="false" aria-controls="panel" onclick="document.querySelector('#panel').hidden=false;this.setAttribute('aria-expanded','true')">Open example</button>
<div id="panel" hidden>Revealed controlled content.</div>
<details><summary>Read note</summary><p>Controlled note.</p></details>
</body></html>'''

class Fixture(BaseHTTPRequestHandler):
    def do_GET(self):
        body,kind=(CSS,'text/css') if self.path=='/fixture.css' else (HTML,'text/html; charset=utf-8')
        self.send_response(200);self.send_header('Content-Type',kind)
        self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
    def log_message(self,*args):pass

def coverage(report):
    modes=[mode for page in report['pages'] for mode in page['modes'].values()]
    return {'pages':len(report['pages']),'modes':len(modes),
            'captured_states':sum(state['status']=='captured' for mode in modes for state in mode['states']),
            'saved_resources':sum(row['status']=='saved' for row in report['resources']),
            'documents':sum(len(state.get('documents',[])) for mode in modes for state in mode['states'] if state['status']=='captured')}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--variant',choices=['baseline','after','auto'],default='after')
    parser.add_argument('--runs',type=int,default=3)
    args=parser.parse_args()
    if args.runs<1:parser.error('runs must be positive')
    out=ROOT/'.cache/capture-motion/benchmark';out.mkdir(parents=True,exist_ok=True)
    fixture_hash=hashlib.sha256(HTML+CSS).hexdigest()
    baseline_file=out/'baseline.json'
    baseline=json.loads(baseline_file.read_text(encoding='utf-8')) if baseline_file.exists() else None
    if args.variant=='baseline' and baseline is not None:raise RuntimeError('Preserve the existing baseline; choose a different run directory explicitly if a new baseline is authorized.')
    if args.variant=='after' and baseline is None:raise RuntimeError('Record baseline before optimizing')
    if baseline and baseline['fixture_sha256']!=fixture_hash:raise RuntimeError('Benchmark fixture changed')
    server=ThreadingHTTPServer(('127.0.0.1',0),Fixture)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    origin=f'http://127.0.0.1:{server.server_port}'
    options=CaptureOptions(origin+'/',mode='both',include_internal=True,max_pages=2,max_depth=1,
                           timeout_seconds=120,max_states=2,motion_mode='auto' if args.variant=='auto' else 'off')
    record={'variant':args.variant,'fixture_sha256':fixture_hash,'settings':asdict(options),
            'measured_runs':args.runs,'warmup_runs':1,'runs':[]}
    try:
        for index in range(args.runs+1):
            label='warmup' if index==0 else f'measured-{index}'
            print(f'{args.variant}: starting {label}',flush=True)
            events=[];start=time.monotonic()
            result=capture_with_options(options,sites_dir=out/args.variant/'captures',
                                        log_callback=lambda message:events.append({'seconds':round(time.monotonic()-start,4),'stage':message}))
            elapsed=time.monotonic()-start
            report=json.loads(result.report_path.read_text(encoding='utf-8'))
            run={'warmup':index==0,'seconds':round(elapsed,4),'quality':result.status,
                 'coverage':coverage(report),'report_path':str(result.report_path.relative_to(ROOT)),
                 'events':events}
            if run['coverage']['pages']!=2 or run['coverage']['modes']!=4:raise AssertionError(run['coverage'])
            record['runs'].append(run)
            (out/(args.variant+'-in-progress.json')).write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
            print(json.dumps({'variant':args.variant,'run':label,'seconds':run['seconds'],'coverage':run['coverage']}),flush=True)
        measured=[run for run in record['runs'] if not run['warmup']]
        assert all(run['coverage']==measured[0]['coverage'] for run in measured)
        record['median_seconds']=statistics.median(run['seconds'] for run in measured)
        record['coverage']=measured[0]['coverage']
        if args.variant=='after':
            if record['coverage']!=baseline['coverage'] or record['measured_runs']!=baseline['measured_runs']:raise AssertionError('Equivalent scope required')
            record['baseline_median_seconds']=baseline['median_seconds']
            record['improvement_percent']=round(100*(baseline['median_seconds']-record['median_seconds'])/baseline['median_seconds'],2)
            record['improved']=record['median_seconds']<baseline['median_seconds']
        (out/(args.variant+'.json')).write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
    finally:server.shutdown();server.server_close();thread.join()
    print(json.dumps({key:value for key,value in record.items() if key not in ['runs','settings']},ensure_ascii=False),flush=True)
    return 1 if args.variant=='after' and not record['improved'] else 0

if __name__=='__main__':raise SystemExit(main())
