"""Layout, icons, brand and motion for the catalog model (US4). Pure functions over what the page measured."""
import hashlib
import re
from html import escape

from .families import clean_svg
from .images import usable_image
from .lean_tokens import spacing_base, to_px
from .model import stable_id

KINDS = {"header": "Cabeçalho", "hero": "Abertura", "grid": "Grade", "split": "Duas colunas", "stack": "Coluna única", "footer": "Rodapé"}
DRAWABLE = re.compile(r"<(path|circle|rect|line|polyline|polygon|ellipse|text)\b", re.I)
MAX_ICONS, MAX_COMPOSITIONS = 48, 6


def container_of(layout):
    """The centred content width that most blocks share, or None for pages that fill the window."""
    found = (layout or {}).get("container")
    return {"width": found["width"], "max_width": found.get("max_width"), "count": found["count"], "window": found["window"]} if found else None


def space_rule(lean):
    """8 or 4 when the consolidated spacing steps really follow a base; None otherwise."""
    steps = [{"value": t["value"], "weight": 1} for t in lean if t["role"].startswith("space.")]
    return spacing_base(steps) if len(steps) >= 3 else None


def compositions(layout, package, cache):
    """Recurring compositions with a schema drawn from the measured boxes and the real picture beside it."""
    out = []
    for item in (layout or {}).get("compositions", [])[:MAX_COMPOSITIONS]:
        children = [{k: round(min(1, max(0, c[k])), 3) for k in ("x", "y", "w", "h")} for c in item["children"][:12]]
        out.append({"id": stable_id("composition", item["kind"], item["columns"], item["selector"]), "kind": item["kind"],
                    "title": KINDS.get(item["kind"], "Composição") + ((" · %d colunas" % item["columns"]) if item["kind"] in ("grid", "split") else ""),
                    "columns": item["columns"], "schema": children, "ratio": item.get("ratio"), "image": usable_image(package, item.get("image"), cache),
                    "selector": item["selector"], "text": (item.get("text") or "")[:160], "mode": item.get("mode"), "width": item["width"], "height": item["height"]})
    return out


def with_presentation(markup, colour, fill, stroke, stroke_width):
    """The cleaned SVG lost class and style; give its root the computed colour so it draws like the original."""
    attrs = {"color": colour, "fill": fill, "stroke": stroke, "stroke-width": stroke_width}
    present = "".join(" %s=\"%s\"" % (k, escape(v, quote=True)) for k, v in attrs.items()
                      if v and v not in ("none",) and not re.search(r"[<>\"']|url\(", v) and (" " + k + "=") not in markup[:markup.find(">") + 1])
    if fill == "none" and " fill=" not in markup[:markup.find(">") + 1]:
        present += ' fill="none"'
    return markup.replace("<svg", "<svg" + present, 1)


def icon_gallery(layout, evidence):
    """Icons without repetition by content, and the brand mark(s), kept apart from the components."""
    seen, icons, brand = {}, [], []
    for raw in (layout or {}).get("icons", []):
        markup = clean_svg(raw.get("svg"))
        if not markup or not DRAWABLE.search(markup):
            continue
        key = hashlib.sha256(re.sub(r"\s+", " ", re.sub(r'\s(?:width|height)="[^"]*"', "", markup)).encode()).hexdigest()[:20]
        if key in seen:
            seen[key]["count"] += raw.get("count", 1)
            continue
        entry = {"id": stable_id("icon", key), "markup": with_presentation(markup, raw.get("color"), raw.get("fill"), raw.get("stroke"), raw.get("stroke_width")),
                 "width": raw.get("w"), "height": raw.get("h"), "count": raw.get("count", 1), "brand": bool(raw.get("brand")), "selector": raw.get("selector")}
        seen[key] = entry
        (brand if entry["brand"] else icons).append(entry)
    for raw in (layout or {}).get("images", []):
        src = raw.get("src") or ""
        if not src.startswith("ds-assets/") or any(b.get("src") == src for b in brand):
            continue
        brand.append({"id": stable_id("brand", src), "src": src, "alt": (raw.get("alt") or "")[:80], "width": raw.get("w"), "height": raw.get("h"), "count": 1,
                      "selector": raw.get("selector")})
    icons, brand = icons[:MAX_ICONS], brand[:6]
    for item in [*icons, *brand]:
        evidence[item["id"]] = {"title": "Marca" if item in brand else "Ícone", "origin": "extracted", "rule": "inline_svg" if item.get("markup") else "local_image",
                                "contexts": [], "selectors": [item["selector"]] if item.get("selector") else [], "occurrences": item["count"], "limits": [],
                                "code": item.get("markup") or ""}
    return icons, brand


def motion_items(report):
    """Feature 004 examples as the catalog shows them: order and statuses come from the report."""
    items = []
    for example in report.get("motion_examples", []):
        items.append({"id": stable_id("motion", example["effect_id"]), "effect": example["effect_id"], "classification": example["classification"],
                      "state": example["context"]["state_id"], "validation": example.get("validation", {}).get("status", "not_run"),
                      "html": example["html_path"], "static": list(example.get("static_refs", []))})
    notes = [{"effect": e["effect_id"], "reason": e["reason"]} for e in report.get("motion_evidence", [])]
    return items, notes


def timing_demos(lean):
    """Durations and curves of the site, ordered, each with the token that carries it."""
    durations = [{"token": t["css_name"], "value": t["value"]} for t in lean if t["role"].startswith("duration.")]
    curves = [{"token": t["css_name"], "value": t["value"]} for t in lean if t["role"].startswith("ease.")]
    return durations, curves


def breakpoint_ruler(lean):
    """Consolidated breakpoints in order, with their position on a ruler that ends at the largest one."""
    points = sorted(((to_px(t["value"]) or 0, t) for t in lean if t["role"].startswith("breakpoint.") and to_px(t["value"])), key=lambda p: p[0])
    top = points[-1][0] if points else 1
    return [{"token": t["css_name"], "value": t["value"], "pixels": round(value), "position": round(value / top * 100, 1)} for value, t in points]
