"""Formal language of a site and the derived part of the catalog (logic/derivation-and-quality.md §1-2).

Extracted always wins (I-05): derivation only adds families, hierarchies and states that the capture lacks,
using nothing but the site's own tokens and measurements (I-06). Every derived value carries its rule.
"""
import re
from collections import Counter

from . import base_components as base
from .families import LABELS, DESCRIPTIONS, ORDER, hierarchy, px, render_tree
from .identity import colour_distance, contrast_ratio, from_oklab, parse_colour, to_css, to_oklab
from .lean_tokens import to_ms
from .model import stable_id

HOVER_SHIFT, ACTIVE_SHIFT = .06, .10
MIN_TEXT = 4.5
DISABLED_OPACITY = ".45"
STATE_RULES = {"hover": "luminosity_shift_.06", "active": "luminosity_shift_.10", "focus": "outline_2px_contrast_3", "disabled": "opacity_.45_no_pointer"}
STATE_FAMILIES = {"button": ("hover", "active", "focus", "disabled"), "link": ("hover", "focus"), "field": ("focus", "disabled")}
SAFE = re.compile(r"^[^{};<>\\]*$")
HIERARCHY_KEY = {"Primário": "primary", "Secundário": "secondary", "Contorno": "outline", "Discreto": "ghost"}


# ------------------------------------------------------------------ colour helpers
def rgba(colour, alpha):
    return "rgba(%d, %d, %d, %s)" % (*(round(c * 255) for c in colour[:3]), format(alpha, "g"))


def mix(first, second, share):
    """sRGB interpolation, like color-mix(in srgb, first share%, second)."""
    return (*(first[i] * share + second[i] * (1 - share) for i in range(3)), 1.0)


def shift(colour, delta, against=None):
    """Move lightness in OKLab by delta, in the direction that keeps more contrast with `against`."""
    light, a, b = to_oklab(colour)
    options = [(*from_oklab((min(1.0, max(0.0, light + sign * delta)), a, b)), 1.0) for sign in (1, -1)]
    if against is None:
        return options[0] if light < .5 else options[1]
    return max(options, key=lambda c: (round(contrast_ratio(against, c), 3), c == options[1]))


def ensure_contrast(colour, backdrops, target):
    """Same hue and chroma, lightness moved away from the backdrops until `target` is reached."""
    if all(contrast_ratio(colour, bg) >= target for bg in backdrops):
        return colour
    light, a, b = to_oklab(colour)
    dark_page = sum(to_oklab(bg)[0] for bg in backdrops) / len(backdrops) < .6
    for step in range(1, 51):
        candidate = (*from_oklab((min(1.0, max(0.0, light + (step * .02 if dark_page else -step * .02))), a, b)), 1.0)
        if all(contrast_ratio(candidate, bg) >= target for bg in backdrops):
            return candidate
    return (1.0, 1.0, 1.0, 1.0) if dark_page else (0.0, 0.0, 0.0, 1.0)


def readable_on(colour, fill, target=4.5):
    """The site's text colour moved until it reads on `fill`; on mid tones, where one direction can run out, plain black or white."""
    moved = ensure_contrast(colour, [fill], target)
    if contrast_ratio(moved, fill) >= target:
        return moved
    return max(((0.0, 0.0, 0.0, 1.0), (1.0, 1.0, 1.0, 1.0)), key=lambda c: contrast_ratio(c, fill))


def safe(value):
    return isinstance(value, str) and bool(value) and bool(SAFE.match(value)) and "url(" not in value.lower()


# ------------------------------------------------------------------ formal language
def commonest(values, default=None):
    counts = Counter(v for v in values if v is not None)
    if not counts:
        return default
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]


def exemplars(families, names):
    return [(v, v["_node"]) for f in families if f["id"] in names for v in f["variants"] if v["origin"] == "extracted" and v.get("_node")]


def language(families, identity, lean):
    """corner, edge, density, emphasis and motion: from extracted variants first, tokens second, then a plain default."""
    tokens = {t["role"]: t for t in lean}
    controls = exemplars(families, {"button", "field", "badge", "choice"})
    surfaces = exemplars(families, {"card", "list", "table", "nav"})
    rules, language = {}, {}

    def weighted(items, getter):
        out = []
        for variant, node in items:
            value = getter(node["tree"]["style"])
            out += [value] * max(1, min(variant.get("occurrences") or 1, 20)) if value is not None else []
        return out

    radius = commonest(weighted(controls, lambda s: px(s.get("border-top-left-radius"))))
    rules["corner_control"] = "extracted_controls"
    if radius is None:
        sizes = sorted(px(t["value"]) for t in lean if t["role"].startswith("radius.") and px(t["value"]) is not None)
        radius = sizes[len(sizes) // 2] if sizes else 0
        rules["corner_control"] = "radius_tokens" if sizes else "no_radius_evidence"
    surface = commonest(weighted(surfaces, lambda s: px(s.get("border-top-left-radius"))))
    rules["corner_surface"] = "extracted_surfaces"
    if surface is None:
        steps = sorted(px(t["value"]) for t in lean if t["role"].startswith("radius.") and px(t["value"]) is not None and px(t["value"]) < 999)
        surface = radius if radius < 999 else (steps[-1] if steps else 16)
        rules["corner_surface"] = "control_corner" if radius < 999 else ("largest_radius_token" if steps else "pill_controls_soft_surface")
    if surface >= 999:
        surface, rules["corner_surface"] = 16, "pill_surfaces_soft_corner"
    language["corner"] = {"control": radius, "surface": surface}

    shadows = [t for t in lean if t["role"].startswith("shadow.")]
    shadowed = [n for _, n in surfaces if (n["tree"]["style"].get("box-shadow") or "none") != "none"]
    bordered = [n for _, n in surfaces if (px(n["tree"]["style"].get("border-top-width")) or 0) > 0]
    if surfaces:
        edge = "shadow" if len(shadowed) * 2 >= len(surfaces) and shadowed else "border" if bordered else "fill"
        rules["edge"] = "extracted_surfaces"
    elif shadows:
        edge, rules["edge"] = "shadow", "shadow_tokens"
    elif any(t["role"].startswith(("border.", "color.border")) for t in lean):
        edge, rules["edge"] = "border", "border_tokens"
    else:
        edge, rules["edge"] = "border", "default_hairline"
    language["edge"] = edge
    language["shadow"] = (shadows[len(shadows) // 2]["css_name"] if shadows else None)

    body = px(tokens["text.base"]["value"]) if "text.base" in tokens else None
    sizes = weighted(controls, lambda s: px(s.get("font-size")))
    fs = body or commonest(sizes) or 16
    pad_y = commonest(weighted(controls, lambda s: px(s.get("padding-top"))))
    pad_x = commonest(weighted(controls, lambda s: px(s.get("padding-left"))))
    rules["density"] = "extracted_controls"
    if not pad_y or not pad_x:
        pad_y, pad_x, rules["density"] = round(fs * .6), round(fs * 1.2), "font_size_proportion"
    language["density"] = {"font_size": fs, "pad_y": pad_y, "pad_x": pad_x}

    weight = commonest(weighted(controls, lambda s: s.get("font-weight")))
    transform = commonest(weighted(controls, lambda s: s.get("text-transform")))
    tracking = commonest(weighted(controls, lambda s: s.get("letter-spacing")))
    line = commonest(weighted(controls, lambda s: px(s.get("line-height"))))
    language["emphasis"] = {"weight": weight or "400", "transform": transform or "none",
                            "tracking": tracking if tracking not in (None, "normal") and safe(tracking) else "normal",
                            "line_height": round(line / fs, 2) if line and fs and .9 <= line / fs <= 2.5 else 1.5}
    rules["emphasis"] = "extracted_controls" if controls else "plain_default"
    fonts = [t for t in lean if t["role"].startswith("font.")]
    control_font = commonest(weighted(controls, lambda s: s.get("font-family")))
    font = next((t for t in fonts if control_font and t["value"] == control_font), fonts[0] if fonts else None)
    language["font"] = font["css_name"] if font else None

    durations = sorted((t for t in lean if t["role"].startswith("duration.") and to_ms(t["value"])), key=lambda t: to_ms(t["value"]))
    eases = [t for t in lean if t["role"].startswith("ease.")]
    language["motion"] = {"duration": durations[0]["css_name"] if durations else None, "ease": eases[0]["css_name"] if eases else None}
    rules["motion"] = "duration_tokens" if durations else "no_transition"
    border = sorted((t for t in lean if t["role"].startswith("border.") and px(t["value"])), key=lambda t: px(t["value"]))
    language["border_width"] = border[0]["css_name"] if border else None
    language["rules"] = rules
    return language


# ------------------------------------------------------------------ variables of the components
def component_vars(lang, identity, lean):
    """[(name, value, rule)] — CSS variables the base components read. Token references when the token exists."""
    by_role = {t["role"]: t for t in lean}
    ref = lambda role, literal: "var(" + by_role[role]["css_name"] + ")" if role in by_role else literal
    bg, text = parse_colour(identity["background"]), parse_colour(identity["text"]["value"])
    accent, on_accent = parse_colour(identity["accent"]["value"]), parse_colour(identity["on_accent"]["value"])
    usable = [(colour_distance(c, bg), g["value"], c) for g in identity["surfaces"] for c in [parse_colour(g["value"])]
              if c and c[3] >= .95 and contrast_ratio(c, bg) >= 1.03 and contrast_ratio(text, c) >= MIN_TEXT]
    surface_value, surface = (min(usable)[1], min(usable)[2]) if usable else (None, None)
    surface_rule = "surface_token" if surface and "color.surface" in by_role and parse_colour(by_role["color.surface"]["value"]) == surface else "site_surface" if surface else "text_mixed_into_background_6%"
    if not surface:
        surface = mix(text, bg, .06)
    surface_css = ref("color.surface", to_css(surface)) if surface_rule == "surface_token" else to_css(surface)
    pad = lang["density"]
    out = []

    def add(name, value, rule="site_token"):
        out.append(("--c-" + name, value, rule))

    panel = mix(text, bg, .05)  # the catalog's alternate bands (`--panel`); text drawn in the catalog must read there too
    muted = next((c for share in range(68, 101, 4) for c in [mix(text, bg, share / 100)]
                  if all(contrast_ratio(c, back) >= 4.5 for back in (bg, surface, panel))), text)
    strong = next((c for share in range(40, 101, 5) for c in [mix(text, bg, share / 100)] if contrast_ratio(c, bg) >= 3), text)
    focus = next((c for c in (accent, text) if contrast_ratio(c, bg) >= 3 and contrast_ratio(c, surface) >= 3), None) or ensure_contrast(accent, [bg, surface], 3)
    add("bg", ref("color.bg", to_css(bg)))
    add("text", ref("color.text", to_css(text)))
    add("muted", to_css(muted), "text_mixed_into_background_for_contrast_4.5")
    add("surface", surface_css, surface_rule)
    add("surface-hover", to_css(shift(surface, HOVER_SHIFT, text)), "luminosity_shift_.06")
    add("surface-active", to_css(shift(surface, ACTIVE_SHIFT, text)), "luminosity_shift_.10")
    add("line", ref("color.border", to_css(mix(text, bg, .18))) if "color.border" in by_role else to_css(mix(text, bg, .18)),
        "border_token" if "color.border" in by_role else "text_mixed_into_background_18%")
    add("line-strong", to_css(strong), "text_mixed_into_background_for_contrast_3")
    add("wash", rgba(text, .1), "text_at_10%")
    add("wash-strong", rgba(text, .16), "text_at_16%")
    add("scrim", rgba(bg, .72), "background_at_72%")
    add("accent", ref("color.accent", to_css(accent)))
    if contrast_ratio(on_accent, accent) >= MIN_TEXT:
        add("on-accent", ref("color.on-accent", to_css(on_accent)))
    else:
        better = max([text, bg, (0.0, 0.0, 0.0, 1.0), (1.0, 1.0, 1.0, 1.0)], key=lambda c: contrast_ratio(c, accent))
        on_accent = better
        add("on-accent", to_css(better), "best_contrast_on_accent_4.5")
    add("accent-text", to_css(ensure_contrast(accent, [bg, surface, panel], MIN_TEXT)), "accent_lightness_for_contrast_4.5")
    add("accent-hover", to_css(shift(accent, HOVER_SHIFT, on_accent)), "luminosity_shift_.06")
    add("accent-active", to_css(shift(accent, ACTIVE_SHIFT, on_accent)), "luminosity_shift_.10")
    add("focus", to_css(focus), "accent_or_text_with_contrast_3")
    add("ring-width", "2px", "focus_outline_2px")
    add("ring", "var(--c-ring-width) solid var(--c-focus)", "focus_outline_2px")
    add("ring-offset", "2px", "focus_outline_2px")
    for name in ("success", "warning", "danger"):
        colour = parse_colour(identity["semantic"].get(name, "")) or accent
        add(name, ref("color." + name, to_css(colour)), "semantic_token" if "color." + name in by_role else "semantic_hue_from_page_lightness")
        if name == "danger":
            add("danger-text", to_css(ensure_contrast(colour, [bg, surface], 4.5)), "danger_lightness_for_contrast_4.5")
    corner = lang["corner"]
    add("radius-control", ("999px" if corner["control"] >= 999 else "%gpx" % corner["control"]), lang["rules"]["corner_control"])
    add("radius-surface", "%gpx" % corner["surface"], lang["rules"]["corner_surface"])
    add("border-width", ref_token(lang["border_width"], "1px"), "border_token" if lang["border_width"] else "default_hairline")
    edge = lang["edge"]
    add("edge-border", "var(--c-border-width) solid var(--c-line)" if edge == "border" else "none", "edge_" + edge)
    add("edge-shadow", "var(" + lang["shadow"] + ")" if edge == "shadow" and lang["shadow"] else "none", "edge_" + edge)
    add("font", "var(" + lang["font"] + ")" if lang["font"] else 'system-ui,-apple-system,"Segoe UI",sans-serif', "font_token" if lang["font"] else "system_font")
    add("fs", "%gpx" % pad["font_size"], "body_text_token")
    add("lh", "%g" % lang["emphasis"]["line_height"], lang["rules"]["emphasis"])
    add("pad-y", "%gpx" % pad["pad_y"], lang["rules"]["density"])
    add("pad-x", "%gpx" % pad["pad_x"], lang["rules"]["density"])
    add("pad-card", "calc(var(--c-pad-x)*1.25)", lang["rules"]["density"])
    add("gap", "%gpx" % pad["pad_y"], lang["rules"]["density"])
    add("gap-sm", ".5em", lang["rules"]["density"])
    add("weight-body", "400", "plain_default")
    add("weight-ctl", lang["emphasis"]["weight"], lang["rules"]["emphasis"])
    add("weight-head", lang["emphasis"]["weight"] if lang["emphasis"]["weight"].isdigit() and int(lang["emphasis"]["weight"]) >= 500 else "600", lang["rules"]["emphasis"])
    add("transform", lang["emphasis"]["transform"], lang["rules"]["emphasis"])
    add("tracking", lang["emphasis"]["tracking"], lang["rules"]["emphasis"])
    motion = lang["motion"]
    add("duration", "var(" + motion["duration"] + ")" if motion["duration"] else "0s", lang["rules"]["motion"])
    add("ease", "var(" + motion["ease"] + ")" if motion["ease"] else "ease", lang["rules"]["motion"])
    add("loader-time", "1.2s", "loader_fixed_time")
    add("disabled", DISABLED_OPACITY, "opacity_.45_no_pointer")
    return out


def ref_token(name, literal):
    return "var(" + name + ")" if name else literal


# ------------------------------------------------------------------ derived states of extracted variants
def derived_states(family, variant, stage, lang, identity):
    """States the capture did not show, computed from the variant's own look (spec FR-020, FR-022)."""
    node = variant.get("_node")
    if not node or family not in STATE_FAMILIES:
        return []
    have = {s["name"] for s in variant["states"]}
    style = node["tree"]["style"]
    text = parse_colour(style.get("color", "")) or parse_colour(identity["text"]["value"])
    own = parse_colour(style.get("background-color", ""))
    fill = own if own and own[3] >= .5 else None
    backdrop = fill or parse_colour(stage) or parse_colour(identity["background"])
    out = []
    for name in STATE_FAMILIES[family]:
        if name in have:
            continue
        if name in ("hover", "active"):
            delta = HOVER_SHIFT if name == "hover" else ACTIVE_SHIFT
            if family == "link" and not fill:  # a link that carries its own fill is a button to the eye: the fill moves, not the text over the page
                override = {"color": to_css(ensure_contrast(shift(text, delta, parse_colour(stage)), [parse_colour(stage)], 4.5)),
                            "text-decoration-line": "underline"}
            else:
                override = {"background-color": to_css(shift(backdrop, delta, text))}
        elif name == "focus":
            ring = next((c for c in (text, parse_colour(identity["accent"]["value"])) if contrast_ratio(c, parse_colour(stage)) >= 3), None) \
                or ensure_contrast(text, [parse_colour(stage)], 3)
            override = {"outline": "2px solid " + to_css(ring), "outline-offset": "2px"}
        else:
            override = {"opacity": DISABLED_OPACITY, "pointer-events": "none"}
        if name != "disabled":  # a disabled control is exempt from the contrast rule; every other state we create must reach AA, even over a site control that does not (FR-027)
            now_fill = parse_colour(override.get("background-color", "")) or backdrop
            now_text = parse_colour(override.get("color", "")) or text
            if contrast_ratio(now_text, now_fill) < 4.5:
                override["color"] = to_css(readable_on(now_text, now_fill))
        tree = node["tree"]
        if name == "disabled":
            tree = {**tree, "attrs": {**tree.get("attrs", {}), **({"disabled": ""} if tree["tag"] in ("button", "input", "select", "textarea") else {"aria-disabled": "true"})}}
        html, css = render_tree(tree, overrides={"0": override}, interactive=False)
        out.append({"name": name, "origin": "derived", "html": html, "css": css, "image": None, "image_reason": None, "interactive": False, "rule": STATE_RULES[name]})
    return out


# ------------------------------------------------------------------ whole families
def build_variant(family, spec, css, stage, rule_values, evidence_ids):
    states = [{"name": s["name"], "label": s.get("label"), "origin": "derived", "html": s["html"], "css": css, "image": None, "image_reason": None,
               "interactive": bool(s.get("interactive"))} for s in spec["states"]]
    return {"id": stable_id("variant", family, "derived", spec["key"]), "label": spec["label"], "origin": "derived", "rule": spec["rule"],
            "stage": stage, "states": states, "occurrences": 0, "contexts": [], "selectors": [], "issue": None, "featured": True,
            "evidence_ids": evidence_ids, "values": rule_values}


def complete(families, identity, lean, evidence):
    """Add what is missing, in place. Returns the derivation record and the CSS variables for the catalog root."""
    lang = language(families, identity, lean)
    variables = component_vars(lang, identity, lean)
    stage = identity["background"]
    used = ("color.bg", "color.text", "color.accent", "color.on-accent")
    evidence_ids = sorted({e for t in lean if t["role"] in used for e in t["evidence_ids"]})
    lines = ["corner.control = %s" % (lang["corner"]["control"] if lang["corner"]["control"] < 999 else "pill"),
             "corner.surface = %gpx (%s)" % (lang["corner"]["surface"], lang["rules"]["corner_surface"]), "edge = " + lang["edge"],
             "density = %gpx %gpx (%s)" % (lang["density"]["pad_y"], lang["density"]["pad_x"], lang["rules"]["density"]),
             "emphasis = peso %s, caixa %s" % (lang["emphasis"]["weight"], lang["emphasis"]["transform"]), "motion = " + lang["rules"]["motion"]]
    by_id = {f["id"]: f for f in families}

    for family in families:
        for variant in [*family["variants"], *family["more"]]:
            if variant["origin"] != "extracted":
                continue
            extra = derived_states(family["id"], variant, variant["stage"], lang, identity)
            if extra:
                variant["states"].extend({k: v for k, v in s.items() if k != "rule"} for s in extra)
                evidence[variant["id"]]["derived_states"] = [s["name"] + ": " + s["rule"] for s in extra]
                evidence[variant["id"]]["evidence_ids"] = evidence_ids
    present_hierarchies = {HIERARCHY_KEY.get(hierarchy(v["_node"], identity)) for v in by_id["button"]["variants"] if v.get("_node")} if "button" in by_id else set()
    for family_id in base.ORDER:
        css = base.css_for(family_id)
        specs = base.MODELS[family_id]()
        if family_id in by_id:
            if family_id != "button":
                continue
            specs = [s for s in specs if s["hierarchy"] and s["key"] not in present_hierarchies]
            if not specs:
                continue
            target = by_id[family_id]
        else:
            target = {"id": family_id, "label": LABELS[family_id], "description": DESCRIPTIONS[family_id], "base": True, "variants": [], "more": []}
            families.append(target)
            by_id[family_id] = target
        for spec in specs:
            variant = build_variant(family_id, spec, css, stage, lines, evidence_ids)
            target["variants"].append(variant)
            evidence[variant["id"]] = {"title": target["label"] + " · " + variant["label"], "origin": "derived", "rule": variant["rule"], "contexts": [],
                                       "selectors": [], "occurrences": 0, "limits": [], "code": variant["states"][0]["html"], "css": variant["states"][0]["css"],
                                       "values": lines, "evidence_ids": evidence_ids}
    order = {name: i for i, name in enumerate(ORDER)}
    families.sort(key=lambda f: (order.get(f["id"], 99), f["id"]))
    record = {"language": {k: v for k, v in lang.items()}, "vars": [[n, v, r] for n, v, r in variables]}
    return record, variables


def theme_vars(lean, variables):
    """Everything the catalog root defines: the site's tokens, then the component variables."""
    out = [[t["css_name"], t["value"]] for t in lean if safe(t["value"]) and re.fullmatch(r"--[a-z0-9-]+", t["css_name"])]
    return out + [[n, v] for n, v, _ in variables if safe(v)]
