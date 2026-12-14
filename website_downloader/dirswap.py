"""Recoverable same-volume folder replacement, limited to managed outputs."""
import json
import os
import shutil
import stat
import uuid
from pathlib import Path

from .artifact_store import atomic_json
from .busy import BusyError, hold
from .design_system.publication import retrying_replace
from .design_system.source import safe_path


def _remove(path):
    def readonly(function, name, error):
        if not isinstance(error, PermissionError):
            raise error
        os.chmod(name, stat.S_IWRITE | stat.S_IREAD)
        function(name)
    if path.exists():
        shutil.rmtree(path, onexc=readonly)


def _paths(root, record):
    tx = record["tx"]
    if str(uuid.UUID(tx)) != tx:
        raise ValueError("Journal de troca inválido.")
    target = safe_path(root, record["target"])
    new = safe_path(root, record["new_dir"])
    backup = safe_path(root, ".cache/library/swap/" + tx + ".backup")
    relative = target.relative_to(root).parts
    if not ((len(relative) == 2 and relative[0] == "sites") or
            (len(relative) == 3 and relative[:2] == ("design-system", "claude"))):
        raise ValueError("Destino fora do acervo gerenciável.")
    new_parts = new.relative_to(root).parts
    if not (new_parts[:3] == (".cache", "library", "rc") and len(new_parts) >= 5 or
            new_parts[:2] == (".cache", "claude-design") and len(new_parts) == 4 and new_parts[-1] == "output"):
        raise ValueError("Origem fora do staging da operação.")
    if record["phase"] not in {"prepared", "old_moved", "committed"}:
        raise ValueError("Fase de troca inválida.")
    return target, new, backup


def swap(new_dir, target, *, work):
    work = Path(work).absolute()
    root = work.parents[2]
    if work != safe_path(root, ".cache/library/swap"):
        raise ValueError("Pasta de journal inválida.")
    tx = str(uuid.uuid4())
    record = {"tx": tx, "target": Path(target).absolute().relative_to(root).as_posix(),
              "new_dir": Path(new_dir).absolute().relative_to(root).as_posix(), "phase": "prepared"}
    target, new, backup = _paths(root, record)
    if not new.is_dir():
        raise ValueError("A nova saída não existe.")
    work.mkdir(parents=True, exist_ok=True)
    target.parent.mkdir(parents=True, exist_ok=True)
    if new.stat().st_dev != target.parent.stat().st_dev:
        raise ValueError("A troca exige origem e destino no mesmo volume.")
    journal = work / (tx + ".json")
    with hold(root, ["swap-" + tx], exclusive=True):
        atomic_json(journal, record)
        try:
            if target.exists():
                retrying_replace(target, backup)
            record["phase"] = "old_moved"
            atomic_json(journal, record)
            retrying_replace(new, target)
            record["phase"] = "committed"
            atomic_json(journal, record)
        except BaseException:
            # Also handle a crash between the last rename and writing committed.
            if target.exists() and not new.exists():
                retrying_replace(target, new)
            if backup.exists() and not target.exists():
                retrying_replace(backup, target)
            raise
        try:
            _remove(backup)
        except OSError:
            return  # a later recovery finishes cleanup of the committed swap
        journal.unlink()


def recover(root):
    root = Path(root).absolute()
    work = safe_path(root, ".cache/library/swap")
    if not work.is_dir():
        return
    for journal in work.glob("*.json"):
        try:
            record = json.loads(safe_path(work, journal.name).read_text(encoding="utf-8"))
            target, new, backup = _paths(root, record)
            if journal.stem != record["tx"]:
                raise ValueError("Identidade de journal inválida.")
            with hold(root, ["swap-" + record["tx"]], exclusive=True):
                if record["phase"] != "committed" and backup.exists():
                    if target.exists():
                        if new.exists():
                            raise ValueError("Conflito na recuperação da troca.")
                        new.parent.mkdir(parents=True, exist_ok=True)
                        retrying_replace(target, new)
                    retrying_replace(backup, target)
                elif not target.exists() and backup.exists():
                    retrying_replace(backup, target)
                _remove(backup)
                _remove(new)
                journal.unlink()
        except BusyError:
            continue  # an active swap must never be recovered by a listing


def purge_trash(root):
    trash = safe_path(root, ".cache/library/trash")
    if not trash.is_dir():
        return
    for entry in trash.iterdir():
        try:
            if str(uuid.UUID(entry.name)) != entry.name:
                continue
            _remove(safe_path(trash, entry.name))
        except (ValueError, OSError):
            continue  # leave foreign items and files still in use untouched
