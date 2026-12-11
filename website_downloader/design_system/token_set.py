"""Lean tokens by role plus the full inventory (logic/identity-and-tokens.md §4-5)."""
import re
from collections import defaultdict

from . import lean_tokens as L
from .identity import colour_distance, group_colours, parse_colour, to_css
from .page_identity import resolve_identity, weighted

LIMIT = 150
KIND_ORDER = ("observed", "local_computed", "declared", "derived")
COLOURS = re.compile(r"#[0-9a-fA-F]{3,8}\b|(?:rgb|hsl)a?\([^()]*\)")
WEIGHTS = {"100": "thin", "200": "extralight", "300": "light", "400": "regular", "500": "medium", "600": "semibold",
           "700": "bold", "800": "extrabold", "900": "black"}


def colour_key(value):
    parsed = parse_colour(value)
    return (to_css(parsed), round(parsed[3], 2)) if parsed else value


class Index:
    """Raw tokens by value, so every lean token can cite where its value was found."""
    def __init__(self, raw):
        self.by_value, self.by_colour = defaultdict(list), defaultdict(list)
        for token in raw:
            self.by_value[token["value"]].append(token)
            if token["category"] in ("colors", "borders", "shadows") or parse_colour(token["value"]):
                self.by_colour[colour_key(token["value"])].append(token)

    def find(self, values, colour=False):
        found = {}
        for value in values:
            for token in (self.by_colour[colour_key(value)] if colour else self.by_value[value]):
                found[token["id"]] = token
        return list(found.values())


def uses_from_tokens(raw):
    """Measured-like uses from observed/local tokens, for captures inspected without page measurements."""
    uses = defaultdict(lambda: {"area": 0, "count": 0, "interactive": 0})

    def add(prop, value, role, weight):
        entry = uses[(prop, value, role)]
        entry["area"] += weight
        entry["count"] += 1
    for token in raw:
        if token["kind"] not in ("observed", "local_computed"):
            continue
        prop, value, weight = token["property"], token["value"], max(1, len(token["evidence_ids"]))
        if prop == "color":
            add("color", value, "text", weight)
        elif prop == "background-color":
            add("background-color", value, "bg", weight)
        elif prop.startswith("border-") and "radius" not in prop and COLOURS.search(value):
            add("border-color", COLOURS.search(value)[0], "border", weight)
        elif prop in ("font-size", "font-weight", "font-family", "line-height", "letter-spacing"):
            add(prop, value, "type", weight)
        elif re.match(r"(padding|margin)-|gap$", prop) and (L.to_px(value) or 0) > 0:
            add("space", value, "space", weight)
        elif prop == "border-radius":
            add("border-radius", value.split(" ")[0], "radius", weight)
        elif prop == "box-shadow" and value != "none":
            add("box-shadow", value, "shadow", weight)
    return [{"property": p, "value": v, "role": r, **e} for (p, v, r), e in sorted(uses.items())]


def identity_for(contexts, raw, theme):
    """Measured identity, or one assembled from tokens when the inspector gave no measurements."""
    identity = resolve_identity(contexts)
    if identity:
        return identity, True
    uses = uses_from_tokens(raw)
    context = {"context_id": "tokens/desktop/initial/main", "page_id": "tokens", "mode": "desktop", "state_id": "initial",
               "frame_id": "main", "ui": {"content": {}, "uses": uses,
                                          "paint": {"total": 1, "surfaces": [{"source": "element", "color": theme["background"], "area": 1}]}}}
    return resolve_identity([context]), False


def build_token_set(identity, raw, ui_evidence, measured):
    """Return (lean tokens, inventory). Order: colours, type, space, shape, motion, layout."""
    index, uses, tokens = Index(raw), identity["uses"], {}
    base_evidence = set(ui_evidence) or set(next((t["evidence_ids"] for t in raw if t["kind"] in ("observed", "local_computed")), ()))

    def put(role, prop, value, category, *, members=(), colour=False, kind=None, origin="extracted", rule=None, evidence=()):
        name = "--" + role.replace(".", "-")
        found = index.find(members or [value], colour) if origin == "extracted" else []
        ids = sorted({e for t in found for e in t["evidence_ids"]} | set(evidence) | (base_evidence if measured and origin == "extracted" else set()))
        if not ids or name in tokens:
            return
        strongest = min((t["kind"] for t in found), key=KIND_ORDER.index, default="local_computed" if origin == "extracted" else "derived")
        item = {"id": re.sub(r"[^a-z0-9]+", "-", role), "css_name": name, "role": role, "category": category, "property": prop,
                "value": value, "kind": kind or strongest, "origin": origin, "evidence_ids": ids}
        if rule:
            item["rule"] = rule
        tokens[name] = item

    background = identity["background"]
    bg_group = {"values": [background]} if identity["background_origin"] == "measured" else None
    put("color.bg", "background-color", background, "colors", members=bg_group["values"] if bg_group else (), colour=True,
        origin="extracted" if bg_group else "derived", rule=None if bg_group else "scheme_from_text")
    for i, group in enumerate(identity["surfaces"]):
        put("color.surface" + ("" if i == 0 else "-" + str(i + 1)), "background-color", group["value"], "colors", members=group["values"], colour=True)
    for i, group in enumerate(identity["texts"]):
        derived = group.get("derived")
        put("color.text" + ("" if i == 0 else "-" + str(i + 1)), "color", group["value"], "colors", members=group["values"], colour=True,
            origin="derived" if derived else "extracted", rule="readable_text" if derived else None, evidence=base_evidence if derived else ())
    for i, group in enumerate(identity["borders"]):
        put("color.border" + ("" if i == 0 else "-" + str(i + 1)), "border-color", group["value"], "colors", members=group["values"], colour=True)
    accent_evidence = {e for g in identity["accents"][:1] for t in index.find(g["values"], True) for e in t["evidence_ids"]}
    neutral = identity["accent_reason"] == "neutral"
    for i, group in enumerate(identity["accents"] or [identity["accent"]]):
        put("color.accent" + ("" if i == 0 else "-" + str(i + 1)), "color", group["value"], "colors", members=group["values"], colour=True,
            origin="derived" if neutral else "extracted", rule="neutral_page_uses_text" if neutral else None,
            evidence=base_evidence if neutral else ())
    on = identity["on_accent"]
    put("color.on-accent", "color", on["value"], "colors", members=on["values"], colour=True,
        origin="derived" if on.get("derived") else "extracted", rule="best_contrast_on_accent" if on.get("derived") else None,
        evidence=(accent_evidence | base_evidence) if on.get("derived") else ())
    for name, value in identity["semantic"].items():
        put("color." + name, "color", value, "colors", origin="derived", rule="semantic_hue_from_page_lightness",
            evidence=accent_evidence | base_evidence | {e for t in index.find([background], True) for e in t["evidence_ids"]})
    # typography
    families = group_by_value(weighted(uses, "font-family", ("type",)))
    named = {}
    for value, weight in families[:4]:
        low = value.lower()
        kind = "mono" if "mono" in low or "courier" in low else "serif" if "serif" in low and "sans-serif" not in low.replace("sans serif", "sans-serif") else "sans"
        named[kind] = named.get(kind, 0) + 1
        put("font." + kind + ("" if named[kind] == 1 else "-" + str(named[kind])), "font-family", value, "typography", members=[value])
    sizes = L.consolidate(weighted(uses, "font-size", ("type",)), **L.TEXT)
    body = next(iter(group_by_value(weighted(uses, "font-size", ("type",)))), ("16px", 0))[0]
    for name, group in L.name_text_steps(sizes, body):
        put("text." + name, "font-size", group["value"], "typography", members=group["values"])
    present = {v for v, _ in group_by_value(weighted(uses, "font-weight", ("type",)))}
    for value in sorted(present, key=lambda v: int(v) if v.isdigit() else 0):
        if value in WEIGHTS:
            put("weight." + WEIGHTS[value], "font-weight", value, "typography", members=[value])
    for i, group in enumerate(L.consolidate(weighted(uses, "line-height", ("type",)), limit=5, absolute=.5, relative=0)):
        put("leading." + str(i + 1), "line-height", group["value"], "typography", members=group["values"])
    for i, group in enumerate(L.consolidate(weighted(uses, "letter-spacing", ("type",)), limit=3, absolute=.1, relative=0)):
        put("tracking." + str(i + 1), "letter-spacing", group["value"], "typography", members=group["values"])
    # space and shape
    space = L.consolidate(weighted(uses, "space", ("space",), "count"), **L.SPACE)
    for i, group in enumerate(space):
        put("space." + str(i + 1), "padding", group["value"], "spacing", members=group["values"])
    radii = L.consolidate(weighted(uses, "border-radius", ("radius",), "count"), **L.RADIUS)
    steps = iter(L.name_steps([g for g in radii if g["size"] < 999]))
    for group in radii:
        name = "full" if group["size"] >= 999 else next(steps)[0]
        put("radius." + name, "border-radius", group["value"], "borders", members=group["values"])
    for i, group in enumerate(L.consolidate(weighted(uses, "border-width", ("border-width",), "count"), limit=3, absolute=.5, relative=0)):
        put("border." + str(i + 1), "border-width", group["value"], "borders", members=group["values"])
    shadows = [v for v, _ in group_by_value(weighted(uses, "box-shadow", ("shadow",), "count"))[:4]]
    for (name, _), value in zip(L.name_steps(sorted(shadows, key=blur)), sorted(shadows, key=blur)):
        put("shadow." + name, "box-shadow", value, "shadows", members=[value])
    # motion
    for i, group in enumerate(L.consolidate(weighted(uses, "transition-duration", ("motion",), "count"), size=L.to_ms, **L.DURATION)):
        put("duration." + str(i + 1), "transition-duration", group["value"], "motion", members=group["values"])
    for i, (value, _) in enumerate(group_by_value(weighted(uses, "transition-timing-function", ("motion",), "count"))[:3]):
        put("ease." + str(i + 1), "transition-timing-function", value, "motion", members=[value])
    # layout: declared breakpoints
    points, point_evidence = defaultdict(int), defaultdict(set)
    for token in raw:
        if token["kind"] != "declared":
            continue
        for match in re.finditer(r"@media[^/]*?\((?:min|max)-width:\s*(\d+(?:\.\d+)?)(px|em|rem)\)", token.get("scope", "")):
            points[match[1] + match[2]] += 1
            point_evidence[match[1] + match[2]].update(token["evidence_ids"])
    groups = L.consolidate([{"value": v, "weight": w} for v, w in points.items()], **L.BREAKPOINT)
    for name, group in L.name_steps(groups, "sm"):
        put("breakpoint." + name, "width", group["value"], "layout", members=group["values"],
            evidence={e for v in group["values"] for e in point_evidence[v]})
    ordered = list(tokens.values())[:LIMIT]
    return ordered, inventory(raw, ordered)


def group_by_value(uses):
    totals = defaultdict(float)
    for use in uses:
        totals[use["value"]] += use["weight"]
    return sorted(totals.items(), key=lambda kv: (-kv[1], kv[0]))


def blur(value):
    numbers = re.findall(r"-?\d*\.?\d+px", value)
    return float(numbers[2][:-2]) if len(numbers) > 2 else 0.0


def inventory(raw, lean):
    """Every value found, with where it was found; the lean tokens say which names point at it."""
    named = defaultdict(set)
    for token in lean:
        named[(token["property"], token["value"])].add(token["css_name"])
    grouped = {}
    for token in raw:
        entry = grouped.setdefault((token["property"], token["value"]), {
            "property": token["property"], "value": token["value"], "category": token["category"],
            "kinds": set(), "count": 0, "occurrences": []})
        entry["kinds"].add(token["kind"])
        entry["count"] += max(1, len(token["evidence_ids"]))
        if len(entry["occurrences"]) < 5:
            entry["occurrences"].append({"kind": token["kind"], "scope": token["scope"][:300], "evidence_ids": token["evidence_ids"][:5]})
    values = [{**e, "kinds": sorted(e["kinds"]), "css_names": sorted(named.get((e["property"], e["value"]), ()))}
              for e in sorted(grouped.values(), key=lambda e: (e["category"], e["property"], e["value"]))]
    return {"schema_version": 1, "total_values": len(values), "values": values}
