"""A separate, validated Claude version; the original library stays read-only."""
import json
import os
import shutil
import threading
import uuid
from contextlib import ExitStack
from datetime import datetime, timezone
from pathlib import Path
from time import monotonic

from ..artifact_store import atomic_json
from ..busy import BusyError, hold
from ..design_system.source import safe_path
from .. import dirswap, library
from ..settings import load_settings
from . import bundle, runtime
from .cli import ClaudeCli, build_command, local_model, validate_model
from .live import collect_live_reference
from .validate import validate

_single_job = threading.Lock()


class ClaudeBusyError(BusyError):
    pass


def reserve(root, ds_id):
    row, catalog = library.resolve_design_system(root, ds_id)
    if not row["source_item_id"]:
        raise ValueError("source_required: o design system precisa de uma captura de origem.")
    stack = ExitStack()
    try:
        if not _single_job.acquire(blocking=False):
            raise ClaudeBusyError("Já há uma geração do Claude em andamento.")
        stack.callback(_single_job.release)
        stack.enter_context(hold(root, ["site-" + row["source_item_id"]]))
        try:
            stack.enter_context(hold(root, ["ds-" + ds_id, "claude-global"], exclusive=True))
        except BusyError:
            if library._busy(root, 'claude-global'):
                raise ClaudeBusyError("Já há uma geração do Claude em andamento.")
            raise
        site = library.resolve_site(root, row["source_item_id"])
        return stack, row, catalog, site
    except BaseException:
        stack.close()
        raise


def generate_claude_version(root, ds_id, *, cli=None, live=None, log=None, cancel=None,
                            model=None, timeout_seconds=1200):
    """Return {"status": "complete"|"error"|"cancelled", "reason": str|None, "generation_id": str}.

    cli: .executable, .status(), .run(command, *, cwd, prompt, env, timeout, cancel, on_event) -> result event.
    live: callable(url, out_dir, timeout) -> {"status": "collected"|"unavailable", "reason": str|None}.
    """
    lease, row, catalog, site = reserve(root, ds_id)
    with lease:
        return _generate(root, ds_id, row, catalog, site, cli=cli, live=live, log=log, cancel=cancel,
                         model=model, timeout_seconds=timeout_seconds)


def _generate(root, ds_id, row, catalog, site, *, cli=None, live=None, log=None, cancel=None,
              model=None, timeout_seconds=1200, generation_id=None):
    root = Path(root).absolute()
    cli = cli or ClaudeCli()
    live = live or collect_live_reference
    log = log or (lambda _: None)
    cancel = cancel or threading.Event()
    generation_id = generation_id or str(uuid.uuid4())
    if str(uuid.UUID(generation_id)) != generation_id:
        raise ValueError("Identificador da geração inválido.")
    job = safe_path(root, ".cache/claude-design/" + generation_id)
    result = {"status": "error", "reason": None, "generation_id": generation_id}
    def finish(**values):
        result.update(values)
        return result
    events = []
    deadline = monotonic() + timeout_seconds
    try:
        status = cli.status()
        if not status["available"]:
            return finish(reason=status["reason"])
        if cancel.is_set():
            return finish(status="cancelled", reason="Geração cancelada.")
        model = validate_model(model if model is not None else load_settings(root)["claude"]["model"] or local_model())
        job.mkdir(parents=True, exist_ok=False)
        output, inputs = job / "output", job / "input"
        output.mkdir()
        log("Preparando cópias limitadas do catálogo e da captura.")
        references = bundle.build(site, catalog, inputs)
        settings = load_settings(root)["claude"]
        live_info = {"status": "disabled", "reason": None}
        live_folder = inputs / "live"
        live_folder.mkdir()
        if settings["live_reference"] and row["origin_url"] and not cancel.is_set():
            log("Coletando referência ao vivo e interações seguras (até 90s).")
            try:
                live_info = live(row["origin_url"], live_folder, max(.1, min(90, deadline - monotonic())))
            except Exception as error:
                live_info = {"status": "unavailable", "reason": str(error)[:400]}
        if not (live_folder / "index.md").exists():
            bundle.write_text(live_folder / "index.md", "# Referência ao vivo\n\n" + json.dumps(live_info, ensure_ascii=False), 10000)
        if cancel.is_set():
            return finish(status="cancelled", reason="Geração cancelada antes do envio ao Claude.")
        remaining = deadline - monotonic()
        if remaining <= 0:
            return finish(reason="Prazo atingido antes de iniciar o Claude.")
        command = build_command(cli.executable, model)
        env = {key: value for key, value in os.environ.items()
               if key.upper() not in {"ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"}}
        prompt = Path(__file__).with_name("prompt.md").read_text(encoding="utf-8")
        def event(data):
            if data.get('type') == 'system' and data.get('subtype') == 'init':
                allowed = {'Read', 'Write', 'Edit', 'Glob', 'Grep'}
                if any(tool not in allowed for tool in data.get('tools', [])):
                    raise ValueError('O Claude iniciou com ferramentas fora do conjunto permitido; execução interrompida.')
                log('Claude conectado; gerando o catálogo.')
            if data.get("type") == "assistant":
                for part in data.get("message", {}).get("content", []):
                    if not isinstance(part, dict) or part.get("type") != "tool_use":
                        continue
                    tool = part.get("name", "")
                    filename = Path(str(part.get("input", {}).get("file_path", "referência"))).name[:100]
                    message = ("Lendo " if tool == "Read" else "Escrevendo " if tool in {"Write", "Edit"} else "Consultando ") + filename
                    log(message)
                    events.append(message)
            if data.get("type") == "result" and data.get("permission_denials"):
                log("O isolamento recusou uma ou mais ações do Claude.")
        log("Claude executando com ferramentas de arquivo confinadas ao job.")
        response = cli.run(command, cwd=job, prompt=prompt, env=env, timeout=remaining, cancel=cancel, on_event=event)
        if cancel.is_set() or response.get("subtype") == "cancelled":
            return finish(status="cancelled", reason="Geração cancelada; versão anterior preservada.")
        if response.get("is_error") or response.get("subtype") != "success":
            return finish(reason=str(response.get("result") or response.get("subtype") or "Falha no Claude.")[:2000])
        assets = inputs / "assets"
        destination = safe_path(output, "assets")
        destination.mkdir(exist_ok=True)
        for path in assets.iterdir():
            shutil.copyfile(path, safe_path(destination, path.name))
        if cancel.is_set():
            return finish(status="cancelled", reason="Geração cancelada.")
        remaining = deadline - monotonic()
        if remaining <= 0:
            return finish(reason="Prazo atingido antes da validação.")
        log("Validando HTML/CSS offline em 1440 e 390 px.")
        verified = validate(output, families=references["families"], timeout=min(60, remaining))
        runtime.inject(output / "design-system.html")
        source_report = library.read_header(safe_path(catalog, "generation-report.json"))
        site_report = library.read_header(safe_path(site, "capture-report.json"))
        changes = (output / "changes.md").read_text(encoding="utf-8")
        metadata = {"version": 1, "generation_id": generation_id, "source_generation_id": source_report.get("generation_id"),
                    "capture_id": site_report.get("capture_id"), "model": model,
                    "created_at": datetime.now(timezone.utc).isoformat(), "live_reference": live_info,
                    "summary": changes.strip().split("\n\n")[0][:600], "warnings": verified["warnings"]}
        atomic_json(output / "claude.json", metadata)
        if cancel.is_set():
            return finish(status="cancelled", reason="Geração cancelada antes da publicação.")
        if monotonic() >= deadline:
            return finish(reason="Prazo atingido antes da publicação; versão anterior preservada.")
        log("Publicando a versão separada do Claude.")
        dirswap.swap(output, safe_path(root, "design-system/claude/" + ds_id), work=root / ".cache/library/swap")
        return finish(status="complete", reason=None, warnings=verified["warnings"], live_reference=live_info,
                    open_url=f"/library-files/claude/{ds_id}/design-system.html", changes_url=f"/library-files/claude/{ds_id}/changes.md",
                    usage={key: response[key] for key in ("total_cost_usd", "duration_ms", "usage") if key in response})
    except Exception as error:
        result["reason"] = str(error)[:2000]
        log("Versão não publicada: " + result["reason"])
        return result
    finally:
        # Only this generated job is removed. Logs contain stage names, not source content.
        if job.exists():
            if result["status"] == "error":
                logs = safe_path(root, ".cache/claude-design/logs")
                logs.mkdir(parents=True, exist_ok=True)
                bundle.write_text(logs / (generation_id + ".log"), "\n".join(events[-1000:]) + "\n" + str(result.get("reason") or ""), 65536)
            try:
                dirswap._remove(job)
            except OSError:
                log("Não foi possível limpar todos os arquivos temporários deste job.")
