"""In-memory operation summaries and crash markers, without capture payloads."""
import json
import threading
import time
import uuid
from pathlib import Path

from .artifact_store import atomic_json
from .busy import BusyError, hold
from .design_system.source import safe_path


class OperationsLog:
    def __init__(self, root):
        self.root = Path(root).absolute()
        self.rows = {}
        self.tokens = {}
        self.lock = threading.RLock()

    def _path(self, identifier):
        if str(uuid.UUID(identifier)) != identifier:
            raise ValueError("Identificador de operação inválido.")
        return safe_path(self.root, ".cache/library/operations/" + identifier + ".json")

    def begin(self, identifier, kind, target, *, status_url, events_url=None, source_item_id=None, site_id=None):
        path = self._path(identifier)
        token = hold(self.root, ["operation-" + identifier], exclusive=True)
        queued = kind in {"capture", "recapture", "reprocess", "complement"}
        row = {"id": identifier, "kind": kind, "target": target, "status": "processing",
               "job_phase": "queued" if queued else "starting",
               "stage": "Aguardando uma vaga." if queued else "Iniciando operação.", "started_at": time.time(),
               "elapsed_seconds": 0, "status_url": status_url, "events_url": events_url}
        if source_item_id is not None:
            row["source_item_id"] = source_item_id
        if site_id is not None:
            row["site_id"] = site_id
        try:
            atomic_json(path, row)
            with self.lock:
                self.rows[identifier] = row
                self.tokens[identifier] = token
        except BaseException:
            token.release()
            raise

    def update(self, identifier, **values):
        with self.lock:
            if identifier in self.rows:
                self.rows[identifier].update(values)

    def finish(self, identifier, **values):
        with self.lock:
            self.update(identifier, **{"finished_at": time.time(), **values})
            token = self.tokens.pop(identifier, None)
            try:
                self._path(identifier).unlink(missing_ok=True)
            finally:
                if token is not None:
                    token.release()

    def list_operations(self):
        with self.lock:
            folder = safe_path(self.root, ".cache/library/operations")
            if folder.is_dir():
                for path in folder.glob("*.json"):
                    if path.stem in self.tokens:
                        continue
                    try:
                        marker = self._path(path.stem)
                        with hold(self.root, ["operation-" + path.stem], exclusive=True):
                            row = json.loads(marker.read_text(encoding="utf-8"))
                            row.update(id=path.stem, status="interrupted", stage="Operação interrompida pelo encerramento do servidor.",
                                       finished_at=time.time())
                            self.rows[path.stem] = row
                            marker.unlink()
                    except BusyError:
                        # A second live server/process is still executing this operation.
                        try:
                            self.rows[path.stem] = json.loads(path.read_text(encoding="utf-8"))
                        except (OSError, ValueError):
                            pass
                    except (OSError, ValueError, TypeError):
                        continue
            now = time.time()
            self.rows = {key: row for key, row in self.rows.items()
                         if row.get("finished_at", now) >= now - 1800}
            result = []
            for row in self.rows.values():
                item = dict(row)
                item["elapsed_seconds"] = round(max(0, item.get("finished_at", now) - item["started_at"]), 1)
                result.append(item)
            return sorted(result, key=lambda row: row["started_at"], reverse=True)


_logs = {}
_lock = threading.Lock()


def get_log(root):
    root = Path(root).absolute()
    with _lock:
        if root not in _logs:
            _logs[root] = OperationsLog(root)
        return _logs[root]
