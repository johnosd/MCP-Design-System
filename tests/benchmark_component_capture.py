"""Run-isolated feature004 comparison. Never overwrites the historical baseline."""
import argparse,hashlib,json,statistics,sys,threading,time,uuid
from dataclasses import asdict
from pathlib import Path
from http.server import ThreadingHTTPServer
from benchmark_capture import Fixture,HTML,CSS,coverage,ROOT
from website_downloader.capture import CaptureOptions
from website_downloader.service import capture_with_options

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--baseline',type=Path,required=True);parser.add_argument('--runs',type=int,default=3);parser.add_argument('--motion',choices=['off','auto'],default='off');args=parser.parse_args()
    if args.runs<1:parser.error('runs must be positive')
    baseline_bytes=args.baseline.read_bytes();baseline=json.loads(baseline_bytes)
    fixture_hash=hashlib.sha256(HTML+CSS).hexdigest()
    if baseline['fixture_sha256']!=fixture_hash:raise ValueError('Fixture changed')
    out=ROOT/'.cache/capture-components/benchmark'/('after-'+time.strftime('%Y%m%dT%H%M%S')+'-'+uuid.uuid4().hex[:8]);out.mkdir(parents=True,exist_ok=False)
    server=ThreadingHTTPServer(('127.0.0.1',0),Fixture);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    options=CaptureOptions(f'http://127.0.0.1:{server.server_port}/',mode='both',include_internal=True,max_pages=2,max_depth=1,timeout_seconds=120,max_states=2,motion_mode=args.motion)
    record={'run_id':out.name,'baseline_path':str(args.baseline),'baseline_sha256':hashlib.sha256(baseline_bytes).hexdigest(),'fixture_sha256':fixture_hash,'settings':asdict(options),'runs':[],'measured_runs':args.runs,'warmup_runs':1,'detail_cost':'component evidence enabled in all runs; motion auto is an additional scope, not an equivalent-speed claim'}
    try:
        for i in range(args.runs+1):
            start=time.monotonic();events=[];result=capture_with_options(options,sites_dir=out/'captures',log_callback=lambda m:events.append({'seconds':round(time.monotonic()-start,4),'stage':m}))
            report=json.loads(result.report_path.read_text(encoding='utf-8'))
            run={'warmup':i==0,'seconds':round(time.monotonic()-start,4),'quality':result.status,'coverage':coverage(report),'performance':report.get('performance',{}),'events':events,'report_path':str(result.report_path.relative_to(ROOT))}
            record['runs'].append(run);(out/'in-progress.json').write_text(json.dumps(record,indent=2),encoding='utf-8');print(json.dumps({k:run[k] for k in ('warmup','seconds','coverage')}),flush=True)
        measured=record['runs'][1:];record['coverage']=measured[0]['coverage'];record['equivalent_coverage']=all(r['coverage']==baseline['coverage'] for r in measured)
        record['median_seconds']=statistics.median(r['seconds'] for r in measured);record['spread_seconds']=max(r['seconds'] for r in measured)-min(r['seconds'] for r in measured)
        record['improvement_percent']=round(100*(baseline['median_seconds']-record['median_seconds'])/baseline['median_seconds'],2) if record['equivalent_coverage'] and args.motion=='off' else None
        record['improved']=bool(record['equivalent_coverage'] and record['improvement_percent'] is not None and record['improvement_percent']>0)
        assert args.baseline.read_bytes()==baseline_bytes
        (out/'after.json').write_text(json.dumps(record,indent=2),encoding='utf-8');print(str(out/'after.json'),flush=True)
    finally:server.shutdown();server.server_close();thread.join()
    return 0 if args.motion=='auto' or record['improved'] else 1

if __name__=='__main__':raise SystemExit(main())
