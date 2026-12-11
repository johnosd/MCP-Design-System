"""Short ordered scales made only of values that exist in the capture."""
import re

SPACE = {"limit": 12, "absolute": 1, "relative": .04}
TEXT = {"limit": 10, "absolute": .5, "relative": 0}
RADIUS = {"limit": 5, "absolute": 1, "relative": .04}
DURATION = {"limit": 4, "absolute": 10, "relative": .04}
BREAKPOINT = {"limit": 7, "absolute": 1, "relative": 0}


def to_px(value):
    match = re.fullmatch(r"(-?\d*\.?\d+)(px|rem|em)?", (value or "").strip().lower())
    if not match or (match[2] is None and float(match[1]) != 0):
        return None
    return float(match[1]) * (16 if match[2] in ("rem", "em") else 1)


def to_ms(value):
    match = re.fullmatch(r"(\d*\.?\d+)(ms|s)", (value or "").strip().lower())
    return float(match[1]) * (1000 if match[2] == "s" else 1) if match else None


def consolidate(uses, *, limit, absolute, relative, size=to_px):
    """Merge near values around the most used ones, keep the most used groups, order by size.

    uses: {"value": css, "weight": number}. Repetition adds weight, never extra steps.
    """
    totals = {}
    for use in uses:
        number = size(use["value"])
        if number is None:
            continue
        entry = totals.setdefault(use["value"], {"value": use["value"], "size": number, "weight": 0, "members": []})
        entry["weight"] += use.get("weight", 1)
        entry["members"].append(use)
    groups = []
    for entry in sorted(totals.values(), key=lambda e: (-e["weight"], e["size"], e["value"])):
        near = [g for g in groups if abs(g["size"] - entry["size"]) <= max(absolute, relative * max(g["size"], entry["size"])) + 1e-9]
        if near:
            target = min(near, key=lambda g: (abs(g["size"] - entry["size"]), g["size"], g["value"]))
            target["weight"] += entry["weight"]
            target["members"] += entry["members"]
            target["values"].append(entry["value"])
        else:
            groups.append({**entry, "members": list(entry["members"]), "values": [entry["value"]]})
    kept = sorted(groups, key=lambda g: (-g["weight"], g["size"], g["value"]))[:limit]
    return sorted(kept, key=lambda g: (g["size"], g["value"]))


def spacing_base(uses):
    """8 or 4 when at least 80% of the weighted use is a multiple; otherwise None."""
    sized = [(to_px(u["value"]), u.get("weight", 1)) for u in uses]
    sized = [(s, w) for s, w in sized if s and s > 0]
    total = sum(w for _, w in sized)
    for base in (8, 4):
        if total and sum(w for s, w in sized if abs(s / base - round(s / base)) < 1e-6) / total >= .8:
            return base
    return None


TEXT_BELOW = ("sm", "xs", "2xs", "3xs")


def name_text_steps(groups, base_value):
    """t-shirt names around the body size: ..., sm, base, lg, xl, 2xl, ..."""
    if not groups:
        return []
    base = min(range(len(groups)), key=lambda i: (abs(groups[i]["size"] - (to_px(base_value) or 16)), i))
    names = []
    for index in range(len(groups)):
        offset = index - base
        if offset == 0:
            name = "base"
        elif offset < 0:
            name = TEXT_BELOW[-offset - 1] if -offset <= len(TEXT_BELOW) else str(-offset - 1) + "xs"
        else:
            name = ("lg", "xl")[offset - 1] if offset <= 2 else str(offset - 1) + "xl"
        names.append(name)
    return list(zip(names, groups))


def name_steps(groups, prefix="sm"):
    """Ordered names for short scales, from sm upwards."""
    names = ["sm", "md", "lg", "xl", *(str(i) + "xl" for i in range(2, 20))]
    start = names.index(prefix)
    return list(zip(names[start:], groups))
