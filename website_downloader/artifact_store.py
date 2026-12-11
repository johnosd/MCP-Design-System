"""Owned staging and exclusive publication; no operation deletes pre-existing captures."""
import json
import os
import re
import shutil
import tempfile
import uuid
from pathlib import Path
from urllib.parse import urlsplit

def confined(root, relative):
    root = Path(root).resolve()
    relative = Path(relative)
    if relative.is_absolute():
        raise ValueError("Caminho absoluto não permitido.")
    result = (root / relative).resolve()
    if not result.is_relative_to(root):
        raise ValueError("Caminho fora da captura.")
    return result

def site_name(url, mode="desktop"):
    parsed = urlsplit(url)
    name = re.sub(r"[^a-zA-Z0-9.-]", "_", parsed.netloc.replace("www.", ""))
    if parsed.path and parsed.path != "/":
        name += "_" + re.sub(r"[^a-zA-Z0-9]", "_", parsed.path.strip("/"))[:30]
    name = name.strip(". ")[:100] or "site"
    if name.split(".")[0].upper() in {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}:
        name = "site-" + name
    return name + ("-mobile" if mode == "mobile" else "-both" if mode == "both" else "")

def atomic_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + "." + uuid.uuid4().hex + ".tmp")
    try:
        with temporary.open("x", encoding="utf-8") as output:
            json.dump(value, output, ensure_ascii=False, indent=2, allow_nan=False)
            output.write("\n")
            output.flush()
            os.fsync(output.fileno())
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)

class ArtifactStore:
    def __init__(self, sites_dir, capture_id=None, cache_dir=None):
        self.sites = Path(sites_dir).resolve()
        self.capture_id = capture_id or str(uuid.uuid4())
        if str(uuid.UUID(self.capture_id)) != self.capture_id:
            raise ValueError("capture_id inválido.")
        self.cache = Path(cache_dir).resolve() if cache_dir else self.sites.parent / ".cache" / "website-downloader"
        self.sites.mkdir(parents=True, exist_ok=True)
        self.cache.mkdir(parents=True, exist_ok=True)
        self._temporary = tempfile.TemporaryDirectory(prefix="capture-" + self.capture_id + "-", dir=self.cache)
        self.staging = Path(self._temporary.name) / "site"
        self.staging.mkdir()
        self.destination = None

    def write(self, relative, body):
        path = confined(self.staging, relative)
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(body, bytes):
            path.write_bytes(body)
        else:
            path.write_text(body, encoding="utf-8")
        return path

    def diagnostic(self, report):
        target = confined(self.cache, Path("reports") / self.capture_id / "capture-report.json")
        atomic_json(target, report)
        return target

    def write_file(self,relative,source):
        """Stream a captured immutable body into owned staging, without retaining it in RAM."""
        path=confined(self.staging,relative);path.parent.mkdir(parents=True,exist_ok=True)
        with Path(source).open('rb') as incoming,path.open('wb') as outgoing:
            shutil.copyfileobj(incoming,outgoing,1024*1024)
        return path

    def publish(self, name, report):
        # mkdir is the reservation. Never reuse a directory that already existed.
        for number in range(1, 100000):
            target = self.sites / (name if number == 1 else f"{name}-{number}")
            try:
                target.mkdir()
            except FileExistsError:
                continue
            self.destination = target
            break
        else:
            raise RuntimeError("Não foi possível reservar o destino.")
        try:
            (target / ".publishing").write_text(self.capture_id, encoding="ascii")
            for child in self.staging.iterdir():
                if child.name != "capture-report.json":
                    shutil.move(str(child), str(target / child.name))
            atomic_json(target / "capture-report.json", report)
            (target / ".publishing").unlink()
            return target
        except Exception:
            # This exact path was created above, belongs to this run, and is confined.
            if target.parent.resolve() != self.sites:
                raise RuntimeError("Destino fora de sites.")
            shutil.rmtree(target)
            self.destination = None
            raise

    def close(self):
        self._temporary.cleanup()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
