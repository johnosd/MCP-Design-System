"""Exploratory incremental motion cost on three frozen, local feature004 scenarios."""
import hashlib,json,sys,time,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT),str(ROOT/'tests')]
from component_capture_fixtures import ComponentFixture
from test_capture_motion import MotionFixture
from local_site import local_site
from website_downloader.capture import CaptureOptions
from website_downloader.service import capture_with_options

def main():
    out=ROOT/'.cache/capture-components/benchmark'/('details-'+time.strftime('%Y%m%dT%H%M%S')+'-'+uuid.uuid4().hex[:8]);out.mkdir(parents=True,exist_ok=False)
    corpus={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'tests/component_capture_fixtures.py',ROOT/'tests/test_capture_motion.py')}
    record={'corpus_sha256':corpus,'source':'controlled localhost, no public site','measured_runs':1,'purpose':'exploratory motion-on incremental cost on the new corpus; not equivalent to the historical static baseline or a statistical speed claim','scenarios':[]}
    for name,fixture,path in (('shell-payload-frame',ComponentFixture,'/shell'),('click250-pseudo-svg',ComponentFixture,'/components'),('long-frame-reveal-canvas',MotionFixture,'/reference')):
        scenario={'name':name,'runs':[]};record['scenarios'].append(scenario)
        with local_site(fixture) as origin:
            for mode in ('off','auto'):
                options=CaptureOptions(origin+path,max_states=3,timeout_seconds=90,motion_mode=mode,motion_seconds=1.2,max_motion_frames=6)
                start=time.monotonic();result=capture_with_options(options,sites_dir=out/name/mode/'captures');elapsed=time.monotonic()-start
                report=json.loads(result.report_path.read_text(encoding='utf-8'));descriptor=report['extensions']['component_evidence'];evidence=json.loads((result.output_dir/descriptor['path']).read_text(encoding='utf-8'));motion=evidence['motion']
                run={'motion_mode':mode,'seconds':round(elapsed,4),'quality':result.status,'options':report['options'],'coverage':evidence.get('coverage'),'contexts':len(evidence['contexts']),'instances':len(evidence['instances']),'families':len({r['family_id'] for r in evidence['instances']}),'actions':len(evidence['actions']),'effects':len(motion['observations']),'samples':sum(len(r.get('samples',[])) for r in motion['observations']),'temporal_frames':len(motion['frames']),'sequences':motion.get('sequences',[]),'gaps':len(evidence['gaps']),'output_bytes':sum(p.stat().st_size for p in result.output_dir.rglob('*') if p.is_file()),'performance':report.get('performance'),'report_path':str(result.report_path.relative_to(ROOT))}
                scenario['runs'].append(run);(out/'in-progress.json').write_text(json.dumps(record,indent=2),encoding='utf-8');print(json.dumps({k:run[k] for k in ('motion_mode','seconds','contexts','effects','samples','temporal_frames')}),flush=True)
        a,b=scenario['runs'];scenario['incremental_seconds']=round(b['seconds']-a['seconds'],4);scenario['incremental_bytes']=b['output_bytes']-a['output_bytes']
    for name,digest in corpus.items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    (out/'details.json').write_text(json.dumps(record,indent=2),encoding='utf-8');print(out/'details.json')

if __name__=='__main__':main()
