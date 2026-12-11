"""Does the isolated sample look like the element it came from? (logic/snapshot-and-variants.md §6)

Variants that do not reach the threshold are retried with a fixed width and, if they still fail,
fall back to the reference picture with the reason recorded. Thresholds are general, never per site.
"""
import asyncio
import html as htmllib
import shutil
from pathlib import Path

from .families import render_tree, sample_wrapper

SIZE_TOLERANCE = 4
LEVEL_TOLERANCE = 24
BLUR = 1.2
SHIFT = 2
MATCH_SHARE = .92
MAX_ITEMS = 60


def trimmed(image):
    """Crop the empty margin: boxes of inline elements and stage padding differ, the content must not."""
    from PIL import Image, ImageChops
    box = ImageChops.difference(image, Image.new("RGB", image.size, image.getpixel((0, 0)))).getbbox()
    return image.crop(box) if box else image


def close_share(a, b):
    """Share of pixels whose channels all differ by at most LEVEL_TOLERANCE, for two pictures of the same size."""
    from PIL import ImageChops
    r, g, bl = ImageChops.difference(a, b).split()
    histogram = ImageChops.lighter(ImageChops.lighter(r, g), bl).histogram()
    return sum(histogram[:LEVEL_TOLERANCE + 1]) / max(1, a.width * a.height)


def aligned_share(a, b):
    """Best share over small offsets: a pixel of layout shift is not a different look. Thin glyphs are softened first."""
    from PIL import ImageFilter
    a, b = a.filter(ImageFilter.GaussianBlur(BLUR)), b.filter(ImageFilter.GaussianBlur(BLUR))
    best = 0.0
    for dx in range(-SHIFT, SHIFT + 1):
        for dy in range(-SHIFT, SHIFT + 1):
            ax, ay, bx, by = max(dx, 0), max(dy, 0), max(-dx, 0), max(-dy, 0)
            width, height = min(a.width - ax, b.width - bx), min(a.height - ay, b.height - by)
            if width >= 1 and height >= 1:
                best = max(best, close_share(a.crop((ax, ay, ax + width, ay + height)), b.crop((bx, by, bx + width, by + height))))
    return best


def similarity(reference, rendered):
    """(size_ok, share of pixels within tolerance) between the content of two PNG files."""
    from PIL import Image
    with Image.open(reference) as a, Image.open(rendered) as b:
        a, b = trimmed(a.convert("RGB")), trimmed(b.convert("RGB"))
        size_ok = abs(a.width - b.width) <= SIZE_TOLERANCE and abs(a.height - b.height) <= SIZE_TOLERANCE
        if not min(a.width, b.width) or not min(a.height, b.height):
            return False, 0.0
        return size_ok, aligned_share(a, b)


def backdrop_of(path):
    """Colour at the corner of the reference picture: what really surrounded the element (a translucent bar, a gradient start...)."""
    from PIL import Image
    try:
        with Image.open(path) as image:
            return "rgb(%d, %d, %d)" % image.convert("RGB").getpixel((0, 0))
    except Exception:
        return None


def fixed_width(node):
    tree = {**node["tree"], "style": {**node["tree"]["style"], "width": str(node["rect"]["w"]) + "px"}}
    tree["style"].pop("max-width", None)
    return tree


async def _shoot(browser, package, cells, fonts, name):
    """Render every cell in one page and photograph each host element."""
    body = "".join('<div id="c%d" style="padding:12px;background:%s;display:block">%s</div>' % (i, htmllib.escape(stage, quote=True), sample)
                   for i, (stage, sample) in enumerate(cells))
    path = Path(package) / name
    path.write_text('<!doctype html><meta charset="utf-8"><style>' + fonts + "body{margin:0}</style><body>" + body, encoding="utf-8")
    context = await browser.new_context(java_script_enabled=False, viewport={"width": 1600, "height": 1000})
    try:
        page = await context.new_page()
        await page.goto(path.as_uri(), wait_until="load")
        await page.evaluate("() => document.fonts.ready.then(() => true)")
        shots = []
        for i in range(len(cells)):
            target = Path(package) / ".ds-tmp" / ("fid-%s-%d.png" % (name[:-5], i))
            try:
                await page.locator("#c%d [data-ds-sample]" % i).screenshot(path=str(target), timeout=4000)
                shots.append(target)
            except Exception:
                shots.append(None)
        return shots
    finally:
        await context.close()
        path.unlink(missing_ok=True)


async def _verify(package, items, fonts, seconds):
    from playwright.async_api import async_playwright
    async with asyncio.timeout(seconds):
        async with async_playwright() as pw:
            browser = await pw.chromium.launch()
            try:
                first = await _shoot(browser, package, [(backdrop_of(Path(package) / n["shot"]) or v["stage"], sample_wrapper(s["html"], s["css"])) for v, s, n in items], fonts, "ds-fidelity-a.html")
                failed = []
                for (variant, state, node), shot in zip(items, first):
                    ok, share = similarity(Path(package) / node["shot"], shot) if shot else (False, 0.0)
                    variant["fidelity"] = {"share": round(share, 3), "size_ok": ok, "attempt": "natural"}
                    if not (ok and share >= MATCH_SHARE):
                        failed.append((variant, state, node))
                if failed:
                    retries = []
                    for variant, state, node in failed:
                        html, css = render_tree(fixed_width(node), live=None, interactive=False)
                        retries.append((variant, state, node, html, css))
                    second = await _shoot(browser, package, [(backdrop_of(Path(package) / n["shot"]) or v["stage"], sample_wrapper(h, c)) for v, _, n, h, c in retries], fonts, "ds-fidelity-b.html")
                    for (variant, state, node, html, css), shot in zip(retries, second):
                        ok, share = similarity(Path(package) / node["shot"], shot) if shot else (False, 0.0)
                        if ok and share >= MATCH_SHARE:
                            # keep the interactive rules of the default state, with the fixed width applied
                            live_html, live_css = render_tree(fixed_width(node), overrides=None, live=node.get("_live"), interactive=True)
                            state["html"], state["css"] = live_html, live_css
                            variant["fidelity"] = {"share": round(share, 3), "size_ok": ok, "attempt": "fixed_width"}
                        else:
                            variant["fidelity"] = {"share": round(share, 3), "size_ok": ok, "attempt": "failed"}
            finally:
                await browser.close()


def verify(model, package, fonts, seconds):
    """Check the default state of every extracted variant; replace the ones that do not match."""
    package = Path(package)
    (package / ".ds-tmp").mkdir(exist_ok=True)
    items = []
    for family in model["families"]:
        for variant in [*family["variants"], *family["more"]]:
            node = variant.pop("_node", None)
            if node and node.get("shot") and variant["origin"] == "extracted" and len(items) < MAX_ITEMS and (package / node["shot"]).is_file():
                node["_live"] = {k: {str(i): d for i, d in v.items()} for k, v in node.get("states", {}).items()}
                items.append((variant, variant["states"][0], node))
    try:
        if items and seconds > 3:
            asyncio.run(_verify(package, items, fonts, seconds))
    except (TimeoutError, asyncio.TimeoutError):
        pass
    for variant, state, node in items:
        info = variant.get("fidelity")
        if info and info["attempt"] == "failed":
            name = "ds-assets/variant-" + variant["id"] + ".png"
            target = package / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(package / node["shot"], target)
            state["image"], state["image_reason"] = name, "fidelity_below_threshold:%.2f" % info["share"]
            variant["issue"] = state["image_reason"]
            model["evidence"][variant["id"]]["limits"].append("Amostra viva abaixo do limiar de fidelidade (%.0f%%); usada a imagem de referência." % (info["share"] * 100))
        if info:
            model["evidence"][variant["id"]]["fidelity"] = info["attempt"] + " " + str(info["share"])
    for family in model["families"]:
        for variant in [*family["variants"], *family["more"]]:
            variant.pop("_node", None)
    shutil.rmtree(package / ".ds-tmp", ignore_errors=True)
