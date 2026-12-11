# Data model — feature 005

Tudo é JSON UTF-8 com chaves ordenadas e `allow_nan=False`. Nenhuma data, caminho absoluto ou `generation_id` entra em arquivo comparado por SC-010.

## Entrada: extensão opcional da inspeção

`inspection["contexts"][i]["ui"]`, produzida por `BrowserInspector`. **Pode faltar**: os contratos 002/004 injetam `FixtureInspector`, que só fornece `samples` e `observations`. Nesse caso o modelo usa as amostras existentes e marca `limited_evidence`.

```text
ui = {
  content:  {text_chars, visible_area, frame_cover}        # escolha do contexto principal
  paint:    {dominant, surfaces:[{color, area, source}]}   # source: element | image | gradient
  uses:     [{property, value, area, count, interactive}]  # só elementos visíveis
  nodes:    [SnapshotNode]
  backdrop: caminho em ds-assets | null                    # hero sem texto
}
SnapshotNode = {
  ref, selector, tag, role, region, rect, stage,           # region: content|nav|footer|overlay
  repeats, interactive, tree: Element,
  states: {hover|focus|active|disabled: {ref do Element: {propriedade: valor}}},
  shot: caminho temporário | null, issue: texto | null
}
Element = {ref, tag, attrs, text, style, before, after, children}
```

`attrs` é lista permitida: `type`, `role`, `alt`, `src` local, `viewBox` e atributos gráficos de SVG, `aria-*`, `placeholder`, `checked`, `disabled`, `colspan`, `rowspan`. `value` digitado, `href`, `on*`, `id`, `class` e `name` nunca entram.

## `tokens.json` e `tokens.css`

`{"schema_version": 2, "tokens": [LeanToken]}`

| Campo | Regra |
| --- | --- |
| `id`, `css_name` | Nome por papel; `id` deriva do papel, não do valor. |
| `role` | Papel estável, como `color.accent`. `(role, value)` é único. |
| `category`, `property`, `value` | `value` idêntico ao do CSS. |
| `kind` | `observed`, `local_computed`, `declared` ou `derived`. Com várias naturezas, vale a mais forte, nessa ordem. |
| `origin` | `extracted` ou `derived`. |
| `evidence_ids` | Nunca vazio e sempre presente em `generation-report.json`. Derivado aponta para a evidência do valor-base. |
| `rule` | Só em derivados. |

Grupos: `--color-*`, `--font-*`, `--text-*`, `--leading-*`, `--weight-*`, `--tracking-*`, `--space-*`, `--radius-*`, `--border-*`, `--shadow-*`, `--duration-*`, `--ease-*`, `--breakpoint-*`, `--container-*`. Teto total de 150.

## `tokens-inventory.json`

`{"schema_version": 1, "total_values": n, "values": [{property, value, category, kinds, count, css_names, occurrences: [{kind, scope, evidence_ids}]}]}`

`max_tokens` passa a limitar **valores distintos** (`property` + `value`), ordenados por uso.

## `catalog-model.json`

```text
CatalogModel = {
  schema_version: 1, site_key, brand,
  identity: {scheme, primary_context, background, color, accent, accent_reason, backdrop, scrim},
  typography: {scale: [...], families: [...]},
  palette: [{role_group, label, items: [...]}],
  scales: {space, radius, border, shadow, duration, ease, breakpoint, container},
  families: [Family], layout: [...], icons: [...], brand_assets: [...], motion: [...],
  evidence: {item_id: {origin, rule, contexts, selectors, occurrences, limits, code}}
}
Family  = {id, label, description, base, variants: [Variant]}
Variant = {id, label, origin, rule, hierarchy, size, stage, states: [State], featured}
State   = {name, origin, html, css, image, image_reason, interactive}
```

- `id` de variante é hash da assinatura visual e da família. Não depende de ordem ou classe.
- `stage` é um token de superfície ou a cor medida sob o elemento.
- Uma variante tem `html`/`css` **ou** `image` + `image_reason`.
- `evidence` guarda seletores e contagens. O catálogo principal nunca os mostra.

## `ds-llm/layer.json`

`{"schema_version": 1, "generation_id", "enabled": {names, curation, critique, components}, "items": [...], "rejected": [{id, kind, reason}]}`

| Situação | Estado |
| --- | --- |
| Sem arquivo | `none` |
| `generation_id` igual ao do relatório | `active` |
| `generation_id` diferente | `outdated`: preservada e nunca aplicada |

A camada não altera `generation-report.json`, `catalog-model.json`, `tokens.*` ou o inventário.

## Publicação

Arquivos fixos continuam sendo os quatro atuais (`FIXED`). São **opcionais** `tokens-inventory.json`, `catalog-model.json`, `evidence.html` e a pasta `ds-llm/`. Não os inclua em `FIXED`: o contrato 002 publica pacotes só com os quatro.
