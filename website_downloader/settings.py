"""Validated local defaults; capture and generation dataclasses own the rules."""
import json
import re
from dataclasses import asdict
from pathlib import Path

from .artifact_store import atomic_json
from .busy import hold
from .capture import CaptureOptions
from .design_system.api import GenerationOptions
from .design_system.source import safe_path


def defaults():
    capture = asdict(CaptureOptions("https://example.invalid"))
    capture.pop("url")
    generation = asdict(GenerationOptions(Path(".")))
    for key in ("source_dir", "site_url"):
        generation.pop(key)
    return {"version": 1, "capture": capture, "generation": generation,
            "claude": {"model": "", "timeout_minutes": 20, "consented": False, "live_reference": True}}


def _merge(current, changes):
    if not isinstance(changes, dict) or set(changes) - set(current):
        raise ValueError("Objeto de configurações inválido ou chave desconhecida.")
    merged = {key: dict(value) if isinstance(value, dict) else value for key, value in current.items()}
    for section, values in changes.items():
        if section == "version":
            if type(values) is not int or values != 1:
                raise ValueError("Versão de configurações inválida.")
        elif not isinstance(values, dict) or set(values) - set(current[section]):
            raise ValueError("Seção ou opção desconhecida: " + section)
        else:
            merged[section].update(values)
    CaptureOptions("https://example.invalid", **merged["capture"])
    GenerationOptions(Path("."), **merged["generation"])
    claude = merged["claude"]
    if not isinstance(claude["model"], str) or claude["model"].startswith('-') or (claude["model"] and not re.fullmatch(r"[A-Za-z0-9._\[\]-]{1,80}", claude["model"])):
        raise ValueError("Modelo do Claude inválido.")
    if type(claude["timeout_minutes"]) is not int or not 1 <= claude["timeout_minutes"] <= 120:
        raise ValueError("O prazo do Claude deve ser inteiro entre 1 e 120 minutos.")
    if any(type(claude[key]) is not bool for key in ("consented", "live_reference")):
        raise ValueError("Consentimento e referência ao vivo devem ser booleanos.")
    return merged


def load_settings(root):
    """Defaults merged with <root>/app-settings.json, plus a 'warnings' list."""
    path = safe_path(root, "app-settings.json")
    result = defaults()
    warnings = []
    try:
        result = _merge(result, json.loads(path.read_text(encoding="utf-8")))
    except FileNotFoundError:
        pass
    except (OSError, ValueError, TypeError):
        warnings.append("Não foi possível ler as configurações salvas. Usando os padrões; o arquivo foi preservado.")
    return dict(result, warnings=warnings)


def save_settings(root, changes):
    """Validate partial sections with CaptureOptions/GenerationOptions and persist atomically."""
    with hold(root, ["settings"], exclusive=True):
        current = load_settings(root)
        current.pop("warnings")
        result = _merge(current, changes)
        atomic_json(safe_path(root, "app-settings.json"), result)
    return dict(result, warnings=[])


def reset_settings(root):
    with hold(root, ["settings"], exclusive=True):
        safe_path(root, "app-settings.json").unlink(missing_ok=True)
    return dict(defaults(), warnings=[])
