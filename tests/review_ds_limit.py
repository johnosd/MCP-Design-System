"""Revisão do limite sem LLM (feature 005, T050).

Gera as quatro capturas do aceite em .cache/ds-limit/review/ (o acervo e as capturas não mudam), mede SC-001 a SC-012
e monta a folha NeoReader × antes × depois. Não faz parte da suíte: demora alguns minutos e usa o disco.

    uv run --locked python tests/review_ds_limit.py [--sites verdant portfolio ...] [--determinism all|none|<site>] [--no-sheet]
"""
import argparse
import asyncio
import hashlib
import html
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from bs4 import BeautifulSoup  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

from website_downloader.design_system import quality  # noqa: E402
from website_downloader.design_system.api import GenerationOptions, generate_design_system  # noqa: E402
from website_downloader.design_system.identity import colour_distance, parse_colour  # noqa: E402

REVIEW = ROOT / ".cache/ds-limit/review"
BASELINE = ROOT / ".cache/ds-limit/baseline/out"
NEO = ROOT / "design-system/new/NeoReader/design_system.html"
SITES = {"verdant": ("verdant-saas-21.aura.build-2", "verdant-saas-21.aura.build"), "visual": ("visual-collaborat.aura.build-2", "visual-collaborat.aura.build"),
         "netflix": ("media.netflix.com-both", "media.netflix.com"), "portfolio": ("minimal-product-designer-portfolio.aura.build_work", "minimal-product-designer-portfolio.aura.build")}
BASE_FAMILIES = {"button", "badge", "field", "choice", "tabs", "card", "list", "table", "modal", "notice", "dropdown", "empty", "loader"}
LIVE_ALWAYS, LIVE_MOST = {"button", "link", "field"}, {"card", "nav", "list", "grid"}
INTERNAL = re.compile(r"nth-child|html\s>|local_computed|:nth|\bdata-ds-|[a-z]+-[0-9a-f]{12,}")
FILES = ("design-system.html", "evidence.html", "catalog-model.json", "tokens.json", "tokens.css", "tokens-inventory.json")
LIMIT_SECONDS = 300


def generate(folder, site, label):
    started = time.time()
    result = generate_design_system(GenerationOptions(ROOT / "sites" / site), output_root=REVIEW / folder / "out", cache_dir=REVIEW / folder / "cache")
    seconds = round(time.time() - started, 1)
    print("  %s %s: %s em %.1f s" % (label, folder, result.status, seconds), flush=True)
    return result, seconds


def tokens_check(out):
    tokens = json.loads((out / "tokens.json").read_text(encoding="utf-8"))["tokens"]
    names = [t["css_name"] for t in tokens]
    return {"total": len(tokens), "ok_limit": len(tokens) <= 150, "unique_names": len(set(names)) == len(names),
            "unique_role_value": len({(t["role"], t["value"]) for t in tokens}) == len(tokens),
            "opaque_names": [n for n in names if not re.fullmatch(r"--[a-z]+(?:-[a-z0-9]+)+", n) or re.search(r"[0-9a-f]{12,}", n)]}


def theme_check(model, site):
    """Light or dark: the catalog against the capture's own screenshot (the user confirms the match visually in T053)."""
    from PIL import Image, ImageStat
    shots = sorted((ROOT / "sites" / site / "screenshots").rglob("*.png"), key=lambda p: ("diff" in p.name, "offline" in p.name, "mobile" in p.name, p.name))
    out = {"scheme": model["identity"]["scheme"], "background": model["identity"]["background"], "accent": model["identity"]["accent"],
           "accent_reason": model["identity"]["accent_reason"], "reference": shots[0].name if shots else None}
    if shots:
        with Image.open(shots[0]) as image:
            small = image.convert("RGB").resize((64, 64))
            mean = ImageStat.Stat(small).mean
        out["reference_luminance"] = round(sum(mean) / 3 / 255, 3)
        bg = parse_colour(model["identity"]["background"])
        out["scheme_matches_reference"] = (model["identity"]["scheme"] == "dark") == (out["reference_luminance"] < .5) if bg else None
    return out


def families_check(model):
    live, reasons = {}, []
    for family in model["families"]:
        extracted = [v for v in [*family["variants"], *family["more"]] if v["origin"] == "extracted"]
        if not extracted:
            continue
        ok = [v for v in extracted if v["states"] and v["states"][0].get("html") and not v["states"][0].get("image")]
        live[family["id"]] = {"extracted": len(extracted), "live": len(ok), "share": round(len(ok) / len(extracted), 2)}
        reasons += [{"family": family["id"], "variant": v["label"], "reason": v["states"][0].get("image_reason") or "sem HTML"} for v in extracted if v not in ok]
    wrong = [f for f, i in live.items() if (f in LIVE_ALWAYS and i["share"] < 1) or (f in LIVE_MOST and i["share"] < .9)]
    states = {f["id"]: sum(1 for v in f["variants"] if v["origin"] == "extracted" for s in v["states"] if s["origin"] == "extracted" and s["name"] != "default") for f in model["families"]}
    return {"live": live, "below_target": wrong, "exceptions": reasons, "extracted_states": {k: v for k, v in states.items() if v},
            "base_present": sorted(BASE_FAMILIES - {f["id"] for f in model["families"]}) == []}


def text_check(out):
    soup = BeautifulSoup((out / "design-system.html").read_text(encoding="utf-8"), "html.parser")
    for node in soup.find_all(["style", "script", "template", "iframe"]):
        node.decompose()
    text = soup.get_text(" ")
    evidence = {n["id"] for n in BeautifulSoup((out / "evidence.html").read_text(encoding="utf-8"), "html.parser").select("[id]")}
    items = BeautifulSoup((out / "design-system.html").read_text(encoding="utf-8"), "html.parser").select("[data-ds-item]")
    without = [i.get("id") for i in items if not i.select_one("a[data-evidence]") or i.select_one("a[data-evidence]")["href"].split("#")[-1] not in evidence]
    return {"internal_text": sorted(set(INTERNAL.findall(text)))[:10], "items": len(items), "items_without_evidence": without[:10]}


def browser_check(out):
    """The catalog as a reader sees it, in 1440 and 390: what quality.py measures plus the duplicates by picture."""
    measured, shots = asyncio.run(quality._measure((out / "design-system.html").as_uri(), out, 120, True))
    result = {"viewports": {}, "duplicates": 0}
    model = json.loads((out / "catalog-model.json").read_text(encoding="utf-8"))
    result["duplicates"] = len(quality.find_duplicates(model, shots))
    for data in measured:
        empty = [s["item"] for s in data["samples"] if s["origin"] == "extracted" and (s["empty"] or s["broken"])]
        result["viewports"][data["width"]] = {
            "scroll_width": data["scroll"], "fits": data["scroll"] <= data["width"] + 1, "sideways": data["sideways"], "hero_overlaps": data["hero_overlaps"],
            "empty_or_broken": empty, "broken_pictures": [p["src"] for p in data["pictures"] if p["broken"]], "low_contrast_extracted": sum(len(s["low"]) for s in data["samples"]),
            "low_contrast_derived": sum(len(s["derived_low"]) for s in data["samples"]), "interface_contrast": data["chrome"][:5], "external": data["external"], "errors": data["errors"]}
    return result


def determinism(site, first_out):
    again, _ = generate("repeat", site, "repetição")
    if not again.output_dir:
        return {"identical": False, "different": ["geração falhou"]}
    different = [name for name in FILES if (first_out / name).read_bytes() != (again.output_dir / name).read_bytes()]
    assets = lambda base: sorted(p.relative_to(base).as_posix() for p in (base / "ds-assets").glob("*"))
    if assets(first_out) != assets(again.output_dir):
        different.append("ds-assets")
    return {"identical": not different, "different": different}


def shoot(page, target, height, clip_from=0):
    page.evaluate("() => document.querySelectorAll('img[loading]').forEach(i => { i.loading = 'eager' })")
    total = page.evaluate("document.documentElement.scrollHeight")
    for y in range(0, total, 800):  # lazy images only load near the viewport
        page.evaluate("y => scrollTo(0, y)", y)
        page.wait_for_timeout(40)
    page.evaluate("scrollTo(0, 0)")
    try:
        page.wait_for_function("() => Array.from(document.images).every(i => i.complete)", timeout=15000)
    except Exception:
        pass
    width = page.evaluate("innerWidth")
    top = min(clip_from, max(0, total - 400))
    page.screenshot(path=str(target), type="jpeg", quality=72, full_page=True, timeout=120000,
                    clip={"x": 0, "y": top, "width": width, "height": max(100, min(height, total - top))})


def sheet(results, only):
    folder = REVIEW / "shots"
    folder.mkdir(parents=True, exist_ok=True)
    slices = {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        def take(name, path, width, height, section=None):
            if not path.is_file():
                return None
            page = browser.new_page(viewport={"width": width, "height": 900})
            try:
                page.goto(path.as_uri(), wait_until="load")
                page.wait_for_timeout(200)
                start = page.evaluate("id => { const e = id && document.getElementById(id); return e ? e.getBoundingClientRect().top + scrollY : null }", section)
                total = page.evaluate("document.documentElement.scrollHeight")
                target = folder / name
                shoot(page, target, height, int(start if start is not None else (0 if section is None else total * .35)))
                return "shots/" + name
            except Exception as error:
                print("  foto falhou:", name, str(error)[:100])
                return None
            finally:
                page.close()
        slices["neo"] = [take("neo-top.jpg", NEO, 1440, 2400), take("neo-mid.jpg", NEO, 1440, 2400, "")]
        for key, row in results.items():
            site, base = SITES[key]
            out = row["out"]
            slices[key] = {"before": [take(key + "-before-top.jpg", BASELINE / base / "design-system.html", 1440, 2400),
                                      take(key + "-before-mid.jpg", BASELINE / base / "design-system.html", 1440, 2400, "")],
                           "after": [take(key + "-after-top.jpg", out / "design-system.html", 1440, 2400),
                                     take(key + "-after-components.jpg", out / "design-system.html", 1440, 2400, "components"),
                                     take(key + "-after-layout.jpg", out / "design-system.html", 1440, 2400, "layout")],
                           "mobile": take(key + "-after-390.jpg", out / "design-system.html", 390, 2400)}
        browser.close()
    img = lambda src, label: '<figure><img src="%s" alt="%s" loading="lazy"><figcaption>%s</figcaption></figure>' % (src, html.escape(label), html.escape(label)) if src else ""
    body = '<h2>Referência: NeoReader</h2><div class="row">' + "".join(img(s, "NeoReader") for s in slices["neo"]) + "</div>"
    for key, row in results.items():
        s = slices[key]
        body += "<h2>%s</h2><p>%s · %.1f s · %d tokens · %s</p>" % (html.escape(key), html.escape(row["status"]), row["seconds"], row["tokens"]["total"], html.escape(row["theme"]["scheme"] + " " + row["theme"]["accent"]))
        body += '<div class="row">' + "".join(img(x, "antes") for x in s["before"]) + "</div>"
        body += '<div class="row">' + "".join(img(x, "depois") for x in s["after"]) + img(s["mobile"], "depois · 390 px") + "</div>"
    (REVIEW / "sheet.html").write_text('<!doctype html><meta charset="utf-8"><title>Revisão sem LLM</title><style>body{font:14px system-ui;margin:24px;background:#16181d;color:#e8eaf0}'
                                       '.row{display:flex;gap:12px;overflow-x:auto;margin:0 0 20px;align-items:flex-start}figure{margin:0;flex:none}img{width:560px;border:1px solid #3a3f4b}'
                                       'figcaption{font-size:12px;color:#9aa0ae}</style>' + body, encoding="utf-8")


def summarize(results):
    lines = ["# Revisão sem LLM", "", "| Captura | Estado | Tempo | Tokens | Tema | Abertura/conteúdo | 1440 | 390 | Duplicatas | Determinismo |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for key, r in results.items():
        wide, narrow = r["browser"]["viewports"].get(1440, {}), r["browser"]["viewports"].get(390, {})
        det = r.get("determinism")
        lines.append("| %s | %s | %.1f s | %d | %s | %s | %s | %s | %d | %s |" % (
            key, r["status"], r["seconds"], r["tokens"]["total"], r["theme"]["scheme"] + " · " + r["theme"]["accent"], "vazias/quebradas: %d" % len(wide.get("empty_or_broken", [])),
            "cabe" if wide.get("fits") else "CORTA", "cabe" if narrow.get("fits") else "CORTA", r["browser"]["duplicates"],
            "igual" if det and det["identical"] else ("não medido" if det is None else "DIFERE: " + ", ".join(det["different"]))))
    (REVIEW / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sites", nargs="*", default=list(SITES), choices=list(SITES))
    parser.add_argument("--determinism", default="portfolio", help="all, none ou o nome de uma captura")
    parser.add_argument("--no-sheet", action="store_true")
    args = parser.parse_args()
    REVIEW.mkdir(parents=True, exist_ok=True)
    results = {}
    for key in args.sites:
        site, _ = SITES[key]
        print(key, flush=True)
        result, seconds = generate("out-" + key, site, key)
        if not result.output_dir:
            results[key] = {"status": "error", "seconds": seconds, "out": None}
            continue
        out = result.output_dir
        report = json.loads(result.report_path.read_text(encoding="utf-8"))
        model = json.loads((out / "catalog-model.json").read_text(encoding="utf-8"))
        row = {"status": result.status, "seconds": seconds, "within_limit": seconds <= LIMIT_SECONDS, "out": out, "tokens": tokens_check(out), "theme": theme_check(model, site),
               "families": families_check(model), "text": text_check(out), "browser": browser_check(out), "quality": report.get("quality"),
               "issues": sorted({i["code"] for i in report["issues"]}), "omitted": model.get("omitted", [])}
        if args.determinism in ("all", key):
            row["determinism"] = determinism(site, out)
        results[key] = row
    ok = {k: v for k, v in results.items() if v["out"]}
    (REVIEW / "report.json").write_text(json.dumps({k: {**v, "out": str(v["out"]) if v["out"] else None} for k, v in results.items()}, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    if ok:
        summarize(ok)
        if not args.no_sheet:
            sheet(ok, args.sites)
    print((REVIEW / "summary.md").read_text(encoding="utf-8") if ok else "nenhuma captura gerada")


if __name__ == "__main__":
    main()
