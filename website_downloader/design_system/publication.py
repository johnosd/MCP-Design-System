"""Single-result publication with OS exclusion, restricted ownership and crash recovery."""
import hashlib
import json
import os
import shutil
import uuid
from contextlib import contextmanager
from pathlib import Path
from .api import site_directory
from .source import safe_path
from ..artifact_store import atomic_json

MANIFEST=".design-system-manifest.json"
FIXED={"design-system.html","tokens.css","tokens.json","generation-report.json"}
# Feature 005 artifacts: owned and replaced like the fixed ones, but never required.
OPTIONAL={"tokens-inventory.json","catalog-model.json","evidence.html","ds-llm/layer.json"}


class SiteBusyError(RuntimeError):
    pass


def retrying_replace(source,destination,*,attempts=8,delay=0.25,sleep=None):
    """os.replace that waits out transient WinError 5/32.

    Antivirus and indexers briefly hold freshly written trees open on Windows; the
    rename is atomic and unchanged, so retrying it cannot corrupt the destination.
    """
    import time
    sleep=sleep or time.sleep
    for attempt in range(attempts):
        try:return os.replace(source,destination)
        except PermissionError:
            if attempt==attempts-1:raise
            sleep(delay*(attempt+1))


def owned(name):
    p=Path(name)
    if not name or p.is_absolute() or ".." in p.parts or ":" in name or "\\" in name:
        raise ValueError("Artefato gerado inválido.")
    if name not in FIXED|OPTIONAL and (not p.parts or p.parts[0] not in ("ds-assets","ds-components")):
        raise ValueError("Ownership fora do conjunto gerado.")
    return name


def digest(path):
    value=hashlib.sha256()
    with Path(path).open("rb") as stream:
        while block:=stream.read(1024*1024):value.update(block)
    return value.hexdigest()


def inventory(root):
    if not Path(root).exists():return {}
    result={}
    for directory,dirs,files in os.walk(root,followlinks=False):
        for name in dirs:
            safe_path(root,(Path(directory)/name).relative_to(root))
        for name in files:
            path=safe_path(root,(Path(directory)/name).relative_to(root),must_exist=True)
            result[path.relative_to(root).as_posix()]=digest(path)
    return result


def remove_owned_tree(root, target):
    root=Path(root).absolute()
    target=Path(target).absolute()
    if target==root or not target.is_relative_to(root):raise ValueError("Limpeza fora da transação.")
    safe_path(root,target.relative_to(root))
    if target.exists():shutil.rmtree(target)


class DesignSystemPublisher:
    def __init__(self, output_root, cache_dir, *, replace=None, max_output_bytes=512*1024*1024):
        self.output_root=Path(output_root).absolute()
        self.cache_dir=Path(cache_dir).absolute()
        self.replace=replace or retrying_replace
        self.max_output_bytes=max_output_bytes
        safe_path(self.output_root,".");safe_path(self.cache_dir,".")
        if self.output_root==self.cache_dir or self.output_root.is_relative_to(self.cache_dir) or self.cache_dir.is_relative_to(self.output_root):
            raise ValueError("Cache e saída devem ser raízes separadas.")
        self.output_root.mkdir(parents=True,exist_ok=True)
        self.cache_dir.mkdir(parents=True,exist_ok=True)
        if self.output_root.stat().st_dev!=self.cache_dir.stat().st_dev:raise ValueError("Cache e saída devem estar no mesmo volume.")

    @contextmanager
    def transaction(self,site_key):
        sid=site_directory(site_key)
        lockdir=safe_path(self.cache_dir,"locks");lockdir.mkdir(exist_ok=True)
        path=safe_path(self.cache_dir,"locks/"+sid+".lock")
        with path.open("a+b") as stream:
            stream.seek(0,2)
            if stream.tell()==0:stream.write(b"0");stream.flush()
            stream.seek(0)
            try:
                if os.name=="nt":
                    import msvcrt
                    msvcrt.locking(stream.fileno(),msvcrt.LK_NBLCK,1)
                else:
                    import fcntl
                    fcntl.flock(stream.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
            except OSError as error:raise SiteBusyError("Já há geração ou recuperação deste site.") from error
            try:
                self._recover(site_key)
                yield PublicationTransaction(self,site_key)
            finally:
                stream.seek(0)
                if os.name=="nt":
                    import msvcrt
                    msvcrt.locking(stream.fileno(),msvcrt.LK_UNLCK,1)
                else:
                    import fcntl
                    fcntl.flock(stream.fileno(),fcntl.LOCK_UN)

    def recover(self,site_key):
        with self.transaction(site_key):pass

    def _journal_path(self,site_key):
        folder=safe_path(self.cache_dir,"journals");folder.mkdir(exist_ok=True)
        return safe_path(self.cache_dir,"journals/"+site_directory(site_key)+".json")

    def _recover(self,site_key):
        journal_path=self._journal_path(site_key)
        if not journal_path.exists():return
        data=json.loads(journal_path.read_text(encoding="utf-8"))
        txid=data["transaction_id"]
        if str(uuid.UUID(txid))!=txid or data["site_key"]!=site_key:raise ValueError("Journal inválido.")
        work=safe_path(self.cache_dir,"work/"+txid)
        target=safe_path(self.output_root,site_directory(site_key))
        backup=safe_path(work,"backup")
        owner=json.loads(safe_path(work,"owner.json",must_exist=True).read_text(encoding="utf-8"))
        if owner!={"site_key":site_key,"transaction_id":txid}:raise ValueError("Propriedade da transação inválida.")
        if target.exists():
            manifest=safe_path(target,MANIFEST)
            current=json.loads(manifest.read_text(encoding="utf-8")) if manifest.is_file() else {}
            if backup.exists() and current.get("transaction_id")!=txid:
                raise RuntimeError("Conflito de recuperação: destino foi alterado externamente.")
        elif backup.exists():
            os.replace(backup,target)
        elif data.get("had_target"):
            raise RuntimeError("Backup necessário à recuperação não foi encontrado.")
        remove_owned_tree(self.cache_dir,work)
        journal_path.unlink(missing_ok=True)


class PublicationTransaction:
    def __init__(self,publisher,site_key):
        self.publisher=publisher
        self.site_key=site_key

    def publish(self,package_dir,*,generated_files):
        p=self.publisher
        package=Path(package_dir).absolute()
        names=sorted(set(owned(str(v)) for v in generated_files))
        if not FIXED.issubset(names):raise ValueError("Pacote gerado incompleto.")
        for name in names:safe_path(package,name,must_exist=True)
        target=safe_path(p.output_root,site_directory(self.site_key))
        if target==package or package.is_relative_to(target) or target.is_relative_to(package):
            raise ValueError("Pacote e destino sobrepostos.")
        before=inventory(target)
        previous={}
        if target.exists() and safe_path(target,MANIFEST).exists():
            previous=json.loads(safe_path(target,MANIFEST).read_text(encoding="utf-8"))
            if previous.get("site_key")!=self.site_key:raise ValueError("Identidade do manifesto divergente.")
        oldfiles=set(owned(v) for v in previous.get("files",{}))
        txid=str(uuid.uuid4())
        work=safe_path(p.cache_dir,"work/"+txid);work.mkdir(parents=True)
        atomic_json(work/"owner.json",{"site_key":self.site_key,"transaction_id":txid})
        candidate=work/"candidate";candidate.mkdir()
        backup=work/"backup"
        journal=p._journal_path(self.site_key)
        try:
            total=0
            if target.exists():
                for directory,dirs,files in os.walk(target):
                    for name in dirs:
                        relative=(Path(directory)/name).relative_to(target)
                        safe_path(target,relative)
                        safe_path(candidate,relative).mkdir(parents=True,exist_ok=True)
                    for name in files:
                        rel=(Path(directory)/name).relative_to(target).as_posix()
                        if rel in oldfiles or rel==MANIFEST:continue
                        if rel in names and rel not in FIXED:raise ValueError("Colisão com arquivo não gerado: "+rel)
                        src=safe_path(target,rel,must_exist=True)
                        total+=src.stat().st_size
                        if total>p.max_output_bytes:raise ValueError("output_limit: arquivos preservados excedem limite.")
                        dest=safe_path(candidate,rel);dest.parent.mkdir(parents=True,exist_ok=True)
                        shutil.copy2(src,dest)
            for name in names:
                src=safe_path(package,name,must_exist=True)
                total+=src.stat().st_size
                if total>p.max_output_bytes:raise ValueError("output_limit: pacote excede limite.")
                dest=safe_path(candidate,name);dest.parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(src,dest)
            for folder in sorted({str(parent) for name in oldfiles for parent in Path(name).parents if str(parent)!="."},key=len,reverse=True):
                directory=safe_path(candidate,folder)
                if directory.is_dir() and not any(directory.iterdir()):directory.rmdir()
            manifest={"schema_version":1,"site_key":self.site_key,"transaction_id":txid,
                        "files":{name:digest(candidate/name) for name in names}}
            from .motion import artifact_roles
            roles=artifact_roles(candidate,names)
            if "design-system.html" in names:
                from .catalog import ROLE,is_authored_catalog,runtime_hash
                if is_authored_catalog((candidate/"design-system.html").read_bytes()):
                    roles["design-system.html"]={"role":ROLE,"runtime_sha256":runtime_hash()}
            if roles:manifest['artifact_roles']=roles
            atomic_json(candidate/MANIFEST,manifest)
            if before!=inventory(target):raise RuntimeError("Destino alterado durante preparação.")
            state={"schema_version":1,"site_key":self.site_key,"transaction_id":txid,"had_target":target.exists(),"phase":"prepared"}
            atomic_json(journal,state)
            if target.exists():
                p.replace(target,backup)
                state["phase"]="old_moved";atomic_json(journal,state)
            p.replace(candidate,target)
            state["phase"]="committed";atomic_json(journal,state)
        except Exception:
            if backup.exists():
                if target.exists():
                    current=json.loads(safe_path(target,MANIFEST).read_text(encoding="utf-8"))
                    if current.get("transaction_id")!=txid:raise RuntimeError("Conflito: backup conservado.")
                    os.replace(target,work/"failed")
                os.replace(backup,target)
            elif target.exists() and not before and journal.exists():
                current=json.loads(safe_path(target,MANIFEST).read_text(encoding="utf-8"))
                if current.get("transaction_id")==txid:os.replace(target,work/"failed")
            remove_owned_tree(p.cache_dir,work)
            journal.unlink(missing_ok=True)
            raise
        # BaseException deliberately leaves the journal/backup for another process.
        remove_owned_tree(p.cache_dir,work)
        journal.unlink(missing_ok=True)
        return target
