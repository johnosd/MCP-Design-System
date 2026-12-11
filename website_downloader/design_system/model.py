"""Deterministic catalog model: every presentation decision lives here, never in HTML."""
import json
from pathlib import Path

SCHEMA_VERSION = 1
SECTIONS = {"identity": dict, "typography": dict, "palette": list, "scales": dict, "families": list,
            "layout": list, "icons": list, "brand_assets": list, "motion": list, "evidence": dict}


def canonical_json(value):
    """Same data, same bytes: sorted keys, no NaN, no platform newline."""
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False, indent=1) + "\n"


def stable_id(prefix, *parts):
    from .extract import stable
    return prefix + "-" + stable(list(parts))[:16]


def new_model(site_key, brand):
    return {"schema_version": SCHEMA_VERSION, "site_key": site_key, "brand": brand,
            **{name: kind() for name, kind in SECTIONS.items()}}


def check_model(value):
    if not isinstance(value, dict) or value.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("Modelo do catálogo incompatível; gere o design system novamente.")
    if not isinstance(value.get("site_key"), str) or not isinstance(value.get("brand"), str):
        raise ValueError("Modelo do catálogo sem identidade.")
    for name, kind in SECTIONS.items():
        if not isinstance(value.get(name), kind):
            raise ValueError("Modelo do catálogo inválido: " + name)
    return value


def write_model(path, model):
    Path(path).write_bytes(canonical_json(check_model(model)).encode("utf-8"))


def read_model(path):
    return check_model(json.loads(Path(path).read_text(encoding="utf-8")))

# ------------------------------------------------------------------ optional LLM layer (feature 005, US5)
LAYER_KINDS = ("names", "curation", "critique", "components")
VARIANT_LIMIT = 8


def layer_is_active(layer):
    return bool(layer) and any(layer.get("enabled", {}).get(k) for k in LAYER_KINDS)


def variants_of(family):
    return [*family["variants"], *family["more"]]


def place(family, keep, demoted):
    """Rebuild variants/more from an ordered list of variants and the ones sent to the back."""
    keep = list(keep)
    if not keep and demoted:
        keep, demoted = [demoted[0]], demoted[1:]
    family["variants"], family["more"] = keep[:VARIANT_LIMIT], keep[VARIANT_LIMIT:] + list(demoted)


def apply_layer(model, layer):
    """The model as the reader sees it with the accepted, enabled suggestions applied. Pure: the stored model is untouched.

    Without a layer, or with every kind off, the result equals the model, so the rendered bytes are the deterministic ones.
    """
    if not layer_is_active(layer):
        return model
    import copy
    out = copy.deepcopy(model)
    enabled = layer["enabled"]
    families = {f["id"]: f for f in out["families"]}
    items = sorted((i for i in layer["items"] if enabled.get(i["kind"])), key=lambda i: LAYER_KINDS.index(i["kind"]))
    notes = []
    for item in items:
        kind, value, target = item["kind"], item["value"], item.get("target") or ""
        kind_of, _, ident = target.partition(":")
        if kind == "names":
            if kind_of == "family" and ident in families:
                family = families[ident]
                family["label"], family["description"] = value.get("label", family["label"]), value.get("description", family["description"])
                family["llm"] = True
            elif kind_of == "variant":
                for family in out["families"]:
                    for variant in variants_of(family):
                        if variant["id"] == ident:
                            variant["label"], variant["llm"] = value.get("label", variant["label"]), True
        elif kind == "curation" and kind_of == "family" and ident in families:
            family = families[ident]
            pool = {v["id"]: v for v in variants_of(family)}
            demote = [pool[i] for i in value.get("demote", []) if i in pool]
            first = [pool[i] for i in value.get("order", []) if i in pool and pool[i] not in demote]
            rest = [v for v in variants_of(family) if v not in first and v not in demote]
            place(family, first + rest, demote)
            family["llm"] = True
        elif kind == "critique":
            if "note" in value:
                notes.append(value["note"])
                continue
            params = value.get("params", {})
            found = next(((f, v) for f in out["families"] for v in variants_of(f) if v["id"] == params.get("variant")), None)
            if not found:
                continue
            family, variant = found
            if value["fix"] == "stage_surface":
                colour = next((c["value"] for g in out["palette"] for c in g["items"] if c["token"] == params.get("surface")), None)
                if colour:
                    variant["stage"], variant["llm"] = colour, True
            elif value["fix"] == "feature_variant":
                place(family, [variant] + [v for v in variants_of(family) if v is not variant and v not in family["more"]],
                      [v for v in family["more"] if v is not variant])
            elif value["fix"] == "demote_variant":
                place(family, [v for v in family["variants"] if v is not variant], [*(v for v in family["more"] if v is not variant), variant])
        elif kind == "components":
            identifier = stable_id("variant", value["family"], "llm", item["id"])
            sample = {"name": "default", "origin": "llm", "html": '<div data-ds-root>' + value["html"] + "</div>", "css": value["css"],
                      "image": None, "image_reason": None, "interactive": False}
            variant = {"id": identifier, "label": value["label"], "origin": "llm", "rule": "llm_component", "stage": out["identity"]["background"], "states": [sample],
                       "occurrences": 0, "contexts": [], "selectors": [], "issue": None, "featured": True}
            out["families"].append({"id": value["family"], "label": value["label"], "description": "Componente proposto pela camada opcional de LLM.",
                                    "base": False, "variants": [variant], "more": [], "llm": True})
            out["evidence"][identifier] = {"title": value["label"], "origin": "llm", "rule": "llm_component", "contexts": [], "selectors": [], "occurrences": 0,
                                           "limits": ["Proposto por LLM e validado só por lista permitida; revise antes de usar."], "code": sample["html"], "css": value["css"]}
    out["llm_notes"] = notes
    return out
