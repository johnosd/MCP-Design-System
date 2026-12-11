# Lógica — derivação, catálogo e autoverificação

## 1. Linguagem formal

`derive.py` resume o site antes de criar qualquer coisa:

```text
corner   = raio predominante de controles e de superfícies (separados)
edge     = border | shadow | fill | none     # como superfícies se separam do fundo
density  = padding de controle / altura de linha
emphasis = peso e caixa do texto dos controles
motion   = duração e curva de controles; se ausente, sem transição
```

Cada traço vem de variantes extraídas; sem elas, dos tokens. Site reto continua reto e site sem sombra continua sem sombra.

## 2. Conjunto base

Um modelo HTML/CSS autoral por família em `base_components.py`, escrito só com `var(--token)` e as variáveis de componente (`--c-radius`, `--c-edge`…) calculadas da linguagem formal. Nenhum literal de cor, fonte, raio ou sombra.

| Família | Conteúdo mínimo |
| --- | --- |
| `button` | Primário, secundário, contorno e discreto; três tamanhos; com ícone |
| `badge` | Neutro, destaque, sucesso, alerta, erro |
| `field` | Texto com ajuda, erro, área de texto, seleção |
| `choice` | Checkbox, radio, switch: ligado, desligado, desabilitado |
| `tabs`, `dropdown`, `modal`, `notice` | Versão operável + estados lado a lado |
| `card`, `list`, `table`, `empty` | Conteúdo neutro em português |
| `loader` | Anel, barra e esqueleto |

```text
família com variante extraída → manter; completar só hierarquias e estados ausentes
família ausente               → modelo inteiro, origin=derived
estado ausente                → regra abaixo
```

Estados: `hover` desloca a luminosidade do fundo em 0,06 na direção que preserva contraste; `active` em 0,10; `focus` usa contorno de 2 px com contraste ≥ 3; `disabled` usa 45% de opacidade, sem ponteiro. Todo valor calculado que vire token leva `kind=derived`, `rule` e a evidência do valor-base.

Textos são neutros ("Título do cartão", "Ação principal"). Não invente preço, pessoa, métrica ou depoimento.

## 3. Abertura

`backdrop` é a foto do hero com texto e controles ocultos. O catálogo escreve o próprio título sobre ela, com véu calculado até contraste 4,5 no pior ponto da área de texto. Sem backdrop útil, use a superfície e a tipografia. A composição original aparece inteira em Layout, com seu texto.

## 4. Página

```text
Abertura → Tipografia → Cores → Componentes → Layout e espaçamento → Ícones e marca → Movimento → Arquivos
```

- `render_catalog(model, layer=None)` é pura: mesma entrada, mesmos bytes. Não lê relatório, relógio ou disco além do modelo e das fontes usadas.
- CSS em `catalog.css` e script em `catalog_runtime.js`, incorporados na geração.
- Incorpore só fontes efetivamente usadas; hoje todas entram.
- Amostras antes de texto. Cada seção tem no máximo uma frase de apoio.
- `data-origin=derived` some por CSS com o seletor desmarcado; família só derivada some inteira.

`evidence.html` segue a mesma ordem, com `id` por item, sem script e com o código HTML/CSS copiável de cada amostra.

## 5. Autoverificação (`quality.py`)

Abre o catálogo em 1440 e 390 antes de publicar:

| Verificação | Correção |
| --- | --- |
| Amostra vazia ou uniforme | Imagem de referência; se também vazia, sai da leitura principal e fica nas evidências |
| Recurso quebrado | Idem |
| Texto abaixo de 4,5 por causa do palco | Trocar palco |
| Corte ou rolagem horizontal da página | Rolagem no palco ou amostra compacta |
| Variantes visualmente iguais na mesma família | Unir |
| Textos sobrepostos na abertura | Aumentar véu ou remover backdrop |
| Pedido externo ou erro do runtime | Remover a amostra e registrar |

No máximo duas passadas. A correção altera o **modelo**, nunca o HTML. O que sobrar vira item em `issues` com `item_id`. Com menos de 20% do prazo, faça uma passada e registre.

A validação da feature 002 continua. Reaproveite um contexto por viewport em vez de abrir um por exemplo: é o maior custo medido na linha de base.

## 6. Ordem na geração

```text
load_source → inspect (samples + ui) → extract (todos os valores)
→ lean_tokens + inventário → examples e motion (como hoje)
→ build_model → render → quality → render → validate → camada antiga copiada como outdated → publish
```

Falha em `ui`, derivação ou qualidade não derruba a geração quando ainda há fundamento útil; vira `issue`. Erro antes de haver saída útil mantém a anterior.
