# Contrato — catálogo publicado

Superfície observada pelos testes e pela skill de composição. Os nomes abaixo não mudam sem reabrir o design.

## Marcação de `design-system.html`

| Marcação | Significado |
| --- | --- |
| `[data-ds-item]` | Item consultável. Tem `data-origin` e um `a[data-evidence]` para `evidence.html#<id>`. |
| `data-origin` | `extracted`, `derived` ou `llm`, com texto visível "Extraído", "Derivado" ou "LLM". |
| `[data-family="<id>"]` | Família de componentes. |
| `[data-variant][data-origin]` | Variante dentro da família. |
| `[data-state="<nome>"][data-origin]` | `default`, `hover`, `focus`, `active`, `disabled` e estados próprios da família. |
| `[data-ds-sample]` | Host da amostra, com shadow root aberto. |
| `[data-ds-root]` | Elemento raiz do componente dentro do shadow root. |
| `[data-ds-open]` | Controle que abre o modal. |
| `input[data-ds-toggle="derived"]` | Exibe ou oculta derivados. Marcado por padrão. |
| `[data-motion-static]` | Referência estática de movimento da feature 004, exigida pelo contrato 004. |

Famílias-base: `button`, `badge`, `field`, `choice`, `tabs`, `card`, `list`, `table`, `modal`, `notice`, `dropdown`, `empty`, `loader`. Adicionais quando extraídas: `link`, `nav`, `grid`, `accordion`, `progress`, `carousel`.

O texto visível não contém seletor, classe, id de contexto, natureza interna do token nem contagem de referências.

## Comportamento

- A amostra `default` responde a hover e foco reais. As demais são congeladas.
- Modal: Enter/Espaço abre, Escape fecha, foco volta ao controle. Abas: setas, Home e End. Dropdown: setas e Escape. Aviso: pode ser exibido e fechado.
- Links das amostras não navegam e formulários não enviam.
- `prefers-reduced-motion` remove transições e loops. Loaders mostram um quadro estático.

## Arquivos

| Arquivo | Situação |
| --- | --- |
| `design-system.html`, `tokens.css`, `tokens.json`, `generation-report.json` | Mantidos |
| `tokens-inventory.json`, `catalog-model.json`, `evidence.html` | Novos |
| `ds-components/`, `ds-assets/` | Mantidos, inclusive `report["components"]` |
| `ds-llm/layer.json` | Só com a camada LLM |

## HTTP

`/design-system-files/<site>/design-system.html` só recebe `script-src 'sha256-<runtime>'` quando o manifesto tem o papel `catalog-v5`, o hash do arquivo confere e o único script ativo é o runtime autoral. Catálogos anteriores e os demais arquivos continuam com `script-src 'none'`. A mesma política vai em `<meta>` para uso fora do servidor.
