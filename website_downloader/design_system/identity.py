"""Pure colour and context rules. No browser, disk, domain, text or class heuristics."""
import math
import re

SAME_COLOUR = .02
DISTINCT_ACCENT = .08
CHROMATIC = .04
MODE_ORDER = ("desktop", "mobile", "unknown")
NAMED = {"black": (0, 0, 0, 1), "white": (1, 1, 1, 1), "transparent": (0, 0, 0, 0)}


def _number(text, scale=1.0):
    text = text.strip().lower()
    if text == "none":
        return 0.0
    if text.endswith("%"):
        return float(text[:-1]) / 100
    return float(text) / scale


def _linear(value):
    return value / 12.92 if value <= .04045 else ((value + .055) / 1.055) ** 2.4


def _gamma(value):
    return 12.92 * value if value <= .0031308 else 1.055 * max(value, 0) ** (1 / 2.4) - .055


def parse_colour(value):
    """CSS colour literal to sRGB (r, g, b, a) in 0..1; None when it is not a plain colour."""
    text = (value or "").strip().lower()
    if text in NAMED:
        return NAMED[text]
    if re.fullmatch(r"#(?:[0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})", text):
        digits = text[1:]
        if len(digits) < 5:
            digits = "".join(c * 2 for c in digits)
        parts = [int(digits[i:i + 2], 16) / 255 for i in range(0, len(digits), 2)]
        return tuple(parts) if len(parts) == 4 else (*parts, 1.0)
    match = re.fullmatch(r"(rgba?|hsla?|oklab|oklch|color)\(([^()]*)\)", text)
    if not match:
        return None
    name, body = match.groups()
    tokens = [t for t in re.split(r"[\s,/]+", body.strip()) if t]
    if name == "color":
        if not tokens or tokens.pop(0) != "srgb":
            return None
    if len(tokens) not in (3, 4):
        return None
    try:
        alpha = min(1, max(0, _number(tokens[3]))) if len(tokens) == 4 else 1.0
        if name in ("rgb", "rgba"):
            rgb = [_number(t, 255) for t in tokens[:3]]
        elif name == "color":
            rgb = [_number(t) for t in tokens[:3]]
        elif name in ("hsl", "hsla"):
            hue = float(re.sub(r"deg$", "", tokens[0])) % 360 / 360
            saturation, light = _number(tokens[1], 100), _number(tokens[2], 100)
            import colorsys
            rgb = list(colorsys.hls_to_rgb(hue, light, saturation))
        else:
            light = _number(tokens[0])
            if name == "oklch":
                chroma = float(tokens[1][:-1]) / 100 * .4 if tokens[1].endswith("%") else _number(tokens[1])
                hue = math.radians(float(re.sub(r"deg$", "", "0" if tokens[2] == "none" else tokens[2])))
                a, b = chroma * math.cos(hue), chroma * math.sin(hue)
            else:
                a, b = (float(t[:-1]) / 100 * .4 if t.endswith("%") else _number(t) for t in tokens[1:3])
            rgb = from_oklab((light, a, b))
    except ValueError:
        return None
    return (*(min(1.0, max(0.0, c)) for c in rgb), alpha)


def to_css(colour):
    return "rgb(" + ", ".join(str(int(round(min(1, max(0, c)) * 255))) for c in colour[:3]) + ")"


def to_oklab(colour):
    r, g, b = (_linear(c) for c in colour[:3])
    l = (.4122214708 * r + .5363325363 * g + .0514459929 * b) ** (1 / 3)
    m = (.2119034982 * r + .6806995451 * g + .1073969566 * b) ** (1 / 3)
    s = (.0883024619 * r + .2817188376 * g + .6299787005 * b) ** (1 / 3)
    return (.2104542553 * l + .793617785 * m - .0040720468 * s,
            1.9779984951 * l - 2.428592205 * m + .4505937099 * s,
            .0259040371 * l + .7827717662 * m - .808675766 * s)


def from_oklab(lab):
    light, a, b = lab
    l = (light + .3963377774 * a + .2158037573 * b) ** 3
    m = (light - .1055613458 * a - .0638541728 * b) ** 3
    s = (light - .0894841775 * a - 1.291485548 * b) ** 3
    return [min(1, max(0, _gamma(c))) for c in (
        4.0767416621 * l - 3.3077115913 * m + .2309699292 * s,
        -1.2684380046 * l + 2.6097574011 * m - .3413193965 * s,
        -.0041960863 * l - .7034186147 * m + 1.707614701 * s)]


def colour_distance(first, second):
    return math.dist(to_oklab(first), to_oklab(second))


def chroma(colour):
    return math.hypot(*to_oklab(colour)[1:])


def lightness(colour):
    return to_oklab(colour)[0]


def composite(colour, backdrop):
    """Flatten a translucent colour over an opaque backdrop."""
    alpha = colour[3]
    return (*(colour[i] * alpha + backdrop[i] * (1 - alpha) for i in range(3)), 1.0)


def contrast_ratio(foreground, background):
    """WCAG ratio; a translucent foreground is flattened over the background first."""
    if foreground[3] < 1:
        foreground = composite(foreground, background)
    def luminance(colour):
        return sum(_linear(c) * w for c, w in zip(colour, (.2126, .7152, .0722)))
    light, dark = sorted((luminance(foreground), luminance(background)), reverse=True)
    return (light + .05) / (dark + .05)


def group_colours(uses, threshold=SAME_COLOUR):
    """Merge visually equal colours; the published value is always the most used real one.

    uses: {"value": css, "weight": number, ...}. Input order never changes the result.
    """
    totals = {}
    for use in uses:
        colour = parse_colour(use["value"])
        if colour is None or colour[3] == 0:
            continue
        entry = totals.setdefault(use["value"], {"value": use["value"], "colour": colour, "weight": 0, "members": []})
        entry["weight"] += use.get("weight", 1)
        entry["members"].append(use)
    groups = []
    for entry in sorted(totals.values(), key=lambda e: (-e["weight"], e["value"])):
        near = [g for g in groups if abs(g["colour"][3] - entry["colour"][3]) <= .02
                and colour_distance(g["colour"], entry["colour"]) < threshold]
        if near:
            target = min(near, key=lambda g: (colour_distance(g["colour"], entry["colour"]), g["value"]))
            target["weight"] += entry["weight"]
            target["members"] += entry["members"]
            target["values"].append(entry["value"])
        else:
            groups.append({**entry, "members": list(entry["members"]), "values": [entry["value"]]})
    return sorted(groups, key=lambda g: (-g["weight"], g["value"]))


def choose_contexts(contexts):
    """Content document per page/mode, hosting shells and the primary context.

    A document only hosts another when that child fills most of the viewport and
    holds more text. Missing measurements keep the main document.
    """
    groups = {}
    pages = {}
    for context in contexts:
        pages.setdefault(context.get("page_id"), len(pages))
        if context.get("state_id") != "initial":
            continue
        groups.setdefault((context.get("page_id"), context.get("mode")), []).append(context)
    chosen, shells = {}, set()
    for key, members in groups.items():
        content = lambda c: (c.get("ui") or {}).get("content") or {}
        ordered = sorted(members, key=lambda c: c["context_id"])
        current = next((c for c in ordered if c.get("frame_id") == "main"), ordered[0])
        seen = {current["context_id"]}
        while True:
            children = [c for c in ordered if c["context_id"] not in seen
                        and c.get("parent_id") == current.get("frame_id")
                        and content(c).get("frame_cover", 0) >= .6
                        and content(c).get("text_chars", 0) > content(current).get("text_chars", 0)]
            if not children:
                break
            shells.add(current["context_id"])
            current = max(children, key=lambda c: (content(c)["text_chars"], content(c)["frame_cover"]))
            seen.add(current["context_id"])
        chosen[key] = current["context_id"]
    rank = lambda key: (pages[key[0]], MODE_ORDER.index(key[1]) if key[1] in MODE_ORDER else len(MODE_ORDER), str(key[1]))
    ordered = [chosen[key] for key in sorted(chosen, key=rank)]
    return {"primary": ordered[0] if ordered else None, "content": ordered, "shells": sorted(shells)}
