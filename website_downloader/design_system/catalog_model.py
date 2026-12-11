"""Deterministic model of the catalog: every presentation decision, none of the HTML."""
import re
from collections import Counter, defaultdict

from . import foundations as F
from .families import build_families, captured_state_index, content_nodes, fallback_nodes
from .identity import contrast_ratio, parse_colour
from .images import usable_image
from .model import new_model, stable_id

TAGS = {"h1": "Heading 1", "h2": "Heading 2", "h3": "Heading 3", "h4": "Heading 4", "h5": "Heading 5", "h6": "Heading 6", "p": "Parágrafo",
        "a": "Link", "button": "Botão", "li": "Item de lista", "label": "Rótulo", "small": "Texto pequeno", "strong": "Ênfase", "em": "Ênfase",
        "span": "Texto em linha", "div": "Bloco de texto", "td": "Célula", "th": "Cabeçalho de tabela", "figcaption": "Legenda",
        "blockquote": "Citação"}
TAG_ORDER = ("h1", "h2", "h3", "h4", "h5", "h6", "p", "blockquote", "li", "a", "button", "label", "small", "span", "div", "td", "th")
PALETTE = (("Fundos e superfícies", ("color.bg", "color.surface")), ("Texto", ("color.text",)), ("Bordas", ("color.border",)),
           ("Destaques", ("color.accent", "color.on-accent")), ("Estados", ("color.success", "color.warning", "color.danger")))
COLOUR_LABELS = {"bg": "Fundo", "surface": "Superfície", "text": "Texto", "border": "Borda", "accent": "Destaque", "on-accent": "Sobre destaque",
                 "success": "Sucesso", "warning": "Alerta", "danger": "Erro"}
SCALES = (("space", "Espaçamento"), ("radius", "Raios"), ("shadow", "Sombras"), ("duration", "Durações"), ("ease", "Curvas"),
          ("breakpoint", "Breakpoints"))


def hexa(value):
    colour = parse_colour(value)
    if not colour:
        return value
    label = "#" + "".join("%02X" % round(c * 255) for c in colour[:3])
    return label + (" · %d%%" % round(colour[3] * 100) if colour[3] < .99 else "")


def type_rows(contexts, ids):
    """Roles of the text scale measured on the content contexts, from the first mode found."""
    chosen = [c for c in contexts if not ids or c["context_id"] in ids]
    modes = [m for m in ("desktop", "mobile") if any(c.get("mode") == m for c in chosen)]
    chosen = [c for c in chosen if not modes or c.get("mode") == modes[0]]
    styles = {}
    for ctx in chosen:
        for obs in ctx.get("observations", []):
            tag, text, props = obs.get("tag"), (obs.get("text") or "").strip(), obs.get("properties", {})
            size = re.fullmatch(r"(\d*\.?\d+)px", props.get("font-size", "") or "")
            if obs.get("pseudo") or not tag or len(text) < 2 or not size or not 9 <= float(size[1]) <= 200:
                continue
            key = (tag, props.get("font-size"), props.get("font-weight"), props.get("text-transform"), props.get("font-family"))
            entry = styles.setdefault(key, {"count": 0, "texts": Counter(), "selectors": [], "props": props, "context": ctx["context_id"]})
            entry["count"] += 1
            entry["texts"][text] += 1
            if len(entry["selectors"]) < 5:
                entry["selectors"].append(obs.get("selector"))
    picked, seen_style, seen_text = [], set(), set()
    for key, entry in sorted(styles.items(), key=lambda kv: (-float(kv[0][1][:-2]), TAG_ORDER.index(kv[0][0]) if kv[0][0] in TAG_ORDER else 99, kv[0])):
        signature = (key[1], key[2], key[3])
        text = sorted(entry["texts"], key=lambda t: (-(12 <= len(t) <= 70), -entry["texts"][t], len(t), t))[0]
        if signature in seen_style or text.casefold() in seen_text:
            continue
        seen_style.add(signature)
        seen_text.add(text.casefold())
        props = entry["props"]
        picked.append({"id": stable_id("type", *key), "role": TAGS.get(key[0], key[0]), "text": text, "size": props.get("font-size"),
                       "weight": props.get("font-weight"), "line_height": props.get("line-height"), "letter_spacing": props.get("letter-spacing"),
                       "family": props.get("font-family"), "transform": props.get("text-transform"), "tag": key[0], "count": entry["count"],
                       "selectors": entry["selectors"], "context": entry["context"]})
        if len(picked) >= 11:
            break
    return picked


def palette(lean, identity, evidence):
    bg = parse_colour(identity["background"])
    groups = []
    for title, prefixes in PALETTE:
        items = []
        for token in lean:
            base = token["role"].rsplit("-", 1)[0] if token["role"][-1].isdigit() else token["role"]
            if token["category"] != "colors" or base not in prefixes:
                continue
            name = base.split(".")[1]
            number = token["role"][len(base) + 1:] if token["role"] != base else ""
            colour = parse_colour(token["value"])
            item = {"id": stable_id("color", token["role"]), "label": COLOUR_LABELS.get(name, name) + (" " + number if number else ""),
                    "value": token["value"], "hex": hexa(token["value"]), "token": token["css_name"], "origin": token["origin"],
                    "contrast": round(contrast_ratio(colour, bg), 1) if colour and bg and name in ("text", "accent", "success", "warning", "danger") else None}
            items.append(item)
            evidence[item["id"]] = {"title": item["label"], "origin": token["origin"], "rule": token.get("rule") or "measured_on_page",
                                    "token": token["css_name"], "values": [token["value"]], "kind": token["kind"],
                                    "evidence_ids": token["evidence_ids"], "contexts": [], "selectors": [], "limits": []}
        if items:
            groups.append({"title": title, "items": items})
    return groups


def build_model(source, inspection, raw, lean, inventory, identity, measured, report, package):
    """Assemble the catalog model. report["components"] must already hold the examples."""
    brand = source.site_key.split(":")[0].split(".")[0]
    brand = brand.upper() if len(brand) <= 6 else brand.title()
    model = new_model(source.site_key, brand)
    evidence, cache = {}, {}
    contexts = inspection.get("contexts", [])
    content_ids = identity["content_contexts"] if measured else []
    nodes = content_nodes(contexts, content_ids) if measured else []
    nodes = nodes or fallback_nodes([c for c in report["components"] if not content_ids or c["context"]["context_id"] in content_ids] or report["components"])
    captured = captured_state_index(getattr(source, "component_evidence", None))  # states the capture itself produced (feature 004)
    for node in nodes:
        found = captured.get((node["context"]["context_id"], node.get("capture_ref")))
        if found:
            node["captured_states"] = found
    families = build_families(nodes, identity)
    for family in families:
        for variant in [*family["variants"], *family["more"]]:
            basis = {s["name"]: s["basis"] for s in variant["states"] if s.get("basis")}
            evidence[variant["id"]] = {"title": family["label"] + " · " + variant["label"], "origin": variant["origin"], "rule": variant["rule"],
                                       **({"state_basis": basis} if basis else {}),
                                       "contexts": variant["contexts"], "selectors": variant["selectors"], "occurrences": variant["occurrences"],
                                       "limits": [variant["issue"]] if variant.get("issue") else [], "code": variant["states"][0]["html"] if variant["states"] else "",
                                       "css": variant["states"][0]["css"] if variant["states"] else ""}
    from . import derive
    derivation, variables = derive.complete(families, identity, lean, evidence)
    hero = next((c for c in report["components"] if c["kind"] == "hero"), None)
    backdrop = usable_image(package, identity.get("backdrop"), cache)
    model["identity"] = {"scheme": identity["scheme"], "background": identity["background"], "text": identity["text"]["value"],
                         "accent": identity["accent"]["value"], "accent_reason": identity["accent_reason"], "on_accent": identity["on_accent"]["value"],
                         "backdrop": backdrop, "measured": measured, "hero_text": ((hero or {}).get("text") or "")[:240],
                         "modes": sorted({c.get("mode") for c in contexts if c.get("mode")}), "contexts": len(report.get("contexts") or contexts)}
    evidence["hero"] = {"title": "Abertura", "origin": "extracted", "rule": "backdrop_without_text" if backdrop else "no_backdrop",
                        "contexts": identity["content_contexts"][:1], "selectors": [], "limits": [] if backdrop else ["Sem imagem de abertura utilizável."],
                        "occurrences": 1}
    rows = type_rows(contexts, set(content_ids))
    for row in rows:
        evidence[row["id"]] = {"title": row["role"], "origin": "extracted", "rule": "measured_text_style", "contexts": [row["context"]],
                               "selectors": row["selectors"], "occurrences": row["count"], "limits": []}
    model["typography"] = {"scale": rows, "families": [t for t in lean if t["role"].startswith("font.")]}
    model["palette"] = palette(lean, identity, evidence)
    scales = {}
    for prefix, title in SCALES:
        tokens = [t for t in lean if t["role"].startswith(prefix + ".")]
        if tokens:
            scales[prefix] = {"title": title, "items": [{"token": t["css_name"], "value": t["value"], "origin": t["origin"]} for t in tokens]}
    for prefix in ("text", "weight", "leading", "tracking", "border"):
        tokens = [t for t in lean if t["role"].startswith(prefix + ".")]
        if tokens:
            scales[prefix] = {"title": prefix, "items": [{"token": t["css_name"], "value": t["value"], "origin": t["origin"]} for t in tokens]}
    model["scales"] = scales
    for key, scale in scales.items():
        evidence["scale-" + key] = {"title": scale["title"], "origin": "extracted", "rule": "consolidated_scale", "contexts": identity["content_contexts"][:1],
                                    "selectors": [], "occurrences": len(scale["items"]), "limits": [],
                                    "values": [i["token"] + ": " + i["value"] for i in scale["items"]]}
    model["families"] = families
    model["derivation"] = derivation
    model["theme_vars"] = derive.theme_vars(lean, variables)
    layout = []
    for c in report["components"]:
        if c["kind"] not in ("hero", "layout") or (content_ids and c["context"]["context_id"] not in content_ids):
            continue
        item_id = stable_id("layout", c["id"])
        layout.append({"id": item_id, "title": "Abertura" if c["kind"] == "hero" else "Composição", "image": usable_image(package, c.get("preview_path"), cache),
                       "text": (c.get("text") or "")[:240], "mode": c["context"].get("mode"), "html": c["html_path"],
                       "kind": "hero" if c["kind"] == "hero" else "stack", "columns": 1, "schema": [{"x": 0, "y": 0, "w": 1, "h": 1}]})
        evidence[item_id] = {"title": layout[-1]["title"], "origin": "extracted", "rule": c.get("classification_rule") or "candidate",
                             "contexts": [c["context"]["context_id"]], "selectors": [c["selector"]], "occurrences": 1, "limits": [], "files": [c["html_path"]]}
    order = {"desktop": 0, "mobile": 1}
    measured = sorted((c for c in contexts if (c.get("ui") or {}).get("layout") and (not content_ids or c["context_id"] in content_ids)),
                      key=lambda c: (order.get(c.get("mode"), 2), c["context_id"]))
    first = measured[0]["ui"]["layout"] if measured else None
    model["foundations"] = {"container": F.container_of(first), "space_base": F.space_rule(lean), "breakpoints": F.breakpoint_ruler(lean), "measured": bool(measured)}
    if model["foundations"]["container"]:
        evidence["foundation-container"] = {"title": "Contêiner", "origin": "extracted", "rule": "most_common_centred_width", "contexts": [measured[0]["context_id"]],
                                            "selectors": [], "occurrences": model["foundations"]["container"]["count"], "limits": [],
                                            "values": ["%d px (janela de %d px)" % (model["foundations"]["container"]["width"], model["foundations"]["container"]["window"])]}
    found = F.compositions(first, package, cache)
    legacy_hero = [e for e in layout if e["title"] == "Abertura"][:1]
    for composition in found:
        evidence[composition["id"]] = {"title": composition["title"], "origin": "extracted", "rule": "recurring_composition", "contexts": [measured[0]["context_id"]],
                                       "selectors": [composition["selector"]], "occurrences": 1, "limits": [] if composition["image"] else ["Sem imagem de referência utilizável."]}
    model["layout"] = (legacy_hero + [c for c in found if not (legacy_hero and c["kind"] == "hero")] if found else layout)[:8]
    merged = {"icons": [i for c in measured for i in c["ui"]["layout"].get("icons", [])], "images": [i for c in measured for i in c["ui"]["layout"].get("images", [])]}
    model["icons"], model["brand_assets"] = F.icon_gallery(merged, evidence)
    model["motion"], model["motion_notes"] = F.motion_items(report)
    for example in model["motion"]:
        evidence[example["id"]] = {"title": "Movimento · " + example["effect"], "origin": "extracted", "rule": example["classification"], "contexts": [], "selectors": [],
                                   "occurrences": 1, "limits": [] if example["validation"] == "passed" else ["Validação temporal: " + example["validation"]]}
    durations, curves = F.timing_demos(lean)
    model["timing"] = {"durations": durations, "curves": curves}
    model["evidence"] = evidence
    model["files"] = ["tokens.css", "tokens.json", "tokens-inventory.json", "generation-report.json", "evidence.html"]
    model["summary"] = {"status": report["status"], "issues": len(report["issues"]), "tokens": len(lean), "values": inventory["total_values"]}
    model["issues"] = [i.get("message", i.get("code", "")) for i in report["issues"][:40]]
    model["issues"] += [p["message"] for p in (model.get("quality") or {}).get("pending", []) if p["message"] not in model["issues"]][:40]
    return model


def refresh(model, report):
    """Final status, issues and motion validation after the checks; nothing else of the model changes."""
    model["motion"], model["motion_notes"] = F.motion_items(report)
    for example in model["motion"]:
        entry = model["evidence"].setdefault(example["id"], {"title": "Movimento · " + example["effect"], "origin": "extracted", "rule": example["classification"],
                                                              "contexts": [], "selectors": [], "occurrences": 1})
        entry["limits"] = [] if example["validation"] == "passed" else ["Validação temporal: " + example["validation"]]
    model["summary"]["status"] = report["status"]
    model["summary"]["issues"] = len(report["issues"])
    model["issues"] = [i.get("message", i.get("code", "")) for i in report["issues"][:40]]
    model["issues"] += [p["message"] for p in (model.get("quality") or {}).get("pending", []) if p["message"] not in model["issues"]][:40]
    return model

def catalog_summary(model):
    """What the result card tells before the catalog is opened: extracted, derived and pending (FR-034)."""
    variants = [v for f in model["families"] for v in [*f["variants"], *f["more"]]]
    states = [s for v in variants if v["origin"] == "extracted" for s in v["states"]]
    quality = model.get("quality") or {}
    return {"extracted_components": sum(v["origin"] == "extracted" for v in variants), "derived_components": sum(v["origin"] == "derived" for v in variants),
            "derived_states": sum(s["origin"] == "derived" for s in states), "tokens": model["summary"]["tokens"],
            "pending": len(model["issues"]), "omitted": len(model.get("omitted", [])),
            "corrected": len(quality.get("fixed", []))}
