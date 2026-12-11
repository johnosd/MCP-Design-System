"""Evidence page: everything the catalog leaves out of the reading flow, one anchor per item."""
import html as htmllib

esc = lambda value: htmllib.escape(str(value), quote=True)
CSS = ("body{margin:0;font:15px/1.55 system-ui,-apple-system,'Segoe UI',sans-serif;background:#fff;color:#16181d}main{max-width:980px;margin:auto;padding:32px 24px 80px}"
       "h1{font-size:30px}h2{font-size:18px;margin:0 0 6px}section{border-top:1px solid #d9dce3;padding:18px 0;scroll-margin-top:12px}section:target{background:#f4f6fb}"
       "dl{display:grid;grid-template-columns:150px 1fr;gap:4px 16px;margin:8px 0}dt{color:#5a6070;font-size:13px}dd{margin:0;overflow-wrap:anywhere}"
       "code,pre{font:12px/1.5 ui-monospace,Consolas,monospace}pre{background:#f1f3f8;padding:10px;overflow:auto;border-radius:6px;white-space:pre-wrap}"
       ".tag{font-size:11px;border:1px solid #b8bdc9;border-radius:999px;padding:1px 8px;margin-left:8px}a{color:#1b4fd6}")
ORIGINS = {"extracted": "Extraído", "derived": "Derivado", "llm": "LLM"}


def ordered_ids(model):
    ids = ["hero"] + [r["id"] for r in model["typography"]["scale"]]
    ids += [i["id"] for g in model["palette"] for i in g["items"]]
    ids += [v["id"] for f in model["families"] for v in [*f["variants"], *f["more"]]]
    ids += ["foundation-container"] + [c["id"] for c in model["layout"]] + ["scale-" + k for k in sorted(model["scales"])]
    ids += [i["id"] for i in model.get("brand_assets", [])] + [i["id"] for i in model.get("icons", [])] + [m["id"] for m in model.get("motion", [])]
    return [i for i in ids if i in model["evidence"]]


def render_evidence_html(model, layer=None):
    sections = ""
    for identifier in ordered_ids(model):
        e = model["evidence"][identifier]
        rows = [("Regra", e.get("rule")), ("Contextos", ", ".join(e.get("contexts") or [])), ("Seletores", "; ".join(e.get("selectors") or [])),
                ("Ocorrências", e.get("occurrences")), ("Token", e.get("token")), ("Valores", ", ".join(e.get("values") or [])),
                ("Origem dos estados", "; ".join(k + ": " + {"captured": "capturado na interação", "declared": "declarado nas regras locais do CSS"}.get(v, v)
                                                  for k, v in sorted((e.get("state_basis") or {}).items()))),
                ("Estados derivados", "; ".join(e.get("derived_states") or [])),
                ("Evidências", ", ".join(e.get("evidence_ids") or [])), ("Arquivos", ", ".join(e.get("files") or [])),
                ("Limitações", "; ".join(e.get("limits") or []))]
        listing = "".join("<dt>" + esc(k) + "</dt><dd>" + esc(v) + "</dd>" for k, v in rows if v not in (None, "", []))
        code = ("<details><summary>HTML e CSS da amostra</summary><pre>" + esc(e["code"]) + "</pre><pre>" + esc(e.get("css", "")) + "</pre></details>") if e.get("code") else ""
        sections += ('<section id="' + esc(identifier) + '"><h2>' + esc(e["title"]) + '<span class="tag">' + esc(ORIGINS.get(e["origin"], e["origin"])) + "</span></h2><dl>"
                     + listing + "</dl>" + code + "</section>")
    issues = "".join("<li>" + esc(m) + "</li>" for m in model.get("issues", []))
    issues += "".join("<li>Fora da leitura principal: " + esc(o["family"]) + " · " + esc(o["label"]) + " (" + esc(o["reason"]) + ")</li>" for o in model.get("omitted", []))
    quality = model.get("quality") or {}
    issues += "".join("<li>Corrigido na autoverificação: " + esc(f["message"]) + "</li>" for f in quality.get("fixed", []))
    if layer:
        accepted = "".join("<li>Aceito · " + esc(i["kind"]) + " · " + esc(i["id"]) + ("" if layer["enabled"].get(i["kind"]) else " (desligado)") + "</li>" for i in layer["items"])
        refused = "".join("<li>Recusado · " + esc(r["kind"]) + " · " + esc(r["id"]) + ": " + esc(r["reason"]) + "</li>" for r in layer["rejected"])
        notes = "".join("<li>Crítica de LLM: " + esc(n) + "</li>" for n in model.get("llm_notes", []))
        sections += '<section id="llm"><h2>Camada de LLM<span class="tag">LLM</span></h2><ul>' + accepted + refused + notes + "</ul></section>"
    sections += ('<section id="limits"><h2>Limites e verificações</h2><p>Estado: ' + esc(model["summary"]["status"]) + "; " + str(model["summary"]["issues"])
                 + " registros.</p><ul>" + issues + "</ul></section>")
    return ('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Evidências — '
            + esc(model["brand"]) + "</title><style>" + CSS + '</style></head><body><main><p><a href="design-system.html">← Voltar ao catálogo</a></p><h1>Evidências · '
            + esc(model["brand"]) + "</h1><p>Origem, regra e limites de cada item do catálogo. Valores extraídos vêm da captura local; derivados são calculados pelas regras do gerador.</p>"
            + sections + "</main></body></html>")
