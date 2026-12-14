"""Extrai do catálogo (../design_system.html) os recursos usados pelas telas.

Fonte única: design_system.html. Rode de novo sempre que o catálogo mudar:
    python build_ds.py
Gera ds/neostudy.css (tokens + componentes, URLs de fonte reescritas)
e ds/neostudy.js (sprite de ícones + gerador de capas NSCover + rail + interações).
"""
import pathlib, re

here = pathlib.Path(__file__).resolve().parent
src = (here.parent / "design_system.html").read_text(encoding="utf-8")
out = here / "ds"; out.mkdir(exist_ok=True)

# CSS: o primeiro <style> do catálogo, com caminhos de fonte relativos a ds/
css = re.search(r"<style>(.*?)</style>", src, re.S).group(1)
css = css.replace('url("assets/fonts/', 'url("../../assets/fonts/')
(out / "neostudy.css").write_text("/* GERADO por build_ds.py a partir de design_system.html — não editar */\n" + css.strip() + "\n", encoding="utf-8")

# Sprite de ícones
sprite = re.search(r'(<svg width="0" height="0"[^>]*>.*?</svg>)', src, re.S).group(1)
sprite = re.sub(r"\s*\n\s*", "", sprite)

# JS: só os blocos de componentes (o restante do script é exclusivo do catálogo)
script = re.findall(r"<script>(.*?)</script>", src, re.S)[-1]
chunks = re.split(r"\n(?=/\* =+|\(\(\) => \{)", script)
keep = [c for c in chunks if ("const NSCover" in c or "NSCover.renderAll" in c or "// Rail:" in c or "// Abas:" in c)]
keep = [c for c in keep if not c.lstrip().startswith("/* ====") or "NSCover" in c]
js = "\n".join(keep)
for needed in ("const NSCover", "NSCover.renderAll()", "// Rail:", "// Abas:"):
    assert needed in js, f"bloco não encontrado no catálogo: {needed}"
header = ("/* GERADO por build_ds.py a partir de design_system.html — não editar */\n"
          f"document.body.insertAdjacentHTML('afterbegin', {sprite!r});\n")
(out / "neostudy.js").write_text(header + js.strip() + "\n", encoding="utf-8")
print("ok:", (out / "neostudy.css").stat().st_size, "bytes css,", (out / "neostudy.js").stat().st_size, "bytes js")
