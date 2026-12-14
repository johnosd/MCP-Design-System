"""One confined Claude job at a time, with replayable events and cancellation."""
import collections
import json
import threading
import time
import uuid

from . import _generate, reserve
from .cli import ClaudeCli
from ..operations_log import get_log
from ..settings import load_settings


class UnavailableError(RuntimeError):
    pass


class ClaudeJobs:
    def __init__(self, root, *, cli=None, live=None):
        self.root = root
        self.cli = cli or ClaudeCli()
        self.live = live
        self.jobs = {}
        self.condition = threading.Condition()

    def status(self):
        return dict(self.cli.status(), consented=load_settings(self.root)["claude"]["consented"])

    def submit(self, ds_id):
        available = self.cli.status()
        if not available["available"]:
            raise UnavailableError(available["reason"])
        lease, row, catalog, site = reserve(self.root, ds_id)
        gid = str(uuid.uuid4())
        try:
            settings = load_settings(self.root)["claude"]
            with self.condition:
                for old, state in list(self.jobs.items()):
                    if state.get("finished_at", float("inf")) < time.time() - 1800:
                        self.jobs.pop(old)
                self.jobs[gid] = {"id": gid, "kind": "claude", "target": row["name"], "ds_id": ds_id,
                                  "status": "processing", "stage": "Preparando referências.", "started_at": time.time(),
                                  "logs": collections.deque(maxlen=1000), "sequence": 0, "cancel": threading.Event()}
            get_log(self.root).begin(gid, "claude", row["name"], status_url=f"/api/claude/operations/{gid}", events_url=f"/api/claude/operations/{gid}/events")
            worker = threading.Thread(target=self._run, args=(gid, ds_id, row, catalog, site, lease, settings), daemon=True)
            worker.name = "claude-design-" + gid
            worker.start()
        except BaseException:
            lease.close()
            with self.condition:
                if gid in self.jobs:
                    self.jobs[gid].update(status='error', finished_at=time.time(), reason='Não foi possível iniciar a geração.')
            get_log(self.root).finish(gid, status="error")
            raise
        return gid

    def _run(self, gid, ds_id, row, catalog, site, lease, settings):
        try:
            state = _generate(self.root, ds_id, row, catalog, site, cli=self.cli, live=self.live,
                              log=lambda message: self.log(gid, message), cancel=self.jobs[gid]["cancel"],
                              model=settings["model"] or None, timeout_seconds=settings["timeout_minutes"] * 60, generation_id=gid)
            with self.condition:
                self.jobs[gid].update(state, finished_at=time.time())
                self.condition.notify_all()
        except Exception as error:
            with self.condition:
                self.jobs[gid].update(status='error', reason=str(error), finished_at=time.time())
                self.condition.notify_all()
        finally:
            try:
                get_log(self.root).finish(gid, **(self.get(gid) or {"status": "error"}))
            finally:
                lease.close()

    def log(self, gid, message):
        with self.condition:
            state = self.jobs[gid]
            state["stage"] = str(message)
            state["sequence"] += 1
            state["logs"].append((state["sequence"], str(message)))
            self.condition.notify_all()
        get_log(self.root).update(gid, stage=str(message), job_phase='running')

    def get(self, gid):
        with self.condition:
            state = self.jobs.get(gid)
            if state is None:
                return None
            result = {key: value for key, value in state.items() if key not in {"logs", "sequence", "cancel"}}
            result["elapsed_seconds"] = round(max(0, state.get("finished_at", time.time()) - state["started_at"]), 1)
            return result

    def cancel(self, gid):
        with self.condition:
            if gid not in self.jobs:
                raise FileNotFoundError("Geração do Claude não encontrada.")
            self.jobs[gid]["cancel"].set()
        self.log(gid, "Cancelamento solicitado; aguardando o encerramento seguro.")
        return self.get(gid)

    def events(self, gid, last=0):
        while True:
            with self.condition:
                state = self.jobs.get(gid)
                if state is None:
                    return
                lines = [(sequence, line) for sequence, line in state["logs"] if sequence > last]
                snapshot = self.get(gid)
            for sequence, line in lines:
                yield f"id: {sequence}\nevent: log\ndata: " + line.replace("\n", "\ndata: ") + "\n\n"
                last = sequence
            yield "event: progress\ndata: " + json.dumps(snapshot, ensure_ascii=False) + "\n\n"
            if snapshot["status"] != "processing":
                yield "event: done\ndata: " + snapshot["status"] + "\n\n"
                return
            with self.condition:
                self.condition.wait(timeout=1)
