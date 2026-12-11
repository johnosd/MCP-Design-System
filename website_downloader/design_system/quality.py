"""Self-check of the catalog before it is published (logic/derivation-and-quality.md §5).

The catalog is opened at 1440 and 390 and measured as a reader would see it. What is wrong is corrected in the
MODEL, never in the HTML, and the catalog is rendered again. At most two passes; what is left becomes a pending item
with the id of the item it concerns (FR-017, FR-040).
"""
import asyncio
from pathlib import Path

from .identity import contrast_ratio, parse_colour

VIEWPORTS = (1440, 390)
MAX_PASSES = 2
MIN_CONTRAST = 4.5
SEVERE = {"runtime_error", "external_request", "page_overflow", "hero_overlap", "derived_contrast"}  # defects of the catalog itself: they make the result partial

MEASURE = r"""() => {
 const vw = innerWidth;
 const canvas = document.createElement('canvas'); canvas.width = canvas.height = 1;
 const ctx = canvas.getContext('2d', {willReadFrequently: true});
 const rgba = (value) => { ctx.clearRect(0, 0, 1, 1); ctx.fillStyle = '#000'; ctx.fillStyle = value; ctx.fillRect(0, 0, 1, 1);
   const d = ctx.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; };
 const lum = (c) => { const f = (v) => { v /= 255; return v <= .04045 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }; return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2]); };
 const blend = (top, bottom) => [0, 1, 2].map((i) => top[i] * top[3] + bottom[i] * (1 - top[3])).concat([1]);
 const up = (el) => el.parentElement || (el.getRootNode() instanceof ShadowRoot ? el.getRootNode().host : null);
 const background = (el) => { const layers = []; for (let n = el; n; n = up(n)) { const c = rgba(getComputedStyle(n).backgroundColor); if (c[3] > 0) { layers.push(c); if (c[3] > .999) break; } }
   let acc = layers.length && layers[layers.length - 1][3] > .999 ? layers.pop() : [255, 255, 255, 1];
   while (layers.length) acc = blend(layers.pop(), acc); return acc; };
 const faded = (el) => { for (let n = el; n; n = up(n)) if (Number(getComputedStyle(n).opacity) < 1) return true; return false; };
 const ratios = (root, skip) => { const out = [];
   for (const el of root.querySelectorAll('*')) {
     const own = Array.from(el.childNodes).filter((n) => n.nodeType === 3 && n.textContent.trim()).length;
     if (!own || !el.getClientRects().length || el.closest('[disabled],.is-disabled') || faded(el) || (skip && skip(el))) continue;
     const fg = rgba(getComputedStyle(el).color), bg = background(el), a = lum(blend(fg, bg)), b = lum(bg);
     out.push({ratio: (Math.max(a, b) + .05) / (Math.min(a, b) + .05), color: getComputedStyle(el).color, text: el.textContent.trim().slice(0, 40)}); }
   return out; };
 document.querySelectorAll('img[loading]').forEach((i) => { i.loading = 'eager'; });
 const samples = [];
 for (const host of document.querySelectorAll('[data-ds-sample]')) {
   if (!host.getClientRects().length) continue;
   const item = host.closest('.item[id]'), state = host.closest('[data-state]'), family = host.closest('[data-family]'), variant = host.closest('[data-variant]');
   const root = host.shadowRoot && host.shadowRoot.querySelector('[data-ds-root]'), rr = root ? root.getBoundingClientRect() : null;
   let empty = !root || rr.width < 2 || rr.height < 2;
   if (!empty) { const cs = getComputedStyle(root);
     const visual = root.textContent.trim() || root.querySelector('img,svg,input,textarea,select,progress,canvas,hr')
       || cs.backgroundColor !== 'rgba(0, 0, 0, 0)' || cs.backgroundImage !== 'none' || parseFloat(cs.borderTopWidth) > 0 || cs.boxShadow !== 'none';
     empty = !visual && !root.children.length; }
   const images = host.shadowRoot ? Array.from(host.shadowRoot.querySelectorAll('img')) : [];
   // What the sample draws, element by element: two samples with the same fingerprint cannot look different.
   const fingerprint = host.shadowRoot && state && state.dataset.state === 'default' && state.dataset.origin === 'extracted' ? Array.from(host.shadowRoot.querySelectorAll('*')).slice(0, 80).map((e) => {
     const cs = getComputedStyle(e), r = e.getBoundingClientRect();
     return [e.localName, Math.round(r.width), Math.round(r.height), cs.color, cs.backgroundColor, cs.backgroundImage === 'none' ? '' : cs.backgroundImage, cs.borderTopWidth, cs.borderTopColor,
       cs.borderTopLeftRadius, cs.fontSize, cs.fontWeight, cs.fontFamily, cs.textTransform, cs.boxShadow, cs.opacity, cs.display, Array.from(e.childNodes).filter((n) => n.nodeType === 3).map((n) => n.textContent.trim()).join(' ').slice(0, 60)].join('|'); }).join('\n') : null;
   const own = host.shadowRoot ? ratios(host.shadowRoot) : [], low = own.filter((r) => r.ratio < 4.5).map((r) => ({ratio: Math.round(r.ratio * 100) / 100, color: r.color, text: r.text}));
   samples.push({item: item && item.id, family: family && family.dataset.family, state: state && state.dataset.state, origin: state && state.dataset.origin,
     variant_origin: variant && variant.dataset.origin, fingerprint, empty, broken: images.some((i) => i.complete && !i.naturalWidth),
     low: state && state.dataset.origin === 'extracted' ? low : [], derived_low: state && state.dataset.origin === 'derived' ? low : [], w: Math.round(host.getBoundingClientRect().width)}); }
 const pictures = Array.from(document.querySelectorAll('main img, .hero img')).filter((i) => i.getClientRects().length)
   .map((i) => ({src: i.getAttribute('src'), broken: i.complete && !i.naturalWidth, item: (i.closest('.item[id]') || {}).id || null, hero: !!i.closest('.hero')}));
 const hero = Array.from(document.querySelectorAll('.hero-content > *')).map((e) => { const r = e.getBoundingClientRect(); return {tag: e.tagName + '.' + e.className, x: r.left, y: r.top, w: r.width, h: r.height}; });
 const overlaps = [];
 for (let i = 0; i < hero.length; i++) for (let j = i + 1; j < hero.length; j++) {
   const a = hero[i], b = hero[j], w = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x), h = Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y);
   if (w > 2 && h > 2) overlaps.push([a.tag, b.tag]); }
 const sideways = [];
 if (document.documentElement.scrollWidth > vw + 1) {
   const scrolls = (e) => { for (let n = e.parentElement; n && n !== document.body; n = n.parentElement) { const o = getComputedStyle(n).overflowX; if (o === 'auto' || o === 'scroll' || o === 'hidden') return true; } return false; };
   for (const e of document.querySelectorAll('body *')) { const r = e.getBoundingClientRect();
     if (r.right > vw + 1 && r.width > 0 && !scrolls(e) && !e.closest('[data-ds-sample]')) { sideways.push({tag: e.tagName + '.' + e.className, section: (e.closest('section[id]') || {}).id || null, right: Math.round(r.right)}); if (sideways.length >= 5) break; } } }
 const heroBackdrop = !!document.querySelector('.hero-bg');
 const chrome = ratios(document.body, (el) => !!el.closest('[data-ds-sample],.stage,.swatch,iframe,.glyph,.mark') || (heroBackdrop && !!el.closest('.hero')))
   .filter((r) => r.ratio < 4.5).slice(0, 20).map((r) => ({ratio: Math.round(r.ratio * 100) / 100, color: r.color, text: r.text}));
 return {width: vw, scroll: document.documentElement.scrollWidth, samples, pictures, hero_overlaps: overlaps, sideways, chrome};
}"""


def issue(code, message, *, item_id=None, viewport=None, **extra):
    return {"code": code, "message": message, "item_id": item_id, "viewport": viewport, **extra}


async def _measure(uri, package, seconds, with_duplicates=True):
    """Measure the catalog in each viewport. Returns (one dict per viewport, {item id: fingerprint of its default sample})."""
    from playwright.async_api import async_playwright
    findings = []
    async with asyncio.timeout(seconds):
        async with async_playwright() as pw:
            browser = await pw.chromium.launch()
            try:
                for width in VIEWPORTS:
                    context = await browser.new_context(viewport={"width": width, "height": 900})
                    external, errors, blocked = [], [], []

                    async def route(handler, external=external):
                        if handler.request.url.startswith(("file:", "data:", "blob:", "about:")):
                            await handler.continue_()
                        else:
                            external.append(handler.request.url)
                            await handler.abort()
                    await context.route("**/*", route)
                    try:
                        page = await context.new_page()
                        page.on("pageerror", lambda e, errors=errors: errors.append(str(e)[:160]))
                        # The policy in the page refuses outside resources before any request: its message is the proof.
                        page.on("console", lambda m, blocked=blocked: blocked.append(m.text[:200]) if m.type == "error" and "Content Security Policy" in m.text else None)
                        await page.goto(uri, wait_until="load")
                        await page.evaluate("() => document.fonts.ready.then(() => true)")
                        await page.wait_for_timeout(150)
                        data = await page.evaluate(MEASURE)
                        data["external"], data["errors"] = (external + blocked)[:5], errors[:5]
                        findings.append(data)
                    finally:
                        await context.close()
            finally:
                await browser.close()
    shots = {s["item"]: s["fingerprint"] for s in findings[0]["samples"] if s.get("fingerprint") and s["item"]} if with_duplicates and findings else {}
    return findings, shots


def locate(model, item_id):
    for family in model["families"]:
        for pool in ("variants", "more"):
            for index, variant in enumerate(family[pool]):
                if variant["id"] == item_id:
                    return family, pool, index, variant
    return None


def omit(model, item_id, reason):
    """Take a variant out of the reading flow; it stays listed (and explained) in the evidence page."""
    found = locate(model, item_id)
    if not found:
        return False
    family, pool, index, variant = found
    del family[pool][index]
    if family["more"] and not family["variants"]:
        family["variants"].append(family["more"].pop(0))
    if not family["variants"]:
        model["families"].remove(family)
    model.setdefault("omitted", []).append({"id": variant["id"], "family": family["id"], "label": variant["label"], "reason": reason})
    entry = model["evidence"].get(variant["id"])
    if entry is not None:
        entry.setdefault("limits", []).append("Fora da leitura principal: " + reason)
    return True


def best_stage(model, failing):
    """A colour of the site on which every failing text colour reaches 4.5, or None."""
    colours = [model["identity"]["background"], model["identity"]["text"], *[i["value"] for g in model["palette"] for i in g["items"]]]
    texts = [parse_colour(f["color"]) for f in failing if parse_colour(f["color"])]
    best = None
    for value in dict.fromkeys(colours):
        stage = parse_colour(value)
        if not stage or stage[3] < .95 or not texts:
            continue
        worst = min(contrast_ratio(t, stage) for t in texts)
        if worst >= MIN_CONTRAST and (best is None or worst > best[0]):
            best = (worst, value)
    return best[1] if best else None


def find_duplicates(model, shots):
    """[(family, kept item, duplicate item)]: extracted variants of one family whose default samples draw exactly the same thing."""
    kept, found = {}, []
    for item, fingerprint in shots.items():
        located = locate(model, item)
        if not located:
            continue
        family = located[0]["id"]
        match = kept.setdefault(family, {}).get(fingerprint)
        if match:
            found.append((family, match, item))
        else:
            kept[family][fingerprint] = item
    return found


def apply_fixes(model, measured, shots):
    """Correct the model for one pass. Returns (fixed, pending)."""
    fixed, pending = [], []
    seen = set()
    for data in measured:
        view = data["width"]
        for sample in data["samples"]:
            key = (sample["item"], sample["state"], view)
            if sample["origin"] == "derived" and sample["derived_low"]:
                pending.append(issue("derived_contrast", "Componente derivado com texto abaixo de 4,5:1: %s." % sample["derived_low"][0]["text"], item_id=sample["item"], viewport=view))
            if sample["origin"] != "extracted" or sample["item"] is None:
                continue
            if sample["empty"] or sample["broken"]:
                reason = "amostra vazia" if sample["empty"] else "recurso quebrado"
                if sample["item"] not in seen and omit(model, sample["item"], reason):
                    seen.add(sample["item"])
                    fixed.append(issue("omitted_sample", reason, item_id=sample["item"], viewport=view))
            elif sample["low"] and sample["state"] == "default" and key not in seen:
                seen.add(key)
                found = locate(model, sample["item"])
                stage = best_stage(model, sample["low"]) if found else None
                if found and stage and stage != found[3]["stage"]:
                    found[3]["stage"] = stage
                    fixed.append(issue("stage_changed", "palco trocado para manter o texto legível", item_id=sample["item"], viewport=view))
                elif found:
                    pending.append(issue("low_contrast", "Texto abaixo de 4,5:1 no próprio componente do site; mantido fiel à captura.", item_id=sample["item"], viewport=view))
        for picture in data["pictures"]:
            if not picture["broken"]:
                continue
            if picture["hero"] and model["identity"].get("backdrop"):
                model["identity"]["backdrop"] = None
                fixed.append(issue("backdrop_removed", "imagem da abertura quebrada", item_id="hero", viewport=view))
            elif picture["item"]:
                for composition in model["layout"]:
                    if composition["id"] == picture["item"] and composition.get("image"):
                        composition["image"] = None
                        fixed.append(issue("image_removed", "imagem de composição quebrada", item_id=picture["item"], viewport=view))
        if data["hero_overlaps"] and model["identity"].get("backdrop"):
            model["identity"]["backdrop"] = None
            fixed.append(issue("backdrop_removed", "textos sobrepostos na abertura", item_id="hero", viewport=view))
        elif data["hero_overlaps"]:
            pending.append(issue("hero_overlap", "Textos sobrepostos na abertura: " + " × ".join(data["hero_overlaps"][0]), item_id="hero", viewport=view))
        for side in data["sideways"]:
            pending.append(issue("page_overflow", "Conteúdo ultrapassa a janela em %dpx (%s)." % (view, side["tag"]), item_id=side["section"], viewport=view))
        for text in data["chrome"][:3]:
            pending.append(issue("interface_contrast", "Texto da interface com contraste %s: %s" % (text["ratio"], text["text"]), viewport=view))
        for external in data["external"]:
            pending.append(issue("external_request", "Pedido externo bloqueado: " + external, viewport=view))
        for error in data["errors"]:
            pending.append(issue("runtime_error", "Erro no catálogo: " + error, viewport=view))
    for _, _, duplicate in find_duplicates(model, shots):
        if omit(model, duplicate, "visualmente equivalente a outra variante da família"):
            fixed.append(issue("merged_duplicate", "variante visualmente igual unida", item_id=duplicate))
    return fixed, pending


def check(model, package, fonts, seconds, *, passes=MAX_PASSES, write):
    """Run up to `passes` measure-and-correct rounds. `write(model)` renders the catalog into the package."""
    package = Path(package)
    record = {"passes": 0, "fixed": [], "pending": [], "viewports": list(VIEWPORTS)}
    model.setdefault("omitted", [])
    pending, earlier = [], []
    for number in range(max(1, min(passes, MAX_PASSES))):
        write(model)
        try:
            measured, shots = asyncio.run(_measure((package / "design-system.html").as_uri(), package, max(5, seconds), number == 0))
        except (TimeoutError, asyncio.TimeoutError):
            record["pending"].append(issue("quality_time_limit", "Autoverificação interrompida pelo prazo."))
            break
        except Exception as error:
            record["pending"].append(issue("quality_unavailable", "Autoverificação indisponível: " + str(error)[:160]))
            break
        record["passes"] = number + 1
        earlier += pending
        fixed, pending = apply_fixes(model, measured, shots)
        record["fixed"] += fixed
        if not fixed:
            break
    # A blocked request or an error that disappeared once its sample was taken out was handled, not forgotten.
    gone = [p for p in earlier if p["code"] in ("external_request", "runtime_error") and p["message"] not in {q["message"] for q in pending}]
    record["fixed"] += [issue("blocked_request", p["message"] + " (amostra retirada)", viewport=p["viewport"]) for p in gone]
    record["pending"] += pending
    model["quality"] = record
    return record
