"""Families, variants and live samples (logic/snapshot-and-variants.md).

Variants come from component trees measured in the page; without them (inspectors that only
return samples) a single element built from the measured properties stands in. HTML and CSS
of a sample are pure functions of its tree and states, so the catalog stays reproducible.
"""
import html as htmllib
import re
from collections import defaultdict

from .identity import SAME_COLOUR, colour_distance, contrast_ratio, group_colours, parse_colour, to_css
from .model import stable_id

ORDER = ("button", "link", "badge", "field", "choice", "tabs", "dropdown", "accordion", "nav", "card", "list", "table",
         "modal", "notice", "empty", "loader", "progress")
LABELS = {"button": "Botões", "link": "Links", "badge": "Badges", "field": "Campos", "choice": "Caixas e opções", "tabs": "Abas",
          "dropdown": "Menus suspensos", "accordion": "Accordions", "nav": "Navegação", "card": "Cards", "list": "Listas",
          "table": "Tabelas", "modal": "Modais", "notice": "Avisos", "empty": "Estados vazios", "loader": "Carregamentos",
          "progress": "Progresso"}
DESCRIPTIONS = {"button": "Ações por hierarquia e tamanho.", "link": "Texto que leva a outra parte do conteúdo.",
                "badge": "Rótulos curtos de status e categoria.", "field": "Entrada de texto, área de texto e seleção.",
                "choice": "Checkbox, radio e switch.", "tabs": "Alternância entre painéis.", "dropdown": "Lista de ações abertas por um gatilho.",
                "accordion": "Conteúdo que se expande.", "nav": "Grupos de links de navegação.", "card": "Superfícies que reúnem conteúdo relacionado.",
                "list": "Itens em sequência.", "table": "Dados em linhas e colunas.", "modal": "Janela que exige uma decisão.",
                "notice": "Mensagens de status.", "empty": "Quando não há conteúdo.", "loader": "Espera e progresso.", "progress": "Avanço de uma tarefa."}
INTERACTIVE = {"button", "link", "field", "choice", "tabs", "dropdown", "accordion", "card", "nav"}
FOCUSABLE = {"button", "field", "choice", "tabs", "dropdown", "accordion", "link"}
SAMPLE_FAMILY = {"button": "button", "link": "link", "input": "field", "textarea": "field", "select": "field", "textbox": "field",
                 "card": "card", "menu": "nav", "accordion": "accordion", "tab": "tabs"}
SAMPLE_TAG = {"button": "button", "link": "a", "field": "div", "card": "div", "nav": "nav", "accordion": "div", "tabs": "div"}
TAGS = {"div", "span", "a", "button", "input", "select", "option", "textarea", "label", "p", "h1", "h2", "h3", "h4", "h5", "h6", "ul", "ol", "li",
        "nav", "article", "section", "header", "footer", "main", "aside", "table", "thead", "tbody", "tfoot", "tr", "th", "td", "img", "svg",
        "details", "summary", "strong", "em", "b", "i", "small", "fieldset", "figure", "figcaption", "blockquote", "hr", "br", "time", "code",
        "pre", "dialog", "progress", "legend", "caption"}
ATTRS = {"type", "role", "alt", "placeholder", "checked", "disabled", "colspan", "rowspan", "aria-label", "aria-checked", "aria-selected",
         "aria-expanded", "aria-current", "aria-disabled", "aria-hidden", "aria-haspopup", "aria-valuenow", "aria-valuemax", "open", "src"}
UNSAFE = re.compile(r"[{};<>\\]|url\(|expression|@import", re.I)
VOID = {"input", "img", "hr", "br"}
DROP = {"script", "style", "iframe", "object", "embed", "link", "meta", "noscript", "template", "canvas", "video", "audio", "base", "applet"}
SAMPLE_BASE = (":host{all:initial;display:inline-block;max-width:100%;line-height:0}*,*::before,*::after{box-sizing:border-box}"
               "*{margin:0;padding:0}button,select,textarea,input:not([type=checkbox]):not([type=radio]){font:inherit;color:inherit;background:transparent;border:0 solid}")
FALLBACK_STYLE = ("color", "background-color", "background-image", "padding-top", "padding-right", "padding-bottom", "padding-left",
                  "border-top", "border-right", "border-bottom", "border-left", "border-radius", "font-family", "font-size", "font-weight",
                  "font-style", "line-height", "letter-spacing", "text-transform", "text-decoration", "box-shadow")
SKIP_VALUES = {"none", "normal", "0px", "rgba(0, 0, 0, 0)", "auto", "start", "0px none rgb(0, 0, 0)", "initial"}


def safe_decl(prop, value):
    return isinstance(value, str) and bool(value) and not UNSAFE.search(value) and not UNSAFE.search(prop) \
        and (prop != "background-image" or "gradient(" in value)


def px(value):
    match = re.fullmatch(r"(-?\d*\.?\d+)px", (value or "").strip())
    return float(match[1]) if match else None


# ------------------------------------------------------------------ rendering a tree
def clean_svg(markup):
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(markup or "", "html.parser")
    for el in list(soup.find_all(True)):
        if el.name in ("script", "foreignobject", "style", "iframe", "image", "use", "a"):
            el.decompose()
            continue
        for attr in list(el.attrs):
            value = str(el.attrs[attr])
            if attr.lower().startswith("on") or attr.lower() in ("href", "xlink:href", "style", "class", "id") or UNSAFE.search(value):
                del el.attrs[attr]
    root = soup.find("svg")
    return str(root) if root else ""


def render_tree(tree, *, overrides=None, live=None, interactive=False, family=None):
    """HTML and CSS of one component. Class names are positional; overrides replace style per element."""
    overrides, counter, rules, live_rules = overrides or {}, [0], [], []

    def walk(node, root=False):
        n = counter[0]
        counter[0] += 1
        cls = "e" + str(n)
        style = {**node["style"], **overrides.get(str(n), {})}
        if root:
            style.setdefault("display", "inline-block")
            style.setdefault("vertical-align", "top")
        rules.append("." + cls + "{" + ";".join(k + ":" + v for k, v in sorted(style.items()) if safe_decl(k, v)) + "}")
        for key, pseudo in (("before", "::before"), ("after", "::after")):
            if node.get(key):
                body = dict(node[key])
                content = body.pop("content", '""')
                rules.append("." + cls + pseudo + "{content:" + (content if re.fullmatch(r'"[^"\\]*"', content) else '""') + ";"
                             + ";".join(k + ":" + v for k, v in sorted(body.items()) if safe_decl(k, v)) + "}")
        if node["tag"] in DROP:
            return ""
        tag = node["tag"] if node["tag"] in TAGS else "div"
        if node.get("svg") is not None and tag == "svg":
            inner = clean_svg(node["svg"])
            return inner.replace("<svg", '<svg class="' + cls + '"', 1) if inner else '<span class="' + cls + '"></span>'
        attrs = {"class": cls}
        for key, value in node.get("attrs", {}).items():
            if key not in ATTRS:
                continue
            if key == "src" and not (value.startswith("ds-assets/") or re.match(r"data:image/(png|jpeg|gif|webp|svg\+xml)", value)):
                continue
            attrs[key] = value
        if root:
            attrs["data-ds-root"] = ""
            if interactive and tag not in ("button", "input", "select", "textarea", "summary") and "tabindex" not in attrs:
                attrs["tabindex"] = "0"
        if tag == "button":
            attrs["type"] = "button"
        text = " ".join(f'{k}="{htmllib.escape(str(v), quote=True)}"' if v != "" else k for k, v in attrs.items())
        if tag in VOID:
            return "<" + tag + " " + text + ">"
        inner = "".join(htmllib.escape(c) if isinstance(c, str) else walk(c) for c in node.get("children", []))
        return "<" + tag + " " + text + ">" + inner + "</" + tag + ">"
    markup = walk(tree, True)
    for state, selector in (("hover", ":hover"), ("active", ":active"), ("focus", ":focus-visible")):
        for index, props in sorted((live or {}).get(state, {}).items(), key=lambda kv: int(kv[0])):
            target = ".e0" + selector + ("" if int(index) == 0 else " .e" + str(index))
            body = ";".join(k + ":" + v for k, v in sorted(props.items()) if safe_decl(k, v))
            if body:
                live_rules.append(target + "{" + body + "}")
    return markup, "\n".join(rules + live_rules)


def sample_wrapper(html, css):
    return '<div data-ds-sample><template shadowrootmode="open"><style>' + SAMPLE_BASE + css.replace("</style", "<\\/style") + "</style>" + html + "</template></div>"


# ------------------------------------------------------------------ nodes of the page or of the samples
def fallback_nodes(components):
    """One element from the measured properties of each sample, for inspectors without component trees."""
    nodes = []
    for index, c in enumerate(components):
        family = SAMPLE_FAMILY.get(c["kind"])
        text = (c.get("text") or "").strip()
        if not family or not c.get("style") or (family != "field" and not text):
            continue
        style = {k: v for k, v in c["style"].items() if k in FALLBACK_STYLE and v not in SKIP_VALUES and not v.startswith("0px none")}
        style.setdefault("display", "inline-block")
        children = [text[:120]] if text else []
        nodes.append({"index": index, "family": family, "tag": SAMPLE_TAG.get(family, "div"), "role": None, "region": "content",
                      "rect": {"w": 0, "h": 0}, "stage": None, "selector": c["selector"], "interactive": family in INTERACTIVE,
                      "tree": {"tag": SAMPLE_TAG.get(family, "div"), "attrs": {}, "style": style, "children": children},
                      "states": {}, "repeats": 1, "issue": None, "elements": 1, "context": c["context"]})
    return nodes


def content_nodes(contexts, content_ids):
    """Nodes from the content contexts; desktop first so that its exemplar leads each variant."""
    order = {cid: i for i, cid in enumerate(content_ids)}
    nodes = []
    for ctx in sorted((c for c in contexts if c["context_id"] in order), key=lambda c: order[c["context_id"]]):
        for node in (ctx.get("ui") or {}).get("nodes", []):
            nodes.append({**node, "context": {k: ctx.get(k) for k in ("context_id", "mode", "page_id", "frame_id", "state_id")}})
    return nodes


# ------------------------------------------------------------------ variants
def canonical_colours(nodes):
    seen = defaultdict(int)
    for node in nodes:
        for key in ("background-color", "color", "border-top-color"):
            value = node["tree"]["style"].get(key)
            if value and parse_colour(value):
                seen[value] += 1
    return {m: g["value"] for g in group_colours([{"value": v, "weight": w} for v, w in seen.items()]) for m in g["values"]}


def signature(node, canon):
    style = node["tree"]["style"]
    radius = px(style.get("border-top-left-radius"))
    divisor = 32 if node["family"] in ("card", "list", "table", "nav", "tabs") else 8
    return "|".join(str(x) for x in (
        node["family"], canon.get(style.get("background-color"), style.get("background-color")), canon.get(style.get("color"), style.get("color")),
        style.get("border-top-width"), canon.get(style.get("border-top-color"), style.get("border-top-color")),
        None if radius is None else (999 if radius >= 999 else round(radius / 2)), style.get("box-shadow"),
        round(px(style.get("font-size")) or 0), style.get("font-weight"), style.get("text-decoration-line"), style.get("text-transform"),
        round((node["rect"]["h"] or 0) / divisor)))


def choose_stage(node, identity):
    """Surface behind the sample: the one measured under it, unless the text cannot be read on it."""
    style = node["tree"]["style"]
    candidates = [node.get("stage"), identity["background"], *[g["value"] for g in identity["surfaces"]]]
    text = parse_colour(style.get("color", ""))
    own = parse_colour(style.get("background-color", ""))
    wanted = own if own and own[3] >= .95 else text
    first = next((c for c in candidates if c and parse_colour(c)), identity["background"])
    if own and own[3] >= .95:
        return first  # the control paints its own surface; keep the real neighbourhood
    if text and contrast_ratio(text, parse_colour(first)) >= 4.5:
        return first
    usable = [c for c in candidates if c and parse_colour(c) and text and contrast_ratio(text, parse_colour(c)) >= 4.5]
    return usable[0] if usable else first


def hierarchy(node, identity):
    style = node["tree"]["style"]
    bg = parse_colour(style.get("background-color", "")) or (0, 0, 0, 0)
    border = any(parse_colour(style.get("border-" + s + "-color", "")) and (px(style.get("border-" + s + "-width")) or 0) > 0 for s in ("top", "right", "bottom", "left"))
    accents = [g["colour"] for g in identity["accents"]] if identity["accent_reason"] == "measured" else []
    if bg[3] >= .5:
        return "Primário" if any(colour_distance(bg, a) < SAME_COLOUR * 2 for a in accents) else "Secundário"
    return "Contorno" if border else "Discreto"


def size_word(node, heights):
    """pequeno/grande only when the family really has different sizes."""
    if not heights or max(heights) < 1.25 * min(heights):
        return ""
    median = sorted(heights)[len(heights) // 2]
    return "pequeno" if node["rect"]["h"] < .8 * median else "grande" if node["rect"]["h"] > 1.25 * median else ""


def descriptor(node, identity, group_heights=None):
    """Ordered features that tell two variants of the same family apart."""
    style, family = node["tree"]["style"], node["family"]
    radius = px(style.get("border-top-left-radius")) or 0
    has_icon = any(isinstance(c, dict) and (c["tag"] == "svg" or c["tag"] == "img") for c in node["tree"].get("children", []))
    out = []
    if family == "button":
        out.append(hierarchy(node, identity))
        out.append(size_word(node, group_heights))
    elif family == "link":
        accents = [g["colour"] for g in identity["accents"]] if identity["accent_reason"] == "measured" else []
        colour = parse_colour(style.get("color", ""))
        out.append("destacado" if colour and any(colour_distance(colour, a) < SAME_COLOUR * 2 for a in accents) else "")
    elif family == "badge":
        bg = parse_colour(style.get("background-color", ""))
        accents = [g["colour"] for g in identity["accents"]] if identity["accent_reason"] == "measured" else []
        out.append("destaque" if bg and any(colour_distance(bg, a) < SAME_COLOUR * 2 for a in accents) else "neutro")
    elif family == "card":
        out.append("com sombra" if style.get("box-shadow") else "com borda" if style.get("border-top-width") else "preenchido")
    elif family == "field":
        out.append({"textarea": "área de texto", "select": "seleção"}.get(node["tag"], "texto"))
    elif family == "choice":
        out.append("switch" if node.get("role") == "switch" else (node["tree"].get("attrs", {}).get("type") or "opção"))
    if family != "button":
        out.append(size_word(node, group_heights))
    out += [("com ícone" if has_icon else ""), ("cantos retos" if radius == 0 else "cápsula" if radius >= 999 else "arredondado")]
    return out


def name_variants(family, group, identity):
    """Plain names: base label, then the first features that make every name unique."""
    base = {"button": "Botão", "link": "Link", "badge": "Badge", "field": "Campo", "choice": "Opção", "tabs": "Abas", "dropdown": "Menu suspenso",
            "accordion": "Accordion", "nav": "Navegação", "card": "Card", "list": "Lista", "table": "Tabela", "progress": "Progresso"}[family]
    heights = [v["node"]["rect"]["h"] for v in group if v["node"]["rect"]["h"]]
    features = [[f for f in descriptor(v["node"], identity, heights)] for v in group]
    features = [[f for f in feats if f] for feats in features]
    heights = sorted(v["node"]["rect"]["h"] for v in group)
    for depth in range(0, 5):
        names = [(" ".join([base] + [f for f in feats[:depth] if f])).strip() if depth else base for feats in features]
        if len(set(names)) == len(names):
            break
    else:
        names = [n for n in names]
    if len(set(names)) != len(names):
        seen = defaultdict(int)
        for i, name in enumerate(names):
            seen[name] += 1
            small = group[i]["node"]["rect"]["h"] < heights[len(heights) // 2] if heights[0] != heights[-1] else None
            if names.count(name) > 1:
                names[i] = name + (" pequeno" if small else " grande" if small is False else " " + str(seen[name]))
    # still equal: number them
    totals = defaultdict(int)
    for name in names:
        totals[name] += 1
    counter = defaultdict(int)
    for i, name in enumerate(names):
        if totals[name] > 1:
            counter[name] += 1
            names[i] = name + " " + str(counter[name])
    return names


CAPTURED_ACTIONS = {"hover": "hover", "focus": "focus"}  # actions of feature 004 that mean a CSS state; a click shows what was toggled, not a state
CAPTURED_PROPS = ("color", "background-color", "background-image", "box-shadow", "opacity", "transform", "outline", "text-decoration")


def captured_diff(before, after):
    """Properties that differ between two full observations of one element, in the vocabulary of the forced states."""
    out = {}
    for prop in CAPTURED_PROPS:
        new = after.get(prop)
        if not isinstance(new, str) or not new or new == before.get(prop):
            continue
        if prop == "outline" and "auto" in new.split():
            continue  # the browser's own focus ring, not a declaration of the site
        if prop == "text-decoration":
            prop, new = "text-decoration-line", new.split()[0]
        if safe_decl(prop, new):
            out[prop] = new
    return out


def captured_state_index(evidence):
    """{(context_id, node_ref): {state: {"0": props}}} from the component evidence of feature 004.

    The state is what changed in the element between the initial context and the context where the capture hovered or
    focused that very element. The `property_delta` of the evidence is chained to the previous context, so full
    observations are compared instead."""
    if not isinstance(evidence, dict):
        return {}
    rows = lambda value: [r for r in value if isinstance(r, dict)] if isinstance(value, list) else []
    by_instance = defaultdict(dict)
    for instance in rows(evidence.get("instances")):
        for obs in rows(instance.get("observations")):
            if obs.get("association") == "verified" and isinstance(obs.get("properties"), dict):
                by_instance[instance.get("id")][(obs.get("context_id"), obs.get("node_ref"))] = obs
    index = defaultdict(dict)
    for action in rows(evidence.get("actions")):
        name, ref, context = CAPTURED_ACTIONS.get(action.get("type")), action.get("element_ref"), action.get("context_id")
        parts = context.split("/") if isinstance(context, str) else []
        if not name or not ref or len(parts) != 4 or parts[2] == "initial":
            continue
        initial = "/".join((parts[0], parts[1], "initial", parts[3]))
        for observations in by_instance.values():
            after, before = observations.get((context, ref)), observations.get((initial, ref))
            if after and before:
                diff = captured_diff(before["properties"], after["properties"])
                if diff and name not in index[(initial, ref)]:
                    index[(initial, ref)][name] = {"0": diff}
    return dict(index)


def states_for(node, identity=None):
    """States of a node, captured (feature 004) before declared (local rules); the default state is the node itself."""
    return states_with_basis(node)[0]


def states_with_basis(node):
    """(states, {name: "captured" | "declared"}). Proof order: captured by feature 004 > forced from the local CSS (logic §5)."""
    states, basis = {}, {}
    for name in ("hover", "active", "focus"):
        captured = (node.get("captured_states") or {}).get(name)
        diff = captured or node.get("states", {}).get(name)
        if diff:
            states[name] = {str(k): v for k, v in diff.items()}
            basis[name] = "captured" if captured else "declared"
    if "active" in states and states.get("active") == states.get("hover"):
        del states["active"], basis["active"]
    return states, basis


def has_text(tree):
    return any((isinstance(c, str) and c.strip()) or (isinstance(c, dict) and has_text(c)) for c in tree.get("children", []))


def build_families(nodes, identity, *, limit_variants=8):
    """Families with their extracted variants, in presentation order."""
    canon = canonical_colours(nodes)
    groups = defaultdict(dict)
    for node in nodes:
        if node.get("issue") == "complexity_limit" and node["elements"] < 2:
            continue
        if node["family"] == "link" and not has_text(node["tree"]):
            continue  # a link that only holds a drawing or a picture is an icon or a brand mark, shown in its own gallery (FR-031)
        sig = signature(node, canon)
        slot = groups[node["family"]].setdefault(sig, {"sig": sig, "node": node, "occurrences": 0, "contexts": [], "selectors": []})
        slot["occurrences"] += node.get("repeats", 1)
        if node["context"]["context_id"] not in slot["contexts"]:
            slot["contexts"].append(node["context"]["context_id"])
        if len(slot["selectors"]) < 5 and node["selector"] not in slot["selectors"]:
            slot["selectors"].append(node["selector"])
        better = (node["context"].get("mode") != "mobile", len(str(node["tree"].get("children"))))
        if better > (slot["node"]["context"].get("mode") != "mobile", len(str(slot["node"]["tree"].get("children")))):
            slot["node"] = node
    families = []
    for family in ORDER:
        group = list(groups.get(family, {}).values())
        if not group:
            continue
        rank = lambda v: (["Primário", "Secundário", "Contorno", "Discreto"].index(hierarchy(v["node"], identity)) if family == "button" else 0, -v["occurrences"], v["sig"])
        group.sort(key=rank)
        names = name_variants(family, group, identity)
        variants = []
        for slot, name in zip(group, names):
            node = slot["node"]
            states, basis = states_with_basis(node)
            stage = choose_stage(node, identity)
            markup = []
            for state_name in ("default", *states):
                overrides = states[state_name] if state_name != "default" else None
                html, css = render_tree(node["tree"], overrides=overrides, live=states if state_name == "default" else None,
                                        interactive=family in FOCUSABLE)
                markup.append({"name": state_name, "origin": "extracted", "html": html, "css": css, "image": None, "image_reason": None,
                               "interactive": state_name == "default" and bool(states or family in FOCUSABLE),
                               **({"basis": basis[state_name]} if state_name != "default" else {})})
            variants.append({"id": stable_id("variant", family, slot["sig"]), "label": name, "origin": "extracted", "rule": "visual_signature",
                             "stage": stage, "states": markup, "occurrences": slot["occurrences"], "contexts": slot["contexts"],
                             "selectors": slot["selectors"], "issue": node.get("issue"), "featured": True, "_node": node})
        families.append({"id": family, "label": LABELS[family], "description": DESCRIPTIONS[family], "base": family in
                         ("button", "badge", "field", "choice", "tabs", "card", "list", "table", "modal", "notice", "dropdown", "empty", "loader"),
                         "variants": variants[:limit_variants], "more": variants[limit_variants:]})
    return families
