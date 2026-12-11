# Verificação — feature 005

## Estado inicial (T001, 2026-12-10)

- `npm.cmd test`: 183 testes em 333,4 s; 178 verdes e os cinco contratos 005 vermelhos pelo motivo previsto. Log: `.cache/ds-limit/logs/t001-npm-test.log`.
- Cinco travas de contrato íntegras.
- `.cache/ds-limit/baseline/`: quatro catálogos do gerador 002.1, tempos, hashes do acervo e cópia do código inicial (não há Git).

## Phase 1 (2026-12-10)

| Captura | Antes | Depois | Valores distintos (antes: 10.000 tokens no limite) |
| --- | --- | --- | --- |
| Verdant | 54,7 s | 34,6 s | 5.306 |
| Visual-Collaborat | 116,2 s | 95,2 s | 6.922 |
| Netflix Media | 138,2 s | 119,6 s e 101,5 s | 2.141 |
| Portfólio minimalista | 60,7 s | 44,7 s | 5.707 |

Nenhuma captura atinge mais o limite de valores. São medições únicas, em discos diferentes (antes em C:, depois em J:).

- Validação por exemplo igual à linha de base em Verdant e Netflix. No Visual-Collaborat, oito imagens falharam na primeira versão; após a correção, os 50 resultados são iguais. No portfólio, três de 44 mudaram só no critério de pixel idêntico, nos dois sentidos, com as mesmas dimensões.
- A regressão foi reproduzida em fixture: o teste falha sem a correção e passa com ela.
- Primeira geração da Netflix terminou em erro por WinError 5 no `rename` (R-012). O código original tem a mesma taxa: 2 em 20.
- Acervo e capturas intactos por hash.

## Phases 4–6: revisão sem LLM (T050/T051, 2026-12-11)

Geração das quatro capturas em `.cache/ds-limit/review/` (o acervo e as capturas não são tocados). Comando: `uv run --locked python tests/review_ds_limit.py --determinism portfolio`. Resumo: `.cache/ds-limit/review/summary.md`; detalhes: `report.json`; folha NeoReader × antes × depois: `sheet.html`.

| Captura | Tempo (antes) | Tokens | Tema e destaque | Botões, links e campos vivos | 1440 / 390 |
| --- | --- | --- | --- | --- | --- |
| Verdant | 102,6 s (54,7) | 69 | escuro, verde-limão | 100% | cabe / cabe |
| Visual-Collaborat | 164,9 s (116,2) | 85 | claro, azul | 100% | cabe / cabe |
| Netflix | 163,3 s (138,2) | 69 | escuro, vermelho | 100% | cabe / cabe |
| Portfólio | 56,9 s (60,7) | 77 | escuro, verde | botões 4/4, links 1/4, cards 4/8, lista 0/1 | cabe / cabe |

Provas **locais** (Chromium e fixtures): todas as capturas abaixo de 300 s (SC-001); 69–85 tokens, nomes e pares únicos (SC-002); tema coerente com a captura de origem (SC-003, conferência visual é do usuário em T053); nenhuma amostra vazia ou quebrada na leitura principal (SC-004); sem variantes extraídas iguais (SC-005); 13 famílias-base em todas (SC-006); sem seletor ou classe no texto e evidência em todo item (SC-008); duas gerações do portfólio idênticas em todos os arquivos comparados (SC-010); sem corte, rolagem lateral ou pedido externo (SC-011). Teclado, menos movimento e contraste dos derivados vêm dos testes `test_ds_runtime.py` (SC-012). Prova **com LLM real**: não há, e não se aplica antes da US5.

### Ajustes de calibração (T051), todos gerais e cada um com fixture ou teste

| Ajuste | Motivo medido | Onde está provado |
| --- | --- | --- |
| Animações paradas por CSS e tempo fixado antes da primeira leitura (incluindo SMIL) | duas gerações do mesmo site liam um `transform` em momentos diferentes | revisão do portfólio: determinismo igual |
| Fidelidade: fundo do palco = canto da foto de referência; fotos desfocadas (1,2) e alinhadas em até 2 px | texto fino e barras translúcidas reprovavam amostras iguais | botões do portfólio de 0,80–0,88 para 0,96–0,99 |
| Elemento vazio com caixa mantém `width`/`height`; pseudo-elemento vazio que ocupa espaço ou pinta é coletado; controle em bloco mantém a largura | ícone de web component sem JS sumia e encolhia o botão em ~19 px | revisão do portfólio |
| Links sem texto ficam fora da família de links | ícone e marca aparecem como "variantes" vazias (FR-031) | revisão do portfólio |
| Destaque: cor opaca antes da translúcida | portfólio saía `rgba(147,51,234,.16)` | revisão do portfólio |
| Duplicatas por impressão digital do que a amostra desenha, não por foto | a mesma amostra em outra posição fracionária difere em pixels | `test_ds_quality.py` |
| Contraste: superfície só se o texto fica a 4,5:1; texto sobre o destaque a 4,5:1; `--muted` e texto do destaque calculados no catálogo | derivados e interface abaixo de 4,5:1 em sites reais | `test_ds_derive.py`, revisão (Visual 41 → 2, Netflix 34 → 0) |

### Limitações declaradas (não corrigidas)

- **Portfólio, SC-007:** links 1 de 4, cards 4 de 8 e lista 0 de 1 aparecem como imagem de referência, com o motivo `fidelity_below_threshold` registrado por variante. A navegação larga e os cards perdem posicionamento absoluto e largura do contexto na árvore capturada. A meta é 100% para botões, links e campos e 90% para cards, navegação, listas e grades: **não atendida nesta captura**.
- **Visual-Collaborat:** textos de componentes extraídos abaixo de 4,5:1 (`low_contrast`, 24 registros nos dois viewports). São do próprio site, mantidos fiéis e registrados. Os 2 derivados e os 3 títulos da interface que também falhavam foram corrigidos na Phase 9 (abaixo).
- **Verdant:** 3 textos do próprio site abaixo de 4,5:1.
- Tempo: Visual-Collaborat e Netflix usam 55% do limite de 300 s; ainda sem folga para muitos contextos novos (R-013).
- Suíte completa após as calibrações (2026-12-11): `npm.cmd test` → 268 testes, 267 verdes; só o contrato us5 vermelho (Phase 7). Cinco travas íntegras.

## Rastreabilidade (T065)

Tipos de prova: **local** = fixtures sintéticas em Chromium real; **captura real** = as quatro capturas do aceite (`review_ds_limit.py`); **LLM real** = não realizada.

### Requisitos

| Requisitos | Onde está | Prova |
| --- | --- | --- |
| FR-001, FR-037, FR-039 (sem LLM, entradas e limites mantidos) | `api.py`, `jobs.py`, `web.py` | contratos 001–005; `smoke_design_system.py` (local) |
| FR-002 a FR-006, FR-022 (tema, destaque, tipografia, cores semânticas) | `page_identity.py`, `identity.py`, `token_set.py` | `test_ds_identity.py`, contrato `us1` (local); revisão (captura real) |
| FR-007 a FR-010 (escalas curtas, tokens enxutos, inventário) | `lean_tokens.py`, `token_set.py`, `extract.py` | `test_ds_lean_tokens.py`, contrato `us1`; revisão: 69–85 tokens |
| FR-011 (abertura sem sobrepor o texto original) | `snapshot.backdrop`, `catalog.scrim` | `test_ds_quality.py` (sobreposição), revisão |
| FR-012 a FR-018 (famílias, variantes, estados, amostras vivas, casca de hospedagem) | `families.py`, `snapshot.py`, `fidelity.py` | `test_ds_families.py`, `test_ds_snapshot.py`, contratos `us2` e `hosted`; revisão: botões/links/campos 100% em 3 de 4 capturas |
| FR-019 a FR-024, FR-029 (conjunto base derivado, selos, seletor) | `derive.py`, `base_components.py`, `catalog.py` | `test_ds_derive.py`, contrato `us3`, `test_ds_runtime.py` |
| FR-025 a FR-028 (interações, teclado, AA, responsivo) | `catalog_runtime.js`, `catalog.css` | `test_ds_runtime.py`, `test_ds_quality.py`; 1440 e 390 nas quatro capturas |
| FR-030 a FR-032 (layout, ícones, movimento) | `foundations.py`, `snapshot.LAYOUT_SCRIPT`, `catalog.py` | `test_ds_layout.py` |
| FR-033 a FR-036 (página de evidências, parcial, fontes, modelo) | `evidence_page.py`, `model.py`, `render.catalog_fonts` | contrato `us1`, `test_ds_catalog.py` |
| FR-038 (capturas e acervo preservados) | `publication.py`, I-13 | `check_acervo.sh` (hashes iguais à linha de base) |
| FR-040 (autoverificação) | `quality.py` | `test_ds_quality.py` (11) |
| FR-041 a FR-052 (camada opcional de LLM) | `refine.py`, `model.apply_layer`, `web.py`, CLI, skill | contrato `us5`, `test_ds_refine.py` (16) — respostas gravadas |

### Critérios de sucesso

| SC | Resultado | Prova |
| --- | --- | --- |
| SC-001 (usável sem LLM, rede ou credencial, dentro do tempo) | atendido: 57–165 s de 300 s | captura real |
| SC-002 (≤150 tokens, sem repetição, sem nomes opacos) | atendido: 69–85 | captura real e contrato `us1` |
| SC-003 (tema e destaque iguais ao screenshot) | medido: claro/escuro coerente nas quatro; conferência visual aceita pelo usuário em T053 | captura real + usuário |
| SC-004 (sem amostra vazia, quebrada, cortada ou ilegível por erro do catálogo) | atendido; textos ilegíveis do próprio site ficam declarados | `test_ds_quality.py`; captura real |
| SC-005 (sem variantes extraídas equivalentes) | atendido (impressão digital do que a amostra desenha) | `test_ds_quality.py`; captura real: 0 duplicatas |
| SC-006 (13 famílias-base com classificação visível) | atendido | contrato `us3`; captura real |
| SC-007 (botões/links/campos 100% vivos; demais 90%) | **parcial**: Verdant, Visual-Collaborat e Netflix atendem; **portfólio não** (R-016, links 1/4, cards 4/8, lista 0/1, com motivo por variante) | captura real |
| SC-008 (sem seletor/classe/contagem; todo item leva às evidências) | atendido | contrato `us1`; captura real |
| SC-009 (hover e foco locais aparecem mesmo só com estado inicial) | atendido nas fixtures; capturas com estados extraídos: Verdant 3+3+2, Netflix 7+1, portfólio 4+4+2. Estados capturados pela 004 também entram (T068) | contrato `us2`; captura real; `test_ds_families.py` |
| SC-010 (duas gerações iguais) | atendido no portfólio (todos os arquivos comparados) e nas fixtures; não repetido nas outras três capturas | captura real parcial |
| SC-011 (1440 e 390 sem corte, rolagem lateral ou sobreposição) | atendido | `test_ds_runtime.py`, `test_ds_layout.py`; captura real |
| SC-012 (teclado e AA) | atendido: teclado e derivados nas fixtures; nas capturas reais, 0 derivados e 0 textos da interface abaixo de 4,5:1 no Visual-Collaborat (Phase 9). Textos do próprio site seguem declarados | `test_ds_runtime.py`, `test_ds_derive.py`; captura real |
| SC-013 (desligar ou remover restaura o catálogo; um tipo não altera os outros) | atendido | contrato `us5`, `test_ds_refine.py` |
| SC-014 (resposta com valor inexistente, script, recurso externo ou geração incorreta recusada) | atendido (30 componentes hostis, 1 por vez) | `test_ds_refine.py` |
| SC-015 (arquivos das capturas e catálogos manuais idênticos) | atendido | `check_acervo.sh` |
| SC-016 (aceite do limite sem LLM antes da US5) | atendido em 2026-12-11 | usuário (T053) |

### Aceite final

Registrado pelo usuário em 2026-12-11, depois da convergência: "Aceita como está". Vale com as limitações declaradas abaixo (R-016 no portfólio, R-012 mitigado, LLM real não provado). Não foi pedido o fechamento de R-016.

### Limites e provas que faltam

- Uso com LLM real (agente do usuário lendo o pedido e respondendo) não foi feito; os testes usam respostas gravadas.
- SC-007 no portfólio segue como limitação declarada (R-016), aceita pelo usuário em T053.
- Estados capturados pela 004 (T068): provados com uma captura real de fixture local (hover e foco capturados, `active` declarado) e com testes de evidência hostil. Nenhuma das quatro capturas do aceite tem evidências da 004, então nelas não há efeito observável.
- A reversão da camada é byte a byte dentro da mesma versão do gerador.
- Cópia global da skill de composição em `C:/Users/johns/.codex/skills/`: sincronizada em 2026-12-11 a pedido do usuário (`SKILL.md` com o mesmo SHA256 da cópia do repositório; os outros três arquivos já eram idênticos).

### Convergência (Phase 9)

| Achado | Causa | Correção | Prova |
| --- | --- | --- | --- |
| C-002 (HIGH): 2 derivados abaixo de 4,5:1 no Visual-Collaborat | estado derivado de um controle do site que já falhava herdava o texto; link com fundo próprio era julgado contra o palco da página | todo estado derivado (menos `disabled`, isento) leva o texto a 4,5:1 sobre o fundo que de fato tem; link com fundo próprio segue a regra do botão | `test_ds_derive.py` (+3: três fundos, link preenchido × simples); captura real: 0 `derived_contrast` |
| Achado junto, mesma regra (SC-012): 3 títulos de seção da interface a 4,28:1 | `--accent-text` era calculado contra o fundo e a superfície, não contra `--panel`, a faixa alternada do catálogo | `--accent-text` e `--muted` consideram também o painel | `test_ds_derive.py` (caso do azul claro, que falha sem a correção); captura real: 0 `interface_contrast` |
| C-001 (MEDIUM): T026, estados capturados pela 004 | o catálogo só conhecia estados forçados pelo CSS local | o nó guarda `data-capture-node`; a evidência liga ação (hover/foco) e instância; o estado é a diferença das propriedades completas contra a observação inicial (o `property_delta` é encadeado ao contexto anterior, não serve); capturado vence declarado; cada estado diz de onde veio (`basis`, linha "Origem dos estados" nas evidências) | `test_ds_families.py` (+7), `test_ds_snapshot.py` (+1, Chromium), captura local real em `.cache/ds-limit/t068/` |
