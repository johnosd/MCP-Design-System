"""Catalog HTML as a pure function of the model (logic/derivation-and-quality.md §4)."""
import base64
import hashlib
import html as htmllib
import re
from pathlib import Path

from .identity import contrast_ratio, parse_colour, to_css
from .images import blank_image  # re-exported: tests and callers use it from here
from .lean_tokens import to_px
from .model import canonical_json, write_model

CSS = Path(__file__).with_name("catalog.css").read_text(encoding="utf-8")
RUNTIME = Path(__file__).with_name("catalog_runtime.js").read_text(encoding="utf-8")
ROLE = "catalog-v5"


def runtime_text():
    return RUNTIME


def runtime_hash():
    return hashlib.sha256(RUNTIME.encode("utf-8")).hexdigest()


def catalog_csp(*, sandbox=True, local=False):
    """Policy of a catalog with the authored runtime: the only script allowed is the one with this hash.

    `local` is the <meta> variant for files opened from disk, where 'self' does not name the folder.
    """
    token = base64.b64encode(bytes.fromhex(runtime_hash())).decode()
    where = " file:" if local else ""
    return (("sandbox allow-scripts; " if sandbox else "") + "default-src 'none'; script-src 'sha256-" + token + "'; style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data:" + where + "; font-src 'self' data:" + where + "; frame-src 'self'" + where
            + "; connect-src 'none'; object-src 'none'; form-action 'none'; base-uri 'none'")


def is_authored_catalog(body):
    """Exactly one active script, the authored runtime, and no inline handler anywhere."""
    from bs4 import BeautifulSoup
    try:
        soup = BeautifulSoup(body.decode("utf-8") if isinstance(body, bytes) else body, "html.parser")
    except (UnicodeError, ValueError):
        return False
    active = [s for s in soup.find_all("script") if s.get("type") != "application/json"]
    if len(active) != 1 or active[0].get("data-ds-runtime") != ROLE or active[0].get("src") or active[0].get_text().replace("\r\n", "\n") != RUNTIME:
        return False
    return not any(attr.lower().startswith("on") for node in soup.find_all(True) for attr in node.attrs) and not soup.select("form[action]")
STATE_LABELS = {"default": "Padrão", "hover": "Hover", "active": "Ativo", "focus": "Foco", "disabled": "Desabilitado"}
ORIGIN_LABELS = {"extracted": "Extraído", "derived": "Derivado", "llm": "LLM"}
NAV = (("typography", "Tipografia"), ("colors", "Cores"), ("components", "Componentes"), ("layout", "Layout"), ("icons", "Ícones e marca"),
       ("motion", "Movimento"), ("files", "Arquivos"))
esc = lambda value: htmllib.escape(str(value), quote=True)


def scrim(package, image, background, text):
    """Veil colour for the hero: strong enough that text keeps contrast on the brightest part of the photo."""
    bg, fg = parse_colour(background), parse_colour(text)
    try:
        from PIL import Image
        with Image.open(Path(package) / image) as picture:
            small = picture.convert("RGB")
            small = small.crop((0, 0, int(small.width * .6), small.height))
            small.thumbnail((64, 64))
            pixels = sorted(zip(*[iter(small.tobytes())] * 3), key=sum)
        worst = pixels[int(len(pixels) * .95)] if sum(fg[:3]) > sum(bg[:3]) else pixels[int(len(pixels) * .05)]
    except Exception:
        worst = (128, 128, 128)
    for alpha in range(50, 100, 5):
        a = alpha / 100
        blended = tuple((worst[i] / 255) * (1 - a) + bg[i] * a for i in range(3))
        if contrast_ratio(fg, (*blended, 1.0)) >= 4.5:
            return "rgba(" + ", ".join(str(round(c * 255)) for c in bg[:3]) + ", " + str(a) + ")"
    return "rgb(" + ", ".join(str(round(c * 255)) for c in bg[:3]) + ")"


def item(identifier, origin, body, classes=""):
    return ('<div class="item ' + classes + '" id="' + esc(identifier) + '" data-ds-item data-origin="' + esc(origin) + '">' + body
            + '<a class="ev" data-evidence href="evidence.html#' + esc(identifier) + '">Evidências</a></div>')


def tag(origin):
    return '<span class="tag origin ' + esc(origin) + '">' + esc(ORIGIN_LABELS.get(origin, origin)) + "</span>"


def render_typography(model):
    rows = ""
    for row in model["typography"]["scale"]:
        style = "font-size:" + row["size"] + (";font-family:" + row["family"] if row.get("family") else "") + (";font-weight:" + row["weight"] if row.get("weight") else "")
        for key, prop in (("line_height", "line-height"), ("letter_spacing", "letter-spacing"), ("transform", "text-transform")):
            if row.get(key) and row[key] not in ("normal", "none", "0px"):
                style += ";" + prop + ":" + row[key]
        meta = " / ".join(x for x in (row["size"], row["weight"], row.get("line_height") if row.get("line_height") not in (None, "normal") else "") if x)
        rows += item(row["id"], "extracted", '<div class="type-row"><div class="type-role">' + esc(row["role"]) + '</div><p class="type-sample" style="' + esc(style) + '">'
                     + esc(row["text"]) + '</p><div class="type-meta">' + esc(meta) + "</div></div>")
    if not rows:
        sizes = [s for s in model["scales"].get("text", {}).get("items", [])]
        rows = "".join('<div class="type-row"><div class="type-role">' + esc(s["token"]) + '</div><p class="type-sample" style="font-size:' + esc(s["value"])
                       + '">Amostra de texto</p><div class="type-meta">' + esc(s["value"]) + "</div></div>" for s in sizes)
    families = "".join('<li>' + esc(t["css_name"]) + " · " + esc(t["value"]) + "</li>" for t in model["typography"]["families"])
    return rows + ('<h3 class="label">Famílias</h3><ul class="scale-row">' + families + "</ul>" if families else "")


def render_palette(model):
    out = ""
    for group in model["palette"]:
        swatches = ""
        for s in group["items"]:
            note = esc(s["hex"]) + (" · contraste " + str(s["contrast"]) if s.get("contrast") else "")
            swatches += item(s["id"], s["origin"], '<figure class="swatch" style="margin:0"><i style="background:' + esc(s["value"]) + '"></i><figcaption><b>' + esc(s["label"])
                             + "</b><span>" + note + "</span><span>" + esc(s["token"]) + "</span>" + tag(s["origin"]) + "</figcaption></figure>")
        out += '<h3 class="label">' + esc(group["title"]) + '</h3><div class="swatches">' + swatches + "</div>"
    return out


def render_variant(variant):
    states = ""
    for state in variant["states"]:
        frozen = " inert" if state["name"] != "default" and not state.get("interactive") else ""  # one live sample per variant; the rest are pictures of a state
        sample = state["html"] and ('<div data-ds-sample' + frozen + '><template shadowrootmode="open"><style>' + SAMPLE_BASE + state["css"].replace("</style", "<\\/style")
                                     + "</style>" + state["html"] + "</template></div>")
        if state.get("image"):
            sample = '<img src="' + esc(state["image"]) + '" alt="' + esc(variant["label"]) + '">'
        states += ('<figure class="state" data-state="' + esc(state["name"]) + '" data-origin="' + esc(state["origin"]) + '"><div class="stage" style="background:'
                   + esc(variant["stage"]) + '">' + (sample or "") + "</div><figcaption>" + esc(state.get("label") or STATE_LABELS.get(state["name"], state["name"]))
                   + ("" if state["origin"] == "extracted" else " · " + esc(ORIGIN_LABELS[state["origin"]])) + "</figcaption></figure>")
    body = ('<article class="variant" data-variant data-origin="' + esc(variant["origin"]) + '"><header class="meta-row"><h4>' + esc(variant["label"]) + "</h4>"
            + tag(variant["origin"]) + (tag("llm") if variant["origin"] != "llm" and variant.get("llm") else "") + '</header><div class="states">' + states + "</div></article>")
    return item(variant["id"], variant["origin"], body)


from .families import SAMPLE_BASE  # noqa: E402  (defined with the sample renderer)


def render_families(model):
    out = ""
    for family in model["families"]:
        only_derived = all(v["origin"] == "derived" for v in family["variants"])
        shown = "".join(render_variant(v) for v in family["variants"])
        more = ('<details class="more"><summary>Mais ' + str(len(family["more"])) + " variantes</summary><div class='variants'>" + "".join(render_variant(v) for v in family["more"])
                + "</div></details>") if family["more"] else ""
        out += ('<section class="family' + (" only-derived" if only_derived else "") + '" data-family="' + esc(family["id"]) + '"><header><h3>' + esc(family["label"])
                + "</h3>" + (tag("llm") if family.get("llm") else "") + "<p>" + esc(family["description"]) + '</p></header><div class="variants">' + shown + "</div>" + more + "</section>")
    return out or '<p class="notes">Nenhum componente reconhecido nesta captura.</p>'


SAFE_TIMING = re.compile(r"^[a-z0-9.,()\s-]+$")


def bar(style, label):
    return '<li data-space-step><span style="display:inline-block;height:10px;vertical-align:middle;margin-right:8px;background:var(--accent);max-width:55%;' + esc(style) + '"></span>' + esc(label) + "</li>"


def render_foundations(model):
    out, found = "", model.get("foundations") or {}
    container = found.get("container")
    if container:
        share = min(100, round(container["width"] / max(1, container["window"]) * 100, 1))
        out += item("foundation-container", "extracted",
                    '<h3 class="label">Contêiner</h3><div class="container-demo" data-container><div class="window"><i style="width:' + str(share) + '%"></i></div>'
                    '<p class="notes">' + str(container["width"]) + " px de conteúdo centralizado em uma janela de " + str(container["window"]) + " px.</p></div>")
    scale = model["scales"].get("space")
    if scale:
        rule = found.get("space_base")
        steps = "".join(bar("width:%gpx" % (to_px(s["value"]) or 0), s["token"] + " · " + s["value"]) for s in scale["items"])
        out += item("scale-space", "extracted", '<h3 class="label">Espaçamento</h3><ul class="scale-bars">' + steps + "</ul>"
                    + ('<p class="notes">Os passos seguem múltiplos de ' + str(rule) + " px.</p>" if rule else ""))
    points = found.get("breakpoints") or []
    if points:
        rows = "".join('<li data-breakpoint><span style="display:block;height:8px;border-radius:4px;background:var(--accent);width:' + str(p["position"]) + '%"></span>'
                       + esc(p["token"]) + " · " + esc(p["value"]) + "</li>" for p in points)
        out += item("scale-breakpoint", "extracted", '<h3 class="label">Breakpoints</h3><ol class="breakpoints">' + rows + "</ol>")
    return out


def render_layout(model):
    out = render_foundations(model)
    # Fixed order: the model read back from JSON has sorted keys, and the same model must give the same bytes.
    for key in ("radius", "border", "shadow"):
        scale = model["scales"].get(key)
        if not scale:
            continue
        entries = []
        for s in scale["items"]:
            if key == "radius":
                visual = '<span style="display:inline-block;width:28px;height:28px;border:2px solid var(--accent);vertical-align:middle;margin-right:8px;border-radius:' + esc(s["value"]) + '"></span>'
            elif key == "shadow":
                visual = '<span style="display:inline-block;width:34px;height:24px;background:var(--panel);vertical-align:middle;margin-right:8px;box-shadow:' + esc(s["value"]) + '"></span>'
            elif key == "border":
                visual = '<span style="display:inline-block;width:34px;height:20px;vertical-align:middle;margin-right:8px;border:' + esc(s["value"]) + ' solid var(--text)"></span>'
            else:
                visual = ""
            entries.append("<li>" + visual + esc(s["token"]) + " · " + esc(s["value"]) + "</li>")
        out += item("scale-" + key, "extracted", '<h3 class="label">' + esc({"radius": "Raios", "shadow": "Sombras", "border": "Bordas"}.get(key, scale["title"]))
                    + '</h3><ul class="scale-row">' + "".join(entries) + "</ul>")
    if model["layout"]:
        cards = ""
        for c in model["layout"]:
            picture = '<img src="' + esc(c["image"]) + '" alt="' + esc(c["title"]) + '" loading="lazy">' if c["image"] else ""
            schema = ""
            if c.get("schema"):
                boxes = "".join('<i style="left:%g%%;top:%g%%;width:%g%%;height:%g%%"></i>' % tuple(b[k] * 100 for k in ("x", "y", "w", "h")) for b in c["schema"])
                ratio = "aspect-ratio:%d/%d" % (max(1, c.get("width") or 16), max(1, min(c.get("height") or 9, (c.get("width") or 16) * .75)))
                schema = '<div class="schema" data-schema style="' + ratio + '">' + boxes + "</div>"
            cards += item(c["id"], "extracted", '<div class="composition"' + (" data-composition" if schema else "") + ">" + schema + picture
                          + "<div><b>" + esc(c["title"]) + "</b><p class='notes'>" + esc(c["text"]) + "</p></div></div>")
        out += '<h3 class="label">Composições encontradas</h3><div class="compositions">' + cards + "</div>"
    modes = model["identity"].get("modes") or []
    if modes and "mobile" not in modes:
        out += '<p class="notes">Sem captura móvel: o comportamento em telas estreitas não foi verificado.</p>'
    return out or '<p class="notes">Sem medidas de layout suficientes nesta captura.</p>'


def render_icons(model):
    brand = "".join(item(b["id"], "extracted", '<figure class="mark" data-brand>' + (b.get("markup") or '<img src="' + esc(b["src"]) + '" alt="' + esc(b.get("alt") or "Marca") + '">')
                          + "<figcaption>Marca</figcaption></figure>") for b in model.get("brand_assets", []))
    icons = "".join(item(i["id"], "extracted", '<figure class="glyph" data-icon data-count="' + str(i["count"]) + '">' + i["markup"]
                         + "<figcaption>" + ("%d usos" % i["count"] if i["count"] > 1 else "1 uso") + "</figcaption></figure>") for i in model.get("icons", []))
    out = ('<h3 class="label">Marca</h3><div class="marks">' + brand + "</div>") if brand else ""
    out += ('<h3 class="label">Ícones</h3><div class="glyphs">' + icons + "</div>") if icons else ""
    return out or '<p class="notes">Nenhum ícone ou marca reconhecido nesta captura.</p>'


def timing_style(duration, curve):
    parts = []
    if SAFE_TIMING.match(duration or ""):
        parts.append("transition-duration:" + duration)
    if SAFE_TIMING.match(curve or ""):
        parts.append("transition-timing-function:" + curve)
    return ";".join(parts)


def render_motion(model):
    timing = model.get("timing") or {"durations": [], "curves": []}
    curve = timing["curves"][0]["value"] if timing["curves"] else "ease"
    middle = timing["durations"][len(timing["durations"]) // 2]["value"] if timing["durations"] else None
    demos = [(d["token"], d["value"], d["value"], curve) for d in timing["durations"]]
    demos += [(c["token"], c["value"], middle, c["value"]) for c in timing["curves"] if middle]
    cards = "".join('<label class="motion-demo" data-motion-demo><input type="checkbox"><span class="track"><i data-dot style="' + esc(timing_style(duration, ease))
                    + '"></i></span><span class="motion-meta">' + esc(token) + " · " + esc(value) + "</span></label>" for token, value, duration, ease in demos)
    out = item("scale-duration", "extracted", '<h3 class="label">Durações e curvas do site</h3><div class="motion-demos">' + cards + "</div>"
               + '<p class="notes">Marque para reproduzir a transição. Com preferência por menos movimento, ela é desligada.</p>') if cards else \
        '<p class="notes">Nenhuma transição foi medida nesta captura.</p>'
    examples = ""
    for example in model.get("motion", []):
        frames = '<iframe sandbox="allow-scripts" title="Exemplo animado" style="width:100%;height:320px" src="' + esc(example["html"], ) + '"></iframe>'
        frames += "".join('<iframe data-motion-static sandbox="" title="Referência estática do contexto observado" style="width:100%;height:320px" src="' + esc(ref) + '"></iframe>'
                          for ref in example["static"])
        examples += item(example["id"], "extracted", "<article><h4>" + esc(example["effect"]) + "</h4><p class='notes'>" + esc(example["classification"]) + " · "
                         + esc(example["state"]) + " · validação temporal: " + esc(example["validation"])
                         + '</p><div class="motion-frames">' + frames + "</div></article>")
    notes = "".join("<p class='notes'>" + esc(n["effect"]) + " · evidência identificada · " + esc(n["reason"]) + "</p>" for n in model.get("motion_notes", []))
    if examples or notes:
        out += ('<div id="observed-motion"><h3 class="label">Movimento observado</h3><p class="notes">Exemplos autorais a partir dos dados capturados. '
                "Consulte a classificação e a validação de cada efeito.</p>" + examples + notes + "</div>")
    return out

def render_catalog_html(model, fonts="", layer=None, scrim_value=None):
    ident, brand = model["identity"], model["brand"]
    has_derived = any(v["origin"] == "derived" for f in model["families"] for v in f["variants"])
    font = next((t["value"] for t in model["typography"]["families"]), "")
    root = (":root{--bg:" + ident["background"] + ";--text:" + ident["text"] + ";--accent:" + ident["accent"] + ";--on-accent:" + ident["on_accent"]
            + ";--font:" + (font if "{" not in font and ";" not in font else "") + ";--scrim:" + (scrim_value or ident["background"])
            + ";--muted:color-mix(in srgb,var(--text) 68%,var(--bg));--line:color-mix(in srgb,var(--text) 15%,var(--bg));--panel:color-mix(in srgb,var(--text) 5%,var(--bg))"
            + "".join(";" + name + ":" + value for name, value in model.get("theme_vars", []) if re.fullmatch(r"--[a-z0-9-]+", name)
                      and not re.search(r"[{};<>\\]", value)) + ";--muted:var(--c-muted,color-mix(in srgb,var(--text) 68%,var(--bg)));--accent-text:var(--c-accent-text,var(--accent))}")
    sections = (("typography", "Tipografia", "Escala de texto medida na página.", render_typography(model)),
                ("colors", "Cores", "Fundos, texto, bordas e destaques em uso.", render_palette(model)),
                ("components", "Componentes", "Variantes e estados, com HTML e CSS próprios.",
                 ('<label class="toggle"><input type="checkbox" data-ds-toggle="derived" checked> Mostrar itens derivados</label>' if has_derived else "") + render_families(model)),
                ("layout", "Layout e espaçamento", "Contêiner, escalas de espaço e forma, e composições da página.", render_layout(model)),
                ("icons", "Ícones e marca", "Desenhos e marca encontrados, sem repetição.", render_icons(model)),
                ("motion", "Movimento", "Durações e curvas do site, e os exemplos observados.", render_motion(model)),
                ("files", "Arquivos", "Tokens e relatórios desta geração.",
                 '<div class="files">' + "".join('<a class="cta" href="' + esc(f) + '">' + esc(f) + "</a>" for f in model["files"]) + "</div>"))
    body = "".join('<section class="band' + (" alt" if i % 2 else "") + '" id="' + sid + '" aria-labelledby="' + sid + '-title"><div class="wrap"><p class="eyebrow">' + str(i + 1).zfill(2) + " — "
                   + esc(title) + '</p><h2 id="' + sid + '-title">' + esc(title) + '</h2><p class="lede-sec">' + esc(lede) + "</p>" + content + "</div></section>"
                   for i, (sid, title, lede, content) in enumerate(sections))
    status = "Extração parcial" if model["summary"]["status"] != "complete" else "Extração concluída"
    hero_image = ('<img class="hero-bg" src="' + esc(ident["backdrop"]) + '" alt=""><div class="hero-scrim"></div>') if ident.get("backdrop") else ""
    hero = item("hero", "extracted", '<section class="hero" aria-labelledby="hero-title">' + hero_image + '<div class="hero-content"><h1 id="hero-title">' + esc(brand)
                + " <span>Design System</span></h1><p class=\"lede\">Identidade, fundamentos e componentes extraídos da captura local, sem LLM, para estudar e reutilizar.</p>"
                '<ul class="meta"><li>' + esc(model["site_key"]) + "</li><li>" + esc(" + ".join(ident["modes"]) or "modo não identificado") + "</li><li>" + esc(status)
                + '</li><li>' + str(model["summary"]["tokens"]) + ' tokens</li></ul><a class="cta primary" href="#components">Explorar componentes</a>'
                '<a class="cta" href="tokens.json" download>Exportar tokens</a> <a class="ev" data-evidence href="evidence.html#limits">Limites e verificações</a></div></section>', "hero-item")
    nav = "".join('<a href="#' + k + '">' + esc(v) + "</a>" for k, v in NAV)
    return ('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="' + esc(catalog_csp(sandbox=False, local=True))
            + '"><meta name="viewport" content="width=device-width,initial-scale=1"><title>' + esc(brand)
            + " — Design system</title><style>" + fonts + root + CSS + '</style></head><body><a class="skip" href="#conteudo">Ir para o conteúdo</a>'
            '<header class="masthead"><div class="masthead-inner"><a class="brand" href="#conteudo"><b>' + esc(brand) + "</b><small>Design system</small></a>"
            '<nav aria-label="Seções">' + nav + '</nav></div></header><main id="conteudo">' + hero + body + "</main>"
            '<footer class="footer"><span>' + esc(model["site_key"]) + " · extraído localmente</span><span>Sem LLM · aceite final pendente do usuário</span></footer>"
            '<script data-ds-runtime="' + ROLE + '">' + RUNTIME + "</script></body></html>")


def used_families(model):
    """Lower-cased font family names that the catalog actually draws with."""
    text = " ".join([t["value"] for t in model["typography"]["families"]] + [r.get("family") or "" for r in model["typography"]["scale"]]
                    + [s["css"] for f in model["families"] for v in [*f["variants"], *f["more"]] for s in v["states"]])
    names = set()
    for stack in re.findall(r"font-family\s*:\s*([^;}]+)", "font-family:" + text.replace("font-family:", "font-family:;font-family:")):
        names.update(n.strip(" \"'").lower() for n in stack.split(","))
    for row in [*model["typography"]["scale"]]:
        names.update(n.strip(" \"'").lower() for n in (row.get("family") or "").split(","))
    names.update(n.strip(" \"'").lower() for t in model["typography"]["families"] for n in t["value"].split(","))
    return names


def write_catalog(package, model, fonts, report=None, *, layer=None, store=True):
    """Write catalog, evidence and model; the HTML depends only on the model, the optional layer and the fonts.

    With `store=False` the stored model is left alone: a layer changes the pages, never the deterministic model.
    """
    from .evidence_page import render_evidence_html
    from .model import apply_layer
    package = Path(package)
    for family in model["families"]:
        for variant in [*family["variants"], *family["more"]]:
            variant.pop("_node", None)
    view = apply_layer(model, layer)
    ident = view["identity"]
    veil = scrim(package, ident["backdrop"], ident["background"], ident["text"]) if ident.get("backdrop") else None
    (package / "design-system.html").write_text(render_catalog_html(view, fonts, scrim_value=veil), encoding="utf-8", newline="\n")
    (package / "evidence.html").write_text(render_evidence_html(view, layer), encoding="utf-8", newline="\n")
    if store:
        write_model(package / "catalog-model.json", model)


def render_catalog(package, source, inspection, tokens, report):
    """Build tokens, model and catalog from raw tokens; used when tokens were not exported yet."""
    from .catalog_model import build_model
    from .page_identity import resolve_identity  # noqa: F401
    from .render import catalog_theme, catalog_fonts
    from .token_set import build_token_set, identity_for
    identity, measured = identity_for(inspection.get("contexts", []), tokens, catalog_theme(inspection, tokens, report))
    evidence = [c["ui"]["evidence_id"] for c in inspection.get("contexts", []) if (c.get("ui") or {}).get("evidence_id")]
    lean, inventory = build_token_set(identity, tokens, evidence, measured)
    model = build_model(source, inspection, tokens, lean, inventory, identity, measured, report, Path(package))
    write_catalog(package, model, catalog_fonts(package, used_families(model)), report)
    return model
