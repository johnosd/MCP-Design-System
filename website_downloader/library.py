"""Read-only inventories and explicit, confined library mutations. No Flask."""
import hashlib
import json
import os
import tempfile
import threading
import time
import uuid
from dataclasses import replace
from contextlib import ExitStack
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

from .artifact_store import atomic_json
from .busy import BusyError, hold
from .capture import CaptureOptions
from .design_system.publication import retrying_replace, DesignSystemPublisher, MANIFEST
from .design_system.api import site_identity, site_directory
from .design_system.source import safe_path
from . import dirswap, service
from .settings import load_settings


_headers = {}
_inventory_probe_lock = threading.RLock()


def item_id(name):
    return hashlib.sha256(name.encode()).hexdigest()[:24]


def read_header(path):
    """Read complete leading fields, never deserialize a multi-MB report body."""
    path = Path(path)
    try:
        stat = path.stat()
        signature = (stat.st_mtime_ns, stat.st_size)
        cached = _headers.get(path)
        if cached and cached[0] == signature:
            return dict(cached[1])
        with path.open("rb") as stream:
            text = stream.read(8192).decode("utf-8", errors="replace")
        decoder = json.JSONDecoder()
        position = text.index("{") + 1
        result = {}
        while position < len(text):
            position += len(text[position:]) - len(text[position:].lstrip())
            if text[position:position+1] in {"}", ""}:
                break
            key, position = decoder.raw_decode(text, position)
            position += len(text[position:]) - len(text[position:].lstrip())
            if text[position:position+1] != ":":
                break
            position += 1
            position += len(text[position:]) - len(text[position:].lstrip())
            try:
                value, end = decoder.raw_decode(text, position)
            except ValueError:
                break  # the first large field is intentionally not read in full
            result[key] = value
            position = end
            position += len(text[position:]) - len(text[position:].lstrip())
            if text[position:position+1] != ",":
                break
            position += 1
        if len(_headers) >= 1000:
            _headers.clear()
        _headers[path] = (signature, result)
        return dict(result)
    except (OSError, ValueError, TypeError):
        return {}


def _metadata(root):
    path = safe_path(root, "sites/.library.json")
    try:
        if path.stat().st_size > 1024 * 1024:
            raise ValueError("Metadados do acervo excedem o limite.")
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("version") != 1 or not isinstance(data.get("items"), dict):
            raise ValueError("Metadados do acervo inválidos.")
        return data
    except FileNotFoundError:
        return {"version": 1, "items": {}}


def _directories(root, relative):
    folder = safe_path(root, relative)
    if not folder.is_dir():
        return
    for entry in sorted(folder.iterdir()):
        if entry.name.startswith(".") or not entry.is_dir():
            continue
        try:
            yield safe_path(folder, entry.name)
        except ValueError:
            continue  # links/junctions are not managed items


def resolve_site(root, identifier):
    for directory in _directories(root, "sites"):
        if item_id(directory.name) == identifier:
            return directory
    raise FileNotFoundError("Site não encontrado.")


def _size(directory):
    total = 0
    for folder, dirs, files in os.walk(directory, followlinks=False):
        dirs[:] = [name for name in dirs if not (Path(folder) / name).is_symlink()
                   and not getattr(Path(folder) / name, "is_junction", lambda: False)()]
        for name in files:
            file = Path(folder) / name
            if not file.is_symlink():
                try:
                    total += file.stat().st_size
                except OSError:
                    pass
    return total


def _busy(root, key):
    # Two concurrent inventories must not mistake each other's temporary
    # writer probe for a real job. Actual operation locks remain independent.
    with _inventory_probe_lock:
        try:
            with hold(root, [key], exclusive=True):
                return False
        except BusyError:
            return True


def _site_row(root, directory, metadata):
    marker = safe_path(directory, ".publishing")
    incomplete = marker.exists()
    if incomplete and time.time() - marker.stat().st_mtime <= 300:
        return None
    report = read_header(safe_path(directory, "capture-report.json"))
    capture = read_header(safe_path(directory, "capture.json"))
    origin = report.get("requested_url") or capture.get("url") or metadata["items"].get(directory.name, {}).get("origin_url")
    identifier = item_id(directory.name)
    return {"id": identifier, "name": directory.name, "origin_url": origin,
            "final_url": report.get("final_url"),
            "created_at": report.get("created_at") or capture.get("saved_at") or datetime.fromtimestamp(directory.stat().st_mtime, timezone.utc).isoformat(),
            "mode": report.get("options", {}).get("mode", capture.get("mode", "unknown")),
            "quality": "incomplete" if incomplete else report.get("status", capture.get("quality", "unknown")),
            "size_bytes": _size(directory), "capture_id": report.get("capture_id", capture.get("capture_id")),
            "legacy": not bool(report), "busy": _busy(root, "site-" + identifier),
            "open_url": None if incomplete or not (directory / "index.html").is_file() else f"/library-files/sites/{identifier}/index.html",
            "design_systems": []}


def _site_rows(root):
    """SiteRow dicts for every folder in <root>/sites."""
    metadata = _metadata(root)
    rows = []
    for directory in _directories(root, "sites"):
        try:
            row = _site_row(root, directory, metadata)
            if row is not None:
                rows.append(row)
        except FileNotFoundError:
            continue  # another tab may have just removed the directory
    return rows


def list_sites(root):
    """Attach linked catalogs without loading generation report bodies."""
    rows = _site_rows(root)
    catalogs = list_design_systems(root, sites=rows)
    for row in rows:
        row["design_systems"] = [{"id": ds["id"], "name": ds["name"]} for ds in catalogs if ds["source_item_id"] == row["id"]]
    return rows


def set_origin(root, item_id, url):
    url = CaptureOptions(url).url
    with hold(root, ["site-" + item_id, "library-metadata"], exclusive=True):
        directory = resolve_site(root, item_id)
        metadata = _metadata(root)
        report = read_header(safe_path(directory, "capture-report.json"))
        capture = read_header(safe_path(directory, "capture.json"))
        if report.get("requested_url") or capture.get("url"):
            raise ValueError("A captura já tem uma URL de origem registrada.")
        if (directory / ".publishing").exists():
            raise ValueError("Captura incompleta: apenas a exclusão está disponível.")
        metadata["items"][directory.name] = {"origin_url": url}
        atomic_json(safe_path(root, "sites/.library.json"), metadata)
    return {"id": item_id, "origin_url": url}


def _delete_directory(root, directory):
    _delete_many(root, [directory])


def _delete_many(root, directories):
    moved = []
    try:
        for directory in directories:
            trash = safe_path(root, ".cache/library/trash/" + str(uuid.uuid4()))
            trash.parent.mkdir(parents=True, exist_ok=True)
            retrying_replace(directory, trash)
            moved.append((directory, trash))
    except OSError as error:
        for directory, trash in reversed(moved):
            retrying_replace(trash, directory)
        if isinstance(error, PermissionError):
            raise BusyError("Não foi possível excluir: há arquivos em uso. Tente novamente.") from error
        raise
    for _, trash in moved:
        try:
            dirswap._remove(trash)
        except OSError:
            pass  # the item is gone; startup retries its owned trash directory


def delete_site(root, item_id, *, delete_design_systems=False):
    """Return the deleted ids; BusyError while an operation uses the item."""
    resolve_site(root, item_id)
    with hold(root, ["site-" + item_id, "library-metadata"], exclusive=True), ExitStack() as stack:
        directory = resolve_site(root, item_id)
        metadata = _metadata(root)
        linked = [ds for ds in list_design_systems(root) if ds["source_item_id"] == item_id] if delete_design_systems else []
        stack.enter_context(hold(root, ["ds-" + ds["id"] for ds in linked], exclusive=True))
        paths = [directory]
        for ds in linked:
            _, target = resolve_design_system(root, ds["id"])
            _publication_lock(root, ds, target, stack)
            paths.extend(_ds_paths(root, ds["id"], target))
        _delete_many(root, paths)
        if metadata["items"].pop(directory.name, None) is not None:
            atomic_json(safe_path(root, "sites/.library.json"), metadata)
    return [item_id, *[ds["id"] for ds in linked]]


def recapture_runner(root, item_id, *, url=None):
    """Return (options, runner(log, capture_id) -> CaptureResult, metadata) for app._enqueue."""
    root = Path(root).absolute()
    directory = resolve_site(root, item_id)
    if (directory / ".publishing").exists():
        raise ValueError("Captura incompleta: apenas a exclusão está disponível.")
    row = _site_row(root, directory, _metadata(root))
    if not row["origin_url"] and not url:
        raise ValueError("origin_required: informe a URL de origem antes de recapturar.")
    report = read_header(safe_path(directory, "capture-report.json"))
    current = load_settings(root)["capture"]
    recorded = report.get("options")
    if row["origin_url"] and url and url != row["origin_url"]:
        raise ValueError("A recaptura deve usar a URL de origem registrada.")
    values = dict(recorded or current)
    if not recorded and row["mode"] in {"desktop", "mobile", "both"}:
        values["mode"] = row["mode"]
    values.update(url=row["origin_url"] or url, parallelism=current["parallelism"])
    options = CaptureOptions.from_dict(values)
    def runner(log, capture_id):
        staging = safe_path(root, ".cache/library/rc")
        staging.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="recapture-", dir=staging) as temporary:
            result = service.capture_with_options(options, sites_dir=Path(temporary) / "sites",
                         cache_dir=safe_path(root, ".cache/website-downloader"), log_callback=log, capture_id=capture_id)
            if result.output_dir is None:
                return result
            dirswap.swap(result.output_dir, directory, work=root / ".cache/library/swap")
            return replace(result, output_dir=directory, report_path=directory / "capture-report.json")
    return options, runner, {"operation": "recapture", "source_item_id": item_id, "replaced": False, "replaced_capture_id": row["capture_id"]}


def _small_json(path):
    try:
        if path.stat().st_size > 2 * 1024 * 1024:
            return {}
        value = json.loads(path.read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else {}
    except (OSError, ValueError):
        return {}


def list_design_systems(root, *, sites=None):
    sites = _site_rows(root) if sites is None else sites
    rows = []
    for relative, composed in (("design-system/original", False), ("design-system/new", True)):
        for directory in _directories(root, relative):
            catalog = next((name for name in ("design-system.html", "design_system.html", "index.html")
                            if safe_path(directory, name).is_file()), None)
            if catalog is None:
                continue
            manifest = _small_json(safe_path(directory, MANIFEST))
            generated = bool(manifest.get("site_key")) and not composed
            if generated:
                try:
                    generated = site_directory(manifest["site_key"]) == directory.name
                except ValueError:
                    generated = False
            kind = "composed" if composed else "generated" if generated else "legacy"
            identifier = "g-" + directory.name if generated else ("c-" if composed else "l-") + item_id(directory.name)
            report = read_header(safe_path(directory, "generation-report.json")) if generated else {}
            source = report.get("source", {})
            matched = next((site for site in sites if source.get("source_id") and site["capture_id"] == source["source_id"]), None)
            if matched is None and generated:
                candidates = []
                for site in sites:
                    try:
                        if site["origin_url"] and site_identity(site["origin_url"]) == manifest["site_key"] and site["quality"] != "incomplete":
                            candidates.append(site)
                    except ValueError:
                        continue
                matched = max(candidates, key=lambda row: row["created_at"] or "", default=None)
            warnings = [] if generated else ["manual"]
            if generated:
                owned = {name.split("/")[0] for name in manifest.get("files", {})} | {MANIFEST}
                if any(entry.name not in owned for entry in directory.iterdir()):
                    warnings.append("extra_files")
            claude = None
            version = safe_path(root, "design-system/claude/" + identifier)
            info = _small_json(safe_path(version, "claude.json"))
            if info and safe_path(version, "design-system.html").is_file():
                claude = {"status": "current" if info.get("source_generation_id") == report.get("generation_id") else "outdated",
                          "open_url": f"/library-files/claude/{quote(identifier)}/design-system.html",
                          "changes_url": f"/library-files/claude/{quote(identifier)}/changes.md",
                          "created_at": info.get("created_at"), "model": info.get("model"),
                          "summary": info.get("summary", ""), "warnings": info.get("warnings", [])}
            rows.append({"id": identifier, "kind": kind, "name": directory.name,
                         "origin_url": source.get("origin_url") or (matched["origin_url"] if matched else None),
                         "updated_at": report.get("created_at") or datetime.fromtimestamp(directory.stat().st_mtime, timezone.utc).isoformat(),
                         "source_item_id": matched["id"] if matched else None,
                         "open_url": f"/design-system-files/{quote(directory.name)}/{catalog}" if generated else f"/library-files/ds/{identifier}/{quote(catalog)}",
                         "warnings": warnings, "claude": claude, "busy": _busy(root, "ds-" + identifier)})
            if generated:
                from .design_system.refine import layer_info
                rows[-1].update(site_id=directory.name, generation_id=report.get('generation_id'),
                                quality=report.get('status', 'unknown'), llm=layer_info(directory, report.get('generation_id')))
    return rows


def resolve_design_system(root, ds_id):
    row = next((row for row in list_design_systems(root) if row["id"] == ds_id), None)
    if row is None:
        raise FileNotFoundError("Design system não encontrado.")
    relative = "design-system/new" if row["kind"] == "composed" else "design-system/original"
    return row, safe_path(root, relative + "/" + row["name"])


def _publication_lock(root, row, target, stack):
    if row["kind"] == "generated":
        manifest = _small_json(safe_path(target, MANIFEST))
        publisher = DesignSystemPublisher(Path(root) / "design-system/original", Path(root) / ".cache/design-system")
        stack.enter_context(publisher.transaction(manifest["site_key"]))


def _ds_paths(root, ds_id, target):
    paths = [target]
    version = safe_path(root, "design-system/claude/" + ds_id)
    if version.exists():
        paths.append(version)
    return paths


def delete_design_system(root, ds_id):
    resolve_design_system(root, ds_id)
    with hold(root, ["ds-" + ds_id], exclusive=True), ExitStack() as stack:
        row, target = resolve_design_system(root, ds_id)
        _publication_lock(root, row, target, stack)
        paths = _ds_paths(root, ds_id, target)
        _delete_many(root, paths)
    return [ds_id] + ([ds_id + "/claude"] if len(paths) > 1 else [])


def delete_claude_version(root, ds_id):
    resolve_design_system(root, ds_id)
    with hold(root, ["ds-" + ds_id], exclusive=True):
        version = safe_path(root, "design-system/claude/" + ds_id)
        if not version.is_dir():
            raise FileNotFoundError("Versão do Claude não encontrada.")
        _delete_directory(root, version)
    return [ds_id + "/claude"]
