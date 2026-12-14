"""Local management UI; captured HTML is never executed on this origin."""
import io
import json
import queue
import threading
import time
import uuid
import zipfile
from dataclasses import asdict
from pathlib import Path
from flask import Flask, Response, jsonify, render_template, request, send_file
from .service import PROJECT_ROOT, capture_with_options
from .capture import CaptureOptions,capture_reasons
from .artifact_store import confined
from .capture_jobs import CaptureScheduler
from .local_server import create_local_server
from .settings import load_settings
from .operations_log import get_log
from .busy import BusyError, hold

app=Flask(__name__)
from .web_guard import install_guard
install_guard(app)
from .design_system.web import register_design_system
register_design_system(app,lambda:PROJECT_ROOT)
message_queues={}
download_results={}
state_lock=threading.Lock()
capture_scheduler=CaptureScheduler(capacity=2)

def _expire_sessions():
    cutoff=time.time()-1800
    with state_lock:
        for session_id,result in list(download_results.items()):
            if result.get("finished_at",float("inf"))<cutoff:
                download_results.pop(session_id,None);message_queues.pop(session_id,None)

def _report_for(capture_id):
    try:
        if str(uuid.UUID(capture_id))!=capture_id:return None
    except ValueError:return None
    sites=(PROJECT_ROOT/"sites").resolve()
    candidates=[]
    if sites.exists():
        for directory in sites.iterdir():
            resolved=directory.resolve()
            if resolved.parent==sites and directory.is_dir() and not (directory/".publishing").exists():
                candidates.append((directory/"capture-report.json",sites))
    diagnostics=(PROJECT_ROOT/".cache"/"website-downloader"/"reports").resolve()
    candidates.append((diagnostics/capture_id/"capture-report.json",diagnostics))
    for path,allowed_root in candidates:
        if not path.resolve().is_relative_to(allowed_root):continue
        try:
            report=json.loads(path.read_text(encoding="utf-8"))
            if report.get("capture_id")==capture_id:return path,report
        except (OSError,ValueError):continue
    return None

def process_download(session_id,options,capture_id,runner=None,metadata=None,release=None,operation_log=None):
    try:
        _process_download(session_id,options,capture_id,runner,metadata,operation_log)
    finally:
        try:
            if operation_log is not None:
                operation_log.finish(session_id,**(_progress(session_id) or {"status":"error"}))
        finally:
            if release is not None:release()

def _process_download(session_id,options,capture_id,runner=None,metadata=None,operation_log=None):
    messages=message_queues[session_id]
    def log(message):
        now=time.time()
        with state_lock:
            state=download_results[session_id]
            state.update(stage=str(message),last_activity_at=now)
            elapsed=max(0,now-state["started_at"])
        if operation_log is not None:operation_log.update(session_id,stage=str(message))
        line=f"[+{elapsed:.0f}s] {message}"
        messages.put(line)
        print(f"[{capture_id[:8]}] {line}",flush=True)
    def phase(value):
        with state_lock:
            state=download_results[session_id]
            state['job_phase']=value
            if value=='running':state['execution_started_at']=time.time()
        if operation_log is not None:operation_log.update(session_id,job_phase=value)
        if value=='running':
            log('Operação iniciada; preparando '+metadata['operation']+'.' if metadata else 'Download iniciado; preparando captura.')
        elif capture_scheduler.status()['running'] >= capture_scheduler.capacity:
            log('Aguardando uma vaga de extração.')
    try:
        captured=capture_scheduler.run(
            lambda:runner(log,capture_id) if runner else capture_with_options(options,log_callback=log,capture_id=capture_id),on_state=phase)
        report=json.loads(captured.report_path.read_text(encoding="utf-8"))
        reasons=capture_reasons(report)
        result={"status":"complete" if captured.output_dir else "error","quality":captured.status,
                "capture_id":captured.capture_id,"report_url":f"/captures/{captured.capture_id}/report",
                "validation_status":report["validation"]["status"],"reasons":list(dict.fromkeys(reasons)),
                "options":asdict(options),"finished_at":time.time()}
        result['performance']=report.get('performance',{})
        result.update(metadata or {})
        if (metadata or {}).get('operation')=='recapture':result['replaced']=captured.output_dir is not None
        result['provenance']=report.get('provenance')
        result['motion_summary']={}
        for page in report.get('pages',[]):
            for mode,data in page['modes'].items():
                for row in data.get('motion',{}).get('observations',[]):
                    key=row['status'];result['motion_summary'][key]=result['motion_summary'].get(key,0)+1
        if captured.output_dir:
            result["site_path"]=captured.output_dir.relative_to(PROJECT_ROOT.resolve()).as_posix()
        else:result["error"]="; ".join(reasons) or "Nenhum conteúdo útil."
    except Exception as error:
        log(f"Falha no download: {error}")
        result={"status":"error","quality":"error","error":str(error),"capture_id":capture_id,"finished_at":time.time()}
        if metadata:
            result.update(metadata)
    with state_lock:
        download_results[session_id].update(result,job_phase='finished')

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/start-download",methods=["POST"])
def start_download():
    try:
        body=request.get_json(silent=True)
        if not isinstance(body,dict):raise ValueError("Envie um objeto JSON com a URL.")
        options=CaptureOptions.from_dict({**load_settings(PROJECT_ROOT)["capture"],**body})
    except (ValueError,TypeError) as error:return jsonify(error=str(error)),400
    return jsonify(_enqueue(options))

def _enqueue(options,runner=None,metadata=None,release=None):
    _expire_sessions()
    session_id=str(uuid.uuid4());capture_id=str(uuid.uuid4())
    release_callback=release
    released=False
    def release_once():
        nonlocal released
        with state_lock:
            if released:return
            released=True
        if release_callback is not None:release_callback()
    with state_lock:
        message_queues[session_id]=queue.Queue()
        now=time.time()
        download_results[session_id]={"status":"processing","capture_id":capture_id,"options":asdict(options),
                                     "started_at":now,"queued_at":now,"job_phase":"queued",
                                     "last_activity_at":now,"stage":"Aguardando uma vaga de extração."}
        download_results[session_id].update(metadata or {})
    operation_log=get_log(PROJECT_ROOT)
    try:
        kind=(metadata or {}).get('operation','capture')
        if kind in {'transform','analyze','validate'}:kind='reprocess'
        operation_log.begin(session_id,kind,options.url,
                            status_url='/status/'+session_id,events_url='/stream/'+session_id,
                            source_item_id=(metadata or {}).get('source_item_id'))
        worker=threading.Thread(target=process_download,args=(session_id,options,capture_id,runner,metadata,release_once,operation_log),daemon=True)
        worker.name="capture-"+session_id
        worker.start()
    except BaseException:
        with state_lock:
            download_results[session_id].update(status='error',finished_at=time.time(),job_phase='finished',
                                                error='Não foi possível iniciar a operação.')
        try:operation_log.finish(session_id,status='error',stage='Não foi possível iniciar a operação.')
        finally:release_once()
        raise
    return dict(session_id=session_id,capture_id=capture_id,options=asdict(options),status_url='/status/'+session_id,events_url='/stream/'+session_id,**(metadata or {}))

from .web_management import register_management
register_management(app,lambda:PROJECT_ROOT,_enqueue)

@app.route('/captures/<capture_id>/operations',methods=['GET','POST'])
@app.route('/captures/<capture_id>/complement',methods=['POST'])
def capture_operation(capture_id):
    from .operations import resolve_capture,local_limits,require_material,MaterialUnavailable,reprocess_capture,complement_plan,complement_capture
    from .component_evidence import read_component_evidence
    try:
        source=resolve_capture(capture_id,sites_dir=PROJECT_ROOT/'sites')
        if request.method=='GET':
            descriptor=source.report.get('extensions',{}).get('component_evidence')
            gaps=read_component_evidence(source.root,descriptor)['gaps'] if descriptor else []
            return jsonify(source_capture_id=capture_id,origin=source.report['requested_url'],options=source.report['options'],gaps=gaps,scope=[{'url':p['final_url'] or p['requested_url'],'modes':list(p['modes'])} for p in source.report['pages']],operations=['transform','analyze','validate'],complement_available=bool(gaps))
        body=request.get_json(silent=True)
        complement=request.path.endswith('/complement')
        allowed={'gap_ids','limits'} if complement else {'operation','limits'}
        if not isinstance(body,dict) or set(body)-allowed:raise ValueError('Objeto de operação inválido.')
        if complement:
            gap_ids=body.get('gap_ids');limits=body.get('limits',{})
            options,scope=complement_plan(source,gap_ids,limits)
            runner=lambda log,cid:complement_capture(source,gap_ids,sites_dir=PROJECT_ROOT/'sites',limits=limits,log=log,capture_id=cid)
            metadata={'operation':'complement','source_capture_id':capture_id,'requested_gap_ids':gap_ids,'scope':scope}
        else:
            operation=body.get('operation');limits=local_limits(body.get('limits',{}));require_material(source,operation)
            from dataclasses import replace
            options=replace(CaptureOptions.from_dict(source.report['options']),timeout_seconds=limits['timeout_seconds'])
            runner=lambda log,cid:reprocess_capture(source,operation,sites_dir=PROJECT_ROOT/'sites',limits=limits,log=log,capture_id=cid)
            metadata={'operation':operation,'source_capture_id':capture_id}
        from .library import item_id
        token=hold(PROJECT_ROOT,['site-'+item_id(source.root.name)])
        try:return jsonify(_enqueue(options,runner,metadata,release=token.release)),202
        except BaseException:
            token.release();raise
    except BusyError as error:return jsonify(error=str(error),code='busy'),409
    except MaterialUnavailable as error:return jsonify(error=str(error)),422
    except FileNotFoundError as error:return jsonify(error=str(error)),404
    except (ValueError,TypeError) as error:return jsonify(error=str(error)),400

def _progress(session_id):
    with state_lock:
        stored=download_results.get(session_id)
        if stored is None:return None
        result=dict(stored)
    now=result.get("finished_at",time.time())
    result["elapsed_seconds"]=round(max(0,now-result.get("started_at",now)),1)
    result["last_activity_seconds"]=round(max(0,now-result.get("last_activity_at",now)),1)
    execution_start=result.get('execution_started_at')
    queued_at=result.get('queued_at',result.get('started_at',now))
    result['queue_wait_seconds']=round(max(0,(execution_start or now)-queued_at),1)
    result['execution_elapsed_seconds']=round(max(0,now-execution_start),1) if execution_start else 0
    result['concurrency']=capture_scheduler.status()
    return result

@app.route("/status/<session_id>")
def status(session_id):
    result=_progress(session_id)
    return jsonify(result) if result is not None else (jsonify(error="Sessão não encontrada."),404)

@app.route("/stream/<session_id>")
def stream(session_id):
    messages=message_queues.get(session_id)
    if messages is None:return jsonify(error="Sessão não encontrada."),404
    def progress_event():
        # Connection heartbeat reports time only; it never renews browser activity.
        data=_progress(session_id) or {}
        return "event: progress\ndata: "+json.dumps({key:data.get(key) for key in
            ("status","stage","elapsed_seconds","last_activity_seconds","options","job_phase",
             "queue_wait_seconds","execution_elapsed_seconds","concurrency")},ensure_ascii=False)+"\n\n"
    def generate():
        yield progress_event()
        while True:
            try:
                message=messages.get(timeout=1)
                yield "data: "+str(message).replace("\n","\ndata: ")+"\n\n"
            except queue.Empty:
                yield progress_event()
            result=download_results.get(session_id,{})
            if result.get("status") in ("complete","error") and messages.empty():
                yield progress_event()
                yield f"event: done\ndata: {result['status']}\n\n";break
    return Response(generate(),mimetype="text/event-stream",
                    headers={"Cache-Control":"no-cache","X-Accel-Buffering":"no"})

def _archive(destination):
    destination=destination.resolve()
    if not destination.is_relative_to((PROJECT_ROOT/"sites").resolve()) or (destination/".publishing").exists() or not (destination/"index.html").is_file():
        return jsonify(error="Captura não encontrada."),404
    archive=io.BytesIO()
    with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as output:
        for file in destination.rglob("*"):
            if file.is_file() and file.resolve().is_relative_to(destination):
                output.write(file,file.relative_to(destination).as_posix())
    archive.seek(0)
    return send_file(archive,mimetype="application/zip",as_attachment=True,download_name=destination.name+".zip")

@app.route("/download-file/<session_id>")
def download_file(session_id):
    result=download_results.get(session_id,{})
    if result.get("status")!="complete":return jsonify(error="Arquivo não disponível."),404
    return _archive(PROJECT_ROOT/result["site_path"])

@app.route("/captures/<capture_id>/report")
def capture_report(capture_id):
    found=_report_for(capture_id)
    if not found:return jsonify(error="Relatório não encontrado."),404
    return jsonify(found[1])

@app.route("/captures/<capture_id>/archive")
def capture_archive(capture_id):
    found=_report_for(capture_id)
    if not found or found[1]["status"]=="error":return jsonify(error="Captura não encontrada."),404
    return _archive(found[0].parent)

@app.route("/captures/<capture_id>/artifacts/<path:relative>")
def capture_artifact(capture_id,relative):
    found=_report_for(capture_id)
    if not found:return jsonify(error="Captura não encontrada."),404
    try:target=confined(found[0].parent,relative)
    except ValueError:return jsonify(error="Caminho inválido."),404
    if not target.is_file():return jsonify(error="Artefato não encontrado."),404
    # Every artifact is a download. CSP also contains active SVG/HTML if a browser ignores disposition.
    response=send_file(target,as_attachment=True,download_name=target.name)
    response.headers["Content-Security-Policy"]="sandbox; default-src 'none'"
    response.headers["X-Content-Type-Options"]="nosniff"
    return response

def main():
    import argparse
    import urllib.request
    import webbrowser

    parser = argparse.ArgumentParser(description="Interface local do Website Downloader")
    parser.add_argument("--open-browser", action="store_true", help="Abre a página após o servidor iniciar")
    args = parser.parse_args()
    from . import dirswap
    dirswap.recover(PROJECT_ROOT)
    dirswap.purge_trash(PROJECT_ROOT)
    get_log(PROJECT_ROOT).list_operations()
    # Bind before opening a tab: a failed second start must not appear successful
    # by opening an older server that happens to answer on the same port.
    server = create_local_server(app, host='127.0.0.1', port=5001)
    if args.open_browser:
        def open_when_ready():
            for _ in range(100):
                try:
                    with urllib.request.urlopen("http://127.0.0.1:5001", timeout=0.5):
                        pass
                except OSError:
                    time.sleep(0.1)
                    continue
                webbrowser.open("http://127.0.0.1:5001")
                return
        threading.Thread(target=open_when_ready, daemon=True).start()
    print('MCP Design System: http://127.0.0.1:5001', flush=True)
    try:
        server.serve_forever()
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
