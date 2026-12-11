import os
import re

base_dir = r'c:\Users\johns\Documents\Projetos\MCP Design System\design-system\NeoReader'
source_file = os.path.join(base_dir, 'design_system.html')

with open(source_file, 'r', encoding='utf-8') as f:
    content = f.read()

# Extract CSS
css_match = re.search(r'<style>(.*?)</style>', content, re.DOTALL)
css_content = css_match.group(1).strip() if css_match else ''

# Extract JS
js_match = re.search(r'<script>(.*?)</script>', content, re.DOTALL)
js_content = js_match.group(1).strip() if js_match else ''

# Extract sections
hero_match = re.search(r'(<header id="hero".*?</header>)', content, re.DOTALL)
hero = hero_match.group(1) if hero_match else ''

typo_match = re.search(r'(<section id="typography".*?</section>)', content, re.DOTALL)
typo = typo_match.group(1) if typo_match else ''

comp_match = re.search(r'(<section id="components".*?</section>)', content, re.DOTALL)
comp = comp_match.group(1) if comp_match else ''

layout_match = re.search(r'(<section id="layout".*?</section>)', content, re.DOTALL)
layout = layout_match.group(1) if layout_match else ''

icons_match = re.search(r'(<section id="icons-motion".*?</section>)', content, re.DOTALL)
icons = icons_match.group(1) if icons_match else ''

# Extract Colors
colors_match = re.search(r'(<div class="color-group">.*?)<!-- ETAPA 4', content, re.DOTALL)
colors_content = ''
if colors_match:
    colors_content = '<!-- Colors -->\n' + colors_match.group(1)

# Extract Modals and Toasts (they are at the end before script)
overlays_match = re.search(r'(<!-- MODAL STRUCTURE -->.*?</div>\s*<!-- TOAST STRUCTURE -->.*?</div>)', content, re.DOTALL)
overlays = overlays_match.group(1) if overlays_match else ''

# Reconstruct foundations to include colors correctly
foundations_body = typo + '\n\n' + '<section id="colors" class="ds-section"><div class="ds-section-inner">\n' + colors_content + '\n</section>\n\n' + layout + '\n\n' + icons

# Common HTML wrapper
def make_html(title, body_content, is_index=False):
    nav_active = {
        'index': 'class="active"' if is_index else '',
        'foundations': 'class="active"' if title == 'Foundations' else '',
        'components': 'class="active"' if title == 'Components' else '',
    }
    return f'''<!DOCTYPE html>
<html lang="pt-BR" dir="ltr">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1, minimum-scale=1" />
  <title>NeoReader — {title}</title>

  <!-- Google Fonts -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;700;900&family=Playfair+Display:ital,wght@0,400;0,600;0,700;0,900;1,400&family=JetBrains+Mono:wght@400;700&display=swap" rel="stylesheet">
  
  <!-- Lucide Icons -->
  <script src="https://unpkg.com/lucide@latest"></script>
  
  <!-- Main CSS -->
  <link rel="stylesheet" href="css/neoreader.css">
</head>
<body>

  <!-- Background Animado -->
  <div class="ambient-background" aria-hidden="true">
    <div class="ambient-glow glow-1"></div>
    <div class="ambient-glow glow-2"></div>
  </div>

  <!-- Navegação -->
  <nav class="ds-nav">
    <a href="index.html" class="ds-nav-logo">Neo<span>Reader</span></a>
    <ul class="ds-nav-links">
      <li><a href="index.html" {nav_active['index']}>Hero</a></li>
      <li><a href="foundations.html" {nav_active['foundations']}>Foundations</a></li>
      <li><a href="components.html" {nav_active['components']}>Components</a></li>
    </ul>
    <div class="ds-nav-actions">
      <a href="#" class="btn-login">Entrar</a>
    </div>
  </nav>

  <main class="ds-main">
{body_content}
  </main>
{overlays if title == 'Components' else ''}

  <!-- Main JS -->
  <script src="js/neoreader.js"></script>
</body>
</html>'''

# Write files
os.makedirs(os.path.join(base_dir, 'css'), exist_ok=True)
os.makedirs(os.path.join(base_dir, 'js'), exist_ok=True)

with open(os.path.join(base_dir, 'css', 'neoreader.css'), 'w', encoding='utf-8') as f:
    f.write(css_content)

with open(os.path.join(base_dir, 'js', 'neoreader.js'), 'w', encoding='utf-8') as f:
    f.write(js_content)

with open(os.path.join(base_dir, 'index.html'), 'w', encoding='utf-8') as f:
    f.write(make_html('Design System', hero, True))

with open(os.path.join(base_dir, 'foundations.html'), 'w', encoding='utf-8') as f:
    f.write(make_html('Foundations', foundations_body))

with open(os.path.join(base_dir, 'components.html'), 'w', encoding='utf-8') as f:
    f.write(make_html('Components', comp))

print('Split complete.')
