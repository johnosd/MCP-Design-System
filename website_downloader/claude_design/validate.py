"""Reject active/remote output, then inspect actual offline layout without JS."""
import functools
import os
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from time import monotonic
from urllib.parse import unquote, urlsplit

from bs4 import BeautifulSoup
import tinycss2
from playwright.sync_api import sync_playwright

from ..design_system.identity import composite, contrast_ratio, parse_colour
from ..design_system.source import safe_path
from ..validation import QuietHandler

EXTENSIONS = {".html", ".css", ".md", ".json", ".woff2", ".woff", ".ttf", ".otf", ".png", ".jpg", ".jpeg", ".webp", ".gif", ".avif", ".svg"}
SECTIONS = ("foundations", "components", "example")


def _reference(value, source, root):
    value = str(value).strip()
    if not value or value.startswith("#"):
        return
    if any(ord(character) < 32 for character in value) or "\\" in value:
        raise ValueError("URL de recurso inválida.")
    parsed = urlsplit(value)
    if parsed.scheme or parsed.netloc or value.startswith("//") or value.startswith("/"):
        raise ValueError("O catálogo contém uma URL externa ou absoluta: " + value[:120])
    resolved = (source.parent / unquote(parsed.path)).resolve()
    if not resolved.is_relative_to(root):
        raise ValueError("Recurso fora da saída.")
    path = safe_path(root, resolved.relative_to(root), must_exist=True)
    if not path.is_file():
        raise ValueError("Recurso local ausente: " + value[:120])


def _css(text, source, root, *, inline=False):
    def walk(tokens):
        for token in tokens:
            if token.type == "error":
                raise ValueError("CSS inválido: " + token.message)
            if token.type == "url":
                _reference(token.value, source, root)
            if token.type == "function" and token.lower_name == "url":
                args = [arg for arg in token.arguments if arg.type not in {"whitespace", "comment"}]
                value = args[0].value if len(args) == 1 and args[0].type == "string" else tinycss2.serialize(token.arguments).strip()
                _reference(value, source, root)
            if getattr(token, "lower_at_keyword", "") == "import":
                for part in token.prelude:
                    if part.type == "string":
                        _reference(part.value, source, root)
                        break
            for key in ("prelude", "content", "arguments", "value"):
                nested = getattr(token, key, None)
                if isinstance(nested, (list, tuple)) and nested:
                    walk(nested)
    parser = tinycss2.parse_declaration_list if inline else tinycss2.parse_stylesheet
    walk(parser(text, skip_comments=True, skip_whitespace=True))


def _markup(path, root):
    soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
    for tag in soup.find_all(True):
        if tag.name.lower() in {"script", "iframe", "object", "embed", "base"}:
            raise ValueError("Elemento ativo não permitido: " + tag.name)
        if tag.name == "meta" and str(tag.get("http-equiv", "")).lower() == "refresh":
            raise ValueError("Redirecionamento meta refresh não permitido.")
        for key, value in tag.attrs.items():
            if key.lower().startswith("on") or key.lower() == "srcdoc":
                raise ValueError("Atributo ativo não permitido: " + key)
            if key.lower() in {"href", "src", "poster", "action", "formaction", "xlink:href", "data"}:
                _reference(value, path, root)
            elif key.lower() == "srcset":
                for candidate in str(value).split(","):
                    if candidate.strip():
                        _reference(candidate.strip().split()[0], path, root)
            elif key.lower() == "style":
                _css(str(value), path, root, inline=True)
        if tag.name == "style":
            _css(tag.get_text(), path, root)
    return soup


def validate(output, *, families=(), timeout=60):
    root = Path(output).absolute()
    safe_path(root, ".")
    total = 0
    for directory, dirs, files in os.walk(root, followlinks=False):
        for name in dirs:
            safe_path(root, (Path(directory) / name).relative_to(root))
        for name in files:
            path = safe_path(root, (Path(directory) / name).relative_to(root), must_exist=True)
            if path.suffix.lower() not in EXTENSIONS:
                raise ValueError("Extensão de saída não permitida: " + path.suffix)
            total += path.stat().st_size
            if total > 64 * 1024 * 1024:
                raise ValueError("A saída excede 64 MiB.")
            if path.suffix.lower() in {".html", ".svg"}:
                _markup(path, root)
            elif path.suffix.lower() == ".css":
                _css(path.read_text(encoding="utf-8"), path, root)
    main = safe_path(root, "design-system.html", must_exist=True)
    safe_path(root, "tokens.css", must_exist=True)
    changes = safe_path(root, "changes.md", must_exist=True)
    if main.stat().st_size > 5 * 1024 * 1024 or not changes.read_text(encoding="utf-8").strip():
        raise ValueError("HTML excede 5 MiB ou o resumo das mudanças está vazio.")
    soup = _markup(main, root)
    for section in SECTIONS:
        element = soup.find(attrs={"data-section": section})
        if element is None or not element.get_text(" ", strip=True):
            raise ValueError("Seção obrigatória ausente ou vazia: " + section)
    warnings = []
    components = soup.find(attrs={"data-section": "components"}).get_text(" ", strip=True).casefold()
    for family in families:
        names = [str(family.get(key, "")).casefold() for key in ("label", "id") if family.get(key)]
        if names and not any(name in components for name in names):
            warnings.append({"code": "missing_family", "message": "Família de origem não citada: " + str(family.get("label", family.get("id")))})
    deadline = monotonic() + timeout
    server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=str(root)))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    origin = f"http://127.0.0.1:{server.server_port}"
    blocked, missing, measurements = [], [], []
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            try:
                context = browser.new_context(java_script_enabled=False, service_workers="block")
                def guard(route):
                    if route.request.url.startswith(origin + "/"):
                        route.continue_()
                    else:
                        blocked.append(route.request.url)
                        route.abort()
                context.route("**/*", guard)
                page = context.new_page()
                page.on("response", lambda response: missing.append(response.url) if response.status >= 400 else None)
                for width in (1440, 390):
                    if monotonic() >= deadline:
                        raise ValueError("Prazo da validação offline atingido.")
                    page.set_viewport_size({"width": width, "height": 1000})
                    page.goto(origin + "/design-system.html", wait_until="networkidle", timeout=max(1, min(15000, (deadline - monotonic()) * 1000)))
                    if not page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"):
                        raise ValueError(f"Rolagem horizontal da página em {width}px.")
                    for section in SECTIONS:
                        locator = page.locator(f'[data-section="{section}"]').first
                        if not locator.is_visible() or not locator.inner_text().strip():
                            raise ValueError("Seção sem texto visível: " + section)
                    if width == 1440:
                        measurements = page.evaluate("""() => [...document.querySelectorAll('body *')].filter(e =>
                          [...e.childNodes].some(n=>n.nodeType===Node.TEXT_NODE&&n.textContent.trim())&&e.getClientRects().length&&getComputedStyle(e).visibility==='visible')
                          .map(e=>{const s=getComputedStyle(e),backgrounds=[];for(let p=e;p;p=p.parentElement)backgrounds.push(getComputedStyle(p).backgroundColor);
                            return {text:e.textContent.trim().slice(0,100),color:s.color,backgrounds,size:parseFloat(s.fontSize),weight:parseInt(s.fontWeight)||400};})""")
                if blocked or missing:
                    raise ValueError("A saída tentou rede externa ou contém recursos ausentes.")
            finally:
                browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
    low = []
    for row in measurements:
        foreground = parse_colour(row["color"])
        background = (1, 1, 1, 1)
        for value in reversed(row["backgrounds"]):
            parsed = parse_colour(value)
            if parsed:
                background = composite(parsed, background)
        if foreground is None:
            continue
        ratio = contrast_ratio(foreground, background)
        minimum = 3 if row["size"] >= 24 or (row["size"] >= 18.66 and row["weight"] >= 700) else 4.5
        if ratio + .01 < minimum:
            low.append({"code": "low_contrast", "message": f"Contraste {ratio:.2f}:1 (mínimo {minimum}:1): {row['text']}"})
    warnings.extend(low[:200])
    if len(low) > 200:
        warnings.append({"code": "low_contrast", "message": f"{len(low)-200} outros textos com contraste insuficiente."})
    return {"warnings": warnings, "bytes": total, "viewports": [1440, 390]}
