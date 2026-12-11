"""Scheme, background, text and accents of what a page really shows (logic/identity-and-tokens.md)."""
import math

from .identity import (CHROMATIC, DISTINCT_ACCENT, SAME_COLOUR, choose_contexts, chroma, colour_distance, contrast_ratio,
                       from_oklab, group_colours, lightness, parse_colour, to_css)

TEXT_ROLES = ("text", "control-text", "link-text")
# First tier with chromatic candidates gives the main accent; later tiers add distinct hues.
ACCENT_TIERS = (("background-color", ("control-bg",)), ("color", ("link-text",)), ("border-color", ("control-border",)),
                ("background-color", ("bg",)), ("color", ("text", "control-text")), ("border-color", ("border",)))
SEMANTIC = (("success", 145), ("warning", 85), ("danger", 27))


def merge_uses(contexts):
    """Sum the measured uses of the content contexts; one entry per property/value/role."""
    merged = {}
    for context in contexts:
        for use in (context.get("ui") or {}).get("uses", []):
            key = (use["property"], use["value"], use["role"])
            entry = merged.setdefault(key, {"property": use["property"], "value": use["value"], "role": use["role"],
                                            "area": 0, "count": 0, "interactive": 0})
            for field in ("area", "count", "interactive"):
                entry[field] += use[field]
    return sorted(merged.values(), key=lambda u: (u["property"], u["role"], u["value"]))


def weighted(uses, prop, roles, field="area"):
    return [{"value": u["value"], "weight": u[field] or u["count"]} for u in uses if u["property"] == prop and u["role"] in roles]


def pick_text(candidates, background):
    # Opaque colours lead: a translucent white used for secondary copy must not become "the" text colour.
    groups = sorted(group_colours(candidates), key=lambda g: (g["colour"][3] < .95, -g["weight"], g["value"]))
    for group in groups:
        if contrast_ratio(group["colour"], background) >= 4.5:
            return group, groups
    return (max(groups, key=lambda g: contrast_ratio(g["colour"], background)) if groups else None), groups


def derive_semantic(accent_chroma, background, scheme):
    """Success/warning/danger from the page's own lightness and chroma, adjusted to contrast 4.5."""
    chroma_value = min(.18, max(.12, accent_chroma))
    result = {}
    for name, hue in SEMANTIC:
        light = .78 if scheme == "dark" else .5
        step = .02 if scheme == "dark" else -.02
        colour = None
        for _ in range(30):
            rgb = from_oklab((light, chroma_value * math.cos(math.radians(hue)), chroma_value * math.sin(math.radians(hue))))
            colour = (*rgb, 1.0)
            if contrast_ratio(colour, background) >= 4.5:
                break
            light = min(.95, max(.2, light + step))
        result[name] = to_css(colour)
    return result


def resolve_identity(contexts):
    """Identity of the page's content contexts; None when nothing was measured."""
    chosen = choose_contexts(contexts)
    by_id = {c["context_id"]: c for c in contexts}
    content = [by_id[i] for i in chosen["content"] if (by_id[i].get("ui") or {}).get("paint")]
    if not content:
        return None
    uses = merge_uses(content)
    primary = content[0]["ui"]
    surfaces = primary["paint"]["surfaces"]
    element = [{"value": s["color"], "weight": s["area"]} for s in surfaces if s["source"] == "element"]
    image_weight = sum(s["area"] for s in surfaces if s["source"] != "element")
    groups = group_colours(element)
    text_uses = weighted(uses, "color", TEXT_ROLES)
    origin = "measured"
    if groups and sum(g["weight"] for g in groups) >= image_weight:
        background, background_value = groups[0]["colour"], groups[0]["value"]
    else:
        # Image or gradient dominates: the text colour tells the scheme; the nearest real surface is the base.
        total = sum(u["weight"] for u in text_uses) or 1
        parsed = [(parse_colour(u["value"]), u["weight"]) for u in text_uses]
        text_light = sum(lightness(c) * w for c, w in parsed if c) / total
        want_dark = text_light > .6
        pool = group_colours(element + weighted(uses, "background-color", ("bg",)))
        match = [g for g in pool if (lightness(g["colour"]) < .5) == want_dark]
        if match:
            background, background_value = match[0]["colour"], match[0]["value"]
        else:
            background_value = "rgb(16, 16, 16)" if want_dark else "rgb(250, 250, 250)"
            background, origin = parse_colour(background_value), "derived"
    scheme = "dark" if lightness(background) < .5 else "light"
    text, text_groups = pick_text(text_uses, background)
    if text is None:
        value = "rgb(245, 245, 245)" if scheme == "dark" else "rgb(17, 17, 17)"
        text = {"value": value, "colour": parse_colour(value), "weight": 0, "values": [value], "derived": True}
    near_bg = lambda g: colour_distance(g["colour"], background) < SAME_COLOUR
    accents = []
    for prop, roles in ACCENT_TIERS:
        for group in group_colours(weighted(uses, prop, roles)):
            if chroma(group["colour"]) < CHROMATIC or near_bg(group):
                continue
            if all(colour_distance(group["colour"], a["colour"]) > DISTINCT_ACCENT for a in accents):
                accents.append(group)
    accents = sorted(accents, key=lambda g: g["colour"][3] < .9)[:6]  # stable: tier order is kept inside each kind
    neutral = not accents
    accent = accents[0] if accents else text
    control_text = group_colours(weighted(uses, "color", ("control-text",)))
    # The text the site really puts on its controls wins when it is at least large-text legible (3:1).
    on_accent = next((g for g in control_text if contrast_ratio(g["colour"], accent["colour"]) >= 3), None)
    if on_accent is None:
        best = max([text["colour"], background, (0, 0, 0, 1.0), (1, 1, 1, 1.0)], key=lambda c: contrast_ratio(c, accent["colour"]))
        on_accent = {"value": to_css(best), "colour": best, "weight": 0, "values": [to_css(best)], "derived": True}
    keep = lambda groups, drop=(): [g for g in groups if not near_bg(g)
                                    and all(colour_distance(g["colour"], d["colour"]) >= SAME_COLOUR for d in drop)]
    surface_groups = keep(group_colours(weighted(uses, "background-color", ("bg",)) + element), [accent])[:4]
    border_groups = keep(group_colours(weighted(uses, "border-color", ("border", "control-border"), "count")))[:3]
    texts = [text] + [g for g in text_groups if g is not text and colour_distance(g["colour"], text["colour"]) >= SAME_COLOUR
                      and not near_bg(g) and contrast_ratio(g["colour"], background) >= 3][:3]
    return {"scheme": scheme, "primary_context": chosen["primary"], "contexts": chosen, "background": background_value,
            "background_colour": background, "background_origin": origin,
            "text": text, "texts": texts, "accent": accent, "accents": accents,
            "accent_reason": "neutral" if neutral else "measured", "on_accent": on_accent,
            "surfaces": surface_groups, "borders": border_groups,
            "semantic": derive_semantic(.14 if neutral else chroma(accent["colour"]), background, scheme),
            "backdrop": primary.get("backdrop"), "uses": uses, "content_contexts": [c["context_id"] for c in content]}
