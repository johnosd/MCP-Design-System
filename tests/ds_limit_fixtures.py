"""Locked feature-005 fixtures: synthetic sites, real local Chromium, no public network."""
import json
from contextlib import contextmanager
from pathlib import Path

from playwright.sync_api import sync_playwright

from capture_complete_fixtures import PNG
from website_downloader.capture import CaptureOptions, DocumentSnapshot, PageSnapshot, capture_site
from website_downloader.design_system.api import GenerationOptions, generate_design_system

DARK = "rgb(10, 12, 10)"
LIME = "rgb(214, 248, 102)"
LIME_HOVER = "rgb(180, 210, 80)"
UNUSED = "rgb(29, 78, 216)"
BASE_FAMILIES = {"button", "badge", "field", "choice", "tabs", "card", "list", "table",
                 "modal", "notice", "dropdown", "empty", "loader"}

# White body, dark wrapper: the body colour is deliberately not the visible surface.
SITE_CSS = """
*{box-sizing:border-box}
body{margin:0;background:#fff;color:#111;font-family:Arial,sans-serif;font-size:16px;line-height:24px}
.qz-shell-77{background:rgb(10,12,10);color:rgb(245,245,245);min-height:100vh;padding:48px}
.qz-shell-77 h1{font-size:64px;line-height:68px;margin:0 0 24px}
.qz-shell-77 h2{font-size:32px;line-height:38px;margin:48px 0 16px}
.qz-cta-91,.zx-go-12{display:inline-block;background:rgb(214,248,102);color:rgb(10,12,10);border:0;border-radius:999px;padding:12px 24px;font:600 16px/24px Arial,sans-serif;cursor:pointer}
.qz-cta-91:hover,.zx-go-12:hover{background:rgb(180,210,80)}
.qz-cta-91:focus-visible,.zx-go-12:focus-visible{outline:3px solid rgb(245,245,245);outline-offset:2px}
.qz-line-33{display:inline-block;background:transparent;color:rgb(245,245,245);border:1px solid rgb(245,245,245);border-radius:999px;padding:12px 24px;font:600 16px/24px Arial,sans-serif}
.qz-link-08{color:rgb(245,245,245);text-decoration:none;margin-right:24px}
.qz-grid-55{display:grid;grid-template-columns:repeat(3,1fr);gap:24px}
.qz-tile-44{background:rgb(24,28,24);border:1px solid rgb(50,56,50);border-radius:16px;padding:24px}
"""


def unused_utilities(count=700):
    return "\n".join(f".uu-{i}{{margin-left:{i}px;background:rgb(29,78,216)}}" for i in range(1, count))


def rich_body():
    tiles = "".join(f'<article class="qz-tile-44"><h3>Bloco {i}</h3><p>Texto do bloco {i}</p></article>' for i in range(1, 4))
    return ('<div class="qz-shell-77"><nav><a class="qz-link-08" href="#a">Produto</a><a class="qz-link-08" href="#b">Preços</a></nav>'
            '<main><section id="abertura"><h1>Inteligência que cresce</h1><p>Plataforma para equipes.</p>'
            '<button class="qz-cta-91" type="button">Começar agora</button> '
            '<button class="qz-line-33" type="button">Ver demonstração</button></section>'
            '<section><h2>Recursos do produto</h2><div class="qz-grid-55">' + tiles + '</div>'
            '<p><button class="zx-go-12" type="button">Criar conta</button></p></section></main></div>'
            '<script>window.sourceRan=true</script>')


def write_site(root, css=SITE_CSS, body=None, name="site"):
    source = Path(root) / "sites" / name
    source.mkdir(parents=True)
    (source / "theme.css").write_text(css, encoding="utf-8")
    (source / "index.html").write_text(
        '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Fixture</title>'
        '<link rel="stylesheet" href="theme.css"></head><body>' + (body or rich_body()) + "</body></html>", encoding="utf-8")
    return source


SQUARE_CSS = """
body{margin:0;background:rgb(250,248,244);color:rgb(30,26,20);font-family:Georgia,serif;font-size:18px;line-height:28px}
main{padding:64px}h1{font-size:56px;line-height:60px}
button{background:rgb(150,40,20);color:rgb(255,255,255);border:0;border-radius:0;padding:14px 28px;font:400 18px/28px Georgia,serif}
"""
SQUARE_BODY = ('<main><h1>Ateliê de papel</h1><p>Cadernos costurados à mão.</p><button type="button">Comprar</button></main>'
               '<script>window.sourceRan=true</script>')


def write_hosted_capture(root):
    """A preview host (white shell) with the actual site inside a child document."""
    url = "https://hosted.example/"
    shell = ('<!doctype html><html><head><meta charset="utf-8"><style>body{margin:0;background:#fff}'
             'iframe{border:0;width:100vw;height:92vh}a{color:rgb(29,78,216)}</style></head><body>'
             '<iframe id="preview" src="/embed/"></iframe><a href="#host">Hosted by Shell</a></body></html>')
    content = ('<!doctype html><html><head><meta charset="utf-8"><style>' + SITE_CSS + '</style></head><body>'
               + rich_body() + '</body></html>')

    class Adapter:
        def capture(self, requested, mode, remaining_seconds):
            return PageSnapshot(requested, url, mode, (
                DocumentSnapshot("main", url, url, shell.encode(), shell, visual_html=shell),
                DocumentSnapshot("preview", url + "embed/", url + "embed/", content.encode(), content,
                                 parent_id="main", visual_html=content)),
                screenshot=PNG, viewport={"width": 1440, "height": 900})
    return capture_site(CaptureOptions(url), sites_dir=Path(root) / "sites", adapter=Adapter()).output_dir


def generate(root, source, site_url=None):
    return generate_design_system(GenerationOptions(source, site_url=site_url),
                                  output_root=Path(root) / "out", cache_dir=Path(root) / "cache")


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


@contextmanager
def opened(path, *, width=1440, height=900):
    """Open a generated page from disk; any non-local request is recorded and aborted."""
    external = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": width, "height": height})

        def route(r):
            if r.request.url.startswith(("file:", "data:")):
                r.continue_()
            else:
                external.append(r.request.url)
                r.abort()
        page.route("**/*", route)
        page.goto(Path(path).as_uri(), wait_until="load")
        page.evaluate("() => document.fonts.ready.then(() => true)")
        page.external_requests = external
        try:
            yield page
        finally:
            browser.close()
