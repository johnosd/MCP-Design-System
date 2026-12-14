"""Independent, bounded local generation jobs and replayable progress."""
import collections,hashlib,json,threading,time,uuid
from dataclasses import asdict
from pathlib import Path
from .api import generate_design_system,site_directory
from .publication import SiteBusyError
from ..artifact_store import atomic_json
from ..operations_log import get_log

class GenerationJobs:
    def __init__(self,project_root):
        self.root=Path(project_root);self.jobs={};self.active={}
        self.condition=threading.Condition()
    def submit(self,options,source,on_finish=None):
        key=source.site_key
        with self.condition:
            for gid,job in list(self.jobs.items()):
                if job.get("finished_at",float("inf"))<time.time()-1800:self.jobs.pop(gid,None)
            if key in self.active:raise SiteBusyError("Este site já está sendo gerado.")
            gid=str(uuid.uuid4());now=time.time()
            self.jobs[gid]={"generation_id":gid,"status":"processing","quality":None,"site_key":key,
                "site_id":site_directory(key),"source_id":source.source_id,"started_at":now,
                "last_activity_at":now,"stage":"Iniciando geração.","logs":collections.deque(maxlen=1000),"sequence":0}
            self.active[key]=gid
        try:
            get_log(self.root).begin(gid,'generation',source.site_key,
                status_url='/design-system-api/generations/'+gid,events_url='/design-system-api/generations/'+gid+'/events',
                source_item_id=hashlib.sha256(options.source_dir.name.encode()).hexdigest()[:24],site_id=site_directory(key))
            worker=threading.Thread(target=self._run,args=(gid,options,on_finish),daemon=True)
            worker.name="design-system-"+gid;worker.start()
        except BaseException:
            with self.condition:
                self.jobs[gid].update(status='error',finished_at=time.time());self.active.pop(key,None)
            try:get_log(self.root).finish(gid,status='error')
            finally:
                if on_finish is not None:on_finish()
            raise
        return gid
    def log(self,gid,message):
        with self.condition:
            job=self.jobs[gid];job.update(stage=str(message),last_activity_at=time.time())
            job["sequence"]+=1
            line=f"[+{time.time()-job['started_at']:.0f}s] {message}"
            job["logs"].append((job["sequence"],line));self.condition.notify_all()
        print("[DS "+gid[:8]+"] "+line,flush=True)
        get_log(self.root).update(gid,stage=str(message),job_phase='running')
    def _run(self,gid,options,on_finish=None):
        try:self._execute(gid,options)
        finally:
            try:get_log(self.root).finish(gid,**(self.get(gid) or {'status':'error'}))
            finally:
                if on_finish is not None:on_finish()
    def _execute(self,gid,options):
        self.log(gid,"Geração iniciada; mantendo a captura original.")
        try:
            result=generate_design_system(options,output_root=self.root/"design-system/original",
                cache_dir=self.root/".cache/design-system",generation_id=gid,log_callback=lambda text:self.log(gid,text))
            report=json.loads(result.report_path.read_text(encoding="utf-8"))
            state={"status":"complete" if result.output_dir else "error","quality":result.status,
                   "reasons":list(dict.fromkeys(str(i.get("message",i["code"])) for i in report["issues"]))[:100]}
            state['motion_summary']={'examples':len(report.get('motion_examples',[])),'evidence_only':len(report.get('motion_evidence',[])),'temporal_passed':sum(e.get('validation',{}).get('status')=='passed' for e in report.get('motion_examples',[]))}
            if result.output_dir:
                try:
                    from .catalog_model import catalog_summary
                    from .model import read_model
                    state['catalog_summary']=catalog_summary(read_model(result.output_dir/'catalog-model.json'))
                    state['evidence_url']='/design-system-files/'+site_directory(result.site_key)+'/evidence.html'
                except (OSError,ValueError,KeyError):pass
                state.update(destination=result.output_dir.relative_to(self.root).as_posix(),
                             catalog_url="/design-system-files/"+site_directory(result.site_key)+"/design-system.html",
                             report_url="/design-system-api/sites/"+site_directory(result.site_key)+"/report")
            else:state["report_url"]="/design-system-api/reports/"+gid
        except Exception as error:
            self.log(gid,"Falha: "+str(error))
            state={"status":"error","quality":"error","error":str(error),"code":"site_busy" if isinstance(error,SiteBusyError) else "generation_error"}
            diagnostic=self.root/".cache/design-system/reports"/gid/"generation-report.json"
            atomic_json(diagnostic,{"schema_version":1,"generation_id":gid,"status":"error","issues":[{"code":state["code"],"message":str(error)}],"acceptance":{"status":"pending","owner":"user"}})
            state["report_url"]="/design-system-api/reports/"+gid
        with self.condition:
            job=self.jobs[gid];job.update(state,finished_at=time.time())
            self.active.pop(job["site_key"],None);self.condition.notify_all()
    def get(self,gid):
        with self.condition:
            job=self.jobs.get(gid)
            if job is None:return None
            result={k:v for k,v in job.items() if k not in ("logs","sequence")}
            end=job.get("finished_at",time.time())
            result["elapsed_seconds"]=round(max(0,end-job["started_at"]),1)
            result["last_activity_seconds"]=round(max(0,end-job["last_activity_at"]),1)
            return result
    def events(self,gid,last=0):
        while True:
            with self.condition:
                job=self.jobs.get(gid)
                if job is None:return
                lines=[(i,line) for i,line in job["logs"] if i>last]
                snapshot=self.get(gid)
                if lines and lines[0][0]>last+1:
                    yield "event: warning\ndata: Parte do histórico de logs expirou.\n\n"
            for seq,line in lines:
                yield "id: "+str(seq)+"\nevent: log\ndata: "+line.replace("\n","\ndata: ")+"\n\n"
                last=seq
            yield "event: progress\ndata: "+json.dumps(snapshot,ensure_ascii=False)+"\n\n"
            if snapshot["status"]!="processing":
                yield "event: done\ndata: "+snapshot["status"]+"\n\n";return
            with self.condition:self.condition.wait(timeout=1)
