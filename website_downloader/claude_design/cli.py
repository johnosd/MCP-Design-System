"""The installed, authenticated CLI; no API key or network tool is provisioned."""
import atexit
import json
import os
import queue
import re
import shutil
import signal
import subprocess
import threading
import time
from pathlib import Path

TOOLS = "Read,Write,Edit,Glob,Grep"
_processes = set()
_process_lock = threading.Lock()


def validate_model(model):
    if not isinstance(model, str) or model.startswith('-') or (model and not re.fullmatch(r"[A-Za-z0-9._\[\]-]{1,80}", model)):
        raise ValueError("Modelo do Claude inválido.")
    return model


def local_model():
    try:
        path = Path.home() / ".claude/settings.json"
        if path.stat().st_size > 65536:
            return ""
        return validate_model(json.loads(path.read_text(encoding="utf-8")).get("model", ""))
    except (OSError, ValueError, TypeError, AttributeError):
        return ""


def build_command(executable, model=""):
    model = validate_model(model)
    command = [executable, "-p", "--safe-mode", "--restricted", "--strict-mcp-config",
               "--no-session-persistence", "--permission-mode", "dontAsk", "--tools", TOOLS,
               "--allowedTools", TOOLS, "--output-format", "stream-json", "--verbose"]
    return command + (["--model", model] if model else [])


def stop_process(process):
    if process.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"], stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW, timeout=10)
    else:
        try:
            os.killpg(process.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=5)


@atexit.register
def _stop_remaining():
    with _process_lock:
        processes = list(_processes)
    for process in processes:
        try:
            stop_process(process)
        except OSError:
            pass


class ClaudeCli:
    def __init__(self, executable=None):
        self.executable = executable or shutil.which("claude")

    def status(self):
        result = {"available": False, "reason": "Claude Code não instalado.", "version": None}
        if not self.executable:
            return result
        kwargs = {"capture_output": True, "text": True, "encoding": "utf-8", "errors": "replace", "timeout": 15}
        if os.name == "nt":
            kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW
        try:
            version = subprocess.run([self.executable, "--version"], **kwargs)
            match = re.search(r"(\d+)\.(\d+)\.(\d+)", version.stdout)
            if not match or tuple(map(int, match.groups())) < (2, 1, 248):
                result["reason"] = "Atualize o Claude Code para 2.1.248 ou mais recente."
                return result
            result["version"] = match.group(0)
            auth = subprocess.run([self.executable, "auth", "status", "--json"], **kwargs)
            if auth.returncode != 0 or json.loads(auth.stdout).get("loggedIn") is not True:
                result["reason"] = "Entre no Claude Code local antes de gerar uma versão."
                return result
            result.update(available=True, reason=None)
        except (OSError, ValueError, subprocess.TimeoutExpired):
            result["reason"] = "Não foi possível consultar o Claude Code local."
        return result

    def run(self, command, *, cwd, prompt, env, timeout, cancel, on_event):
        kwargs = {"cwd": cwd, "env": env, "stdin": subprocess.PIPE, "stdout": subprocess.PIPE,
                  "stderr": subprocess.STDOUT, "text": True, "encoding": "utf-8", "errors": "replace"}
        if os.name == "nt":
            kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW
        else:
            kwargs["start_new_session"] = True
        process = subprocess.Popen(command, **kwargs)
        with _process_lock:
            _processes.add(process)
        lines = queue.Queue()
        def read():
            try:
                for line in process.stdout:
                    lines.put(line)
            finally:
                lines.put(None)
        reader = threading.Thread(target=read, daemon=True)
        result = {"type": "result", "is_error": True, "subtype": "error_during_execution", "result": "Claude encerrou sem resultado."}
        deadline = time.monotonic() + timeout
        try:
            reader.start()
            process.stdin.write(prompt)
            process.stdin.close()
            while True:
                if cancel is not None and cancel.is_set():
                    stop_process(process)
                    return dict(result, subtype="cancelled", result="Geração cancelada.")
                if time.monotonic() >= deadline:
                    stop_process(process)
                    return dict(result, subtype="timeout", result="Prazo da geração atingido.")
                try:
                    line = lines.get(timeout=.1)
                except queue.Empty:
                    if process.poll() is not None and not reader.is_alive():
                        break
                    continue
                if line is None:
                    break
                try:
                    event = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(event, dict):
                    continue
                on_event(event)  # unknown event types are harmless to the caller
                if event.get("type") == "result":
                    result = event
            process.wait(timeout=max(1, deadline - time.monotonic()))
            if process.returncode and not result.get("is_error"):
                result = dict(result, is_error=True, subtype="error_during_execution")
            return result
        finally:
            try:
                stop_process(process)
            finally:
                if reader.ident is not None:
                    reader.join(timeout=2)
                process.stdout.close()
                if not process.stdin.closed:
                    process.stdin.close()
                with _process_lock:
                    _processes.discard(process)
