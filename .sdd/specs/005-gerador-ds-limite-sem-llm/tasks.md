# Tasks: Gerador de design system no limite sem LLM, com camada opcional de LLM

## Path Conventions

- Código: `website_downloader/design_system/` (abaixo, `ds/`). Interface: `website_downloader/static/` e `templates/`.
- Testes: `tests/`. Evidências e revisão: `.cache/ds-limit/`.
- Formato: `[ID] [P?] [Story?]`. `[P]` = arquivos diferentes e sem dependência pendente.
- **Contratos** = `uv run --locked python -m unittest discover -s tests -p test_ds_limit_contract.py -v`, com `-k <nome>` para um só.
- `tests/test_ds_limit_contract.py` e `tests/ds_limit_fixtures.py` estão travados. Não edite.

## Phase 1 - Base do modelo

### Goal

Preparar modelo, arquivos opcionais e medição sem mudar o catálogo atual.

### Contrato da fase

Nenhum novo. Os contratos 001 a 004 permanecem verdes.

### Implementation

- [X] T001 Conferir `.cache/ds-limit/baseline/` (resultado, catálogos e hashes do acervo), rodar `npm.cmd test` e registrar o estado inicial em `verification.md`. Os cinco contratos novos falham como previsto em `plan.md`.
- [X] T002 Criar `ds/model.py` com construção, serialização canônica e ids estáveis de `CatalogModel` (data-model.md; FR-036).
- [X] T003 Permitir `tokens-inventory.json`, `catalog-model.json`, `evidence.html` e `ds-llm/` em `owned()` de `ds/publication.py`, sem alterar `FIXED` (I-10; FR-037).
- [X] T004 [P] Criar `ds/identity.py` com OKLab, agrupamento, contraste e escolha do contexto principal (logic/identity-and-tokens.md §1-3; FR-002, FR-003).
- [X] T005 [P] Criar em `ds/lean_tokens.py` a consolidação de escalas (logic/identity-and-tokens.md §4; FR-007).
- [X] T006 Fazer `ds/extract.py` devolver todos os valores antes do corte e aplicar `max_tokens` a valores distintos, sem mudar ids de evidência (FR-010).
- [X] T007 Reutilizar um contexto de navegador por viewport em `ds/validation.py`, com o mesmo resultado por exemplo, e medir antes/depois (R-001).

### Tests

- [X] T008 [P] `tests/test_ds_identity.py`: cores próximas e distantes, casca × conteúdo, neutro, vários destaques e empates.
- [X] T009 [P] `tests/test_ds_lean_tokens.py`: escalas, repetição que não consome limite, nomes e ordem de entrada embaralhada.
- [X] T010 [P] Ampliar `tests/test_ds_publication.py`: opcionais publicados, substituídos e removidos; pacote só com os quatro fixos continua válido.

### Critério de Conclusão

`npm.cmd test` sem regressão fora dos cinco contratos novos, quatro travas antigas íntegras e tempo de validação não maior que o da linha de base.

### Registro da Fase

Status: concluída em 2026-12-10.
Feito: modelo canônico, regras puras de cor/contexto e escalas, artefatos opcionais na publicação, limite por valor distinto e validação com um contexto por viewport. `tests/test_ds_validation.py` foi acrescentado para a regressão encontrada em T007.
Contrato: sem contrato nesta fase; contratos 001 a 004 verdes e cinco travas íntegras.
Testes executados: `npm.cmd test` → 199 testes, 194 verdes e os cinco contratos 005 vermelhos como previsto. Quatro capturas regeradas em pasta temporária, mais rápidas que a linha de base.
Pendências: R-012, falha intermitente e anterior à feature no `rename` da publicação, aguarda decisão do usuário.

## Phase 2 - US1: identidade e fundamentos (P1)

### Goal

Reconhecer o site pelo tema, cores, tipografia e abertura, com tokens enxutos e evidências à parte.

### Contrato da fase

`test_us1_visible_identity_lean_tokens_and_separate_evidence`.

### Implementation

- [X] T011 [US1] Criar `ds/snapshot.py` com medição de conteúdo, superfícies e usos visíveis, ocultando overlays, e ligá-lo a `ds/inspect.py` como `ui` opcional (data-model.md; FR-002, FR-018). → contrato: us1
- [X] T012 [US1] Gerar o backdrop do hero sem texto e o véu por contraste em `ds/snapshot.py` e `ds/identity.py` (logic/derivation-and-quality.md §3; FR-011).
- [X] T013 [US1] Completar `ds/identity.py`: tema, destaques, papéis de cor, texto secundário e cores semânticas (FR-002 a FR-005, FR-022). → contrato: us1
- [X] T014 [US1] Completar `ds/lean_tokens.py`: papéis, nomes, teto, evidências e inventário; ajustar `exports()` em `ds/render.py` (FR-008 a FR-010). → contrato: us1
- [X] T015 [US1] Montar escala tipográfica e famílias no modelo a partir do conteúdo principal (FR-006).
- [X] T016 [US1] Reescrever `ds/catalog.py` como `render_catalog(model, layer=None)`, com `ds/catalog.css`: abertura, tipografia, cores, arquivos e estrutura responsiva (contracts/catalog.md; FR-028, FR-029, FR-033). → contrato: us1
- [X] T017 [US1] Criar `ds/evidence_page.py` com item, origem, regra, contextos, limitações e âncora; mover para lá o inventário e as limitações (FR-033, FR-034). → contrato: us1
- [X] T018 [US1] Incorporar só as fontes usadas em `catalog_fonts()` de `ds/render.py` (FR-035).
- [X] T019 [US1] Integrar o modelo em `ds/api.py`, com caminho sem `ui` e versão do gerador `005.1`; manter `report["components"]` e a geração sem rede ou LLM (FR-001, FR-037, FR-039; R-002). → contrato: us1

### Tests

- [X] T020 [P] [US1] Ampliar `tests/test_ds_identity.py` com Chromium: fundo por imagem e gradiente, seções claras e escuras, overlay fixo, página neutra e fonte ausente.
- [X] T021 [US1] Atualizar `tests/test_ds_presentation.py`, `test_ds_curation.py` e `test_ds_catalog.py` ao novo catálogo, preservando a intenção de cada verificação.

### Critério de Conclusão

Contrato us1 verde, contratos 002 e 004 verdes e travas íntegras. Verdant sai com tema escuro e destaque verde-limão em pasta temporária (SC-002, SC-003, SC-008).

### Registro da Fase

Status: concluída em 2026-12-10.
Feito: medição de conteúdo, pintura e usos no navegador (`snapshot.py`); identidade por conteúdo principal (`page_identity.py`, T013); tokens enxutos por papel e inventário (`token_set.py`, T014); modelo, catálogo puro, CSS e página de evidências (`catalog_model.py`, `catalog.py`, `catalog.css`, `evidence_page.py`); fontes filtradas pelo uso; integração em `api.py`. As regras de identidade ficaram em `page_identity.py` e `token_set.py`, além de `identity.py` e `lean_tokens.py` previstos.
Contrato: `test_us1_visible_identity_lean_tokens_and_separate_evidence` verde; contratos 001–004 verdes, cinco travas íntegras.
Testes executados: `npm.cmd test` → 216 testes, 214 verdes (os dois vermelhos são os contratos us3 e us5). Novos: `test_ds_snapshot.py` (identidade em Chromium) e `test_ds_presentation.py`, `test_ds_curation.py`, `test_ds_extraction.py` atualizados ao novo catálogo. Verdant gerado em pasta temporária: escuro, destaque verde-limão, 70 tokens (antes: branco e azul, 10.000).
Pendências: o catálogo do Verdant ainda gasta 105 s (antes 55 s); ver R-013.

## Phase 3 - US2: componentes vivos por variante e estado (P1)

### Goal

Mostrar os componentes do site em HTML/CSS vivo, sem repetição e com seus estados.

### Contrato da fase

`test_us2_live_variants_merge_duplicates_and_expose_declared_states` e `test_hosted_content_drives_identity_and_generation_is_deterministic`.

### Implementation

- [X] T022 [US2] Capturar árvores de componentes em `ds/snapshot.py`, com lista permitida, normalizações, shadow roots e limites (logic/snapshot-and-variants.md §1; FR-015). → contrato: us2
- [X] T023 [US2] Forçar hover, foco e ativo por CDP no alvo e nos ancestrais, guardando só diferenças (logic/snapshot-and-variants.md §5; FR-016; R-003). → contrato: us2
- [X] T024 [US2] Criar `ds/families.py`: classificação por função e estrutura, com links que parecem botão e ícones fora das famílias (§3; FR-012, FR-031).
- [X] T025 [US2] Agrupar variantes por assinatura visual, escolher exemplar e nomear em português (§4; FR-013, FR-014). → contrato: us2, hosted
- [X] T026 [US2] Unir estados da feature 004, forçados e capturados, com origem por estado (§5; FR-016).
- [X] T027 [US2] Renderizar amostras em shadow DOM declarativo, com estado padrão interativo, demais congelados e palco do site (§5-6; FR-017). → contrato: us2
- [X] T028 [US2] Comparar amostra isolada com a referência e cair para imagem com motivo (§6; FR-015; R-004).
- [X] T029 [US2] Incluir código copiável, ocorrências e seletores de cada amostra em `ds/evidence_page.py` (FR-014, FR-033).
- [X] T030 [US2] Excluir a casca de hospedagem de variantes, cores e abertura, mantendo-a nas evidências (FR-018). → contrato: hosted

### Tests

- [X] T031 [P] [US2] `tests/test_ds_families.py`: famílias sem nomes de classe úteis, equivalentes, tamanhos, badge × botão, card × contêiner e ordem embaralhada.
- [X] T032 [P] [US2] `tests/test_ds_snapshot.py` com Chromium: hover de grupo, `@media (hover)`, pseudo-elemento, shadow root, ícone encapsulado, campo com valor digitado omitido, overlay sobre card e componente acima do limite.

### Critério de Conclusão

Contratos us2 e hosted verdes, contratos 002 e 004 verdes e travas íntegras. Duas gerações iguais byte a byte (SC-005, SC-007, SC-009, SC-010).

### Registro da Fase

Status: concluída em 2026-12-10, com T026 parcial.
Feito: árvores de componentes e estados por pseudoclasses forçadas no alvo e nos ancestrais; famílias, variantes e nomes em português (`families.py`); amostras em shadow DOM com estado padrão interativo e demais congelados; verificação de fidelidade com retentativa de largura fixa e queda para imagem com motivo (`fidelity.py`); casca de hospedagem fora das variantes; código copiável nas evidências.
Contrato: `test_us2_live_variants_merge_duplicates_and_expose_declared_states` e `test_hosted_content_drives_identity_and_generation_is_deterministic` verdes; contratos 001–004 verdes, cinco travas íntegras.
Testes executados: 216 testes na suíte completa, 214 verdes. Novos: `test_ds_families.py` (7) e `test_ds_snapshot.py` (9, Chromium). Fidelidade medida nas fixtures: 99–100% (botões, links, card com largura fixa).
Pendências: T026 (unir estados capturados pela feature 004 em contextos não iniciais) não foi feita: só entram estados forçados pelas regras locais do CSS. Os nomes de variantes ainda ficam longos em páginas com muitas variações (ver R-014).

## Phase 4 - US3: conjunto base derivado e operável (P2)

### Goal

Cobrir as mesmas 13 famílias em todo site, identificando o que foi derivado.

### Contrato da fase

`test_us3_base_set_is_derived_in_site_language_and_works_by_keyboard`.

### Implementation

- [X] T033 [US3] Criar `ds/derive.py` com a linguagem formal do site (logic/derivation-and-quality.md §1; FR-021). → contrato: us3
- [X] T034 [US3] Criar `ds/base_components.py` com os 13 modelos só em tokens (§2; FR-019, I-06). → contrato: us3
- [X] T035 [US3] Completar famílias, hierarquias e estados ausentes sem sobrepor o extraído, com regra e evidência do valor-base (§2; FR-020, FR-022, FR-023). → contrato: us3
- [X] T036 [US3] Criar `ds/catalog_runtime.js` para modal, abas, dropdown e aviso; accordion com `<details>`; respeitar menos movimento (FR-025 a FR-027). → contrato: us3
- [X] T037 [US3] Adicionar selos e o seletor de derivados por CSS (FR-023, FR-024, FR-029). → contrato: us3
- [X] T038 [US3] Liberar o runtime por papel `catalog-v5` e hash em `ds/publication.py` e `ds/web.py`, com a mesma política em `<meta>` (contracts/catalog.md; R-005).
- [X] T039 [US3] Atualizar em `tests/test_ds_web.py` e `tests/test_ds_motion.py` a expectativa de CSP; catálogo antigo ou adulterado continua sem script.

### Tests

- [X] T040 [P] [US3] `tests/test_ds_derive.py`: site reto, arredondado, com sombra, escuro, claro e neutro; contraste AA (FR-027); nenhum literal visual nos modelos; precedência do extraído.
- [X] T041 [P] [US3] `tests/test_ds_runtime.py` com Chromium: teclado em cada interação, menos movimento, derivados ocultos, HTTP com sandbox e arquivo local.

### Critério de Conclusão

Contrato us3 verde, anteriores verdes e travas íntegras. As 13 famílias aparecem em uma página simples (SC-006, SC-011, SC-012).

### Registro da Fase

Status: concluída em 2026-12-11.
Feito: linguagem formal do site (`derive.py`: cantos, borda/sombra, densidade, ênfase, movimento) e variáveis `--c-*` calculadas só dos tokens e medidas do site; 13 modelos base só com `var(...)` (`base_components.py`); famílias ausentes inteiras como derivadas, hierarquias de botão que faltam e estados `hover/active/focus/disabled` ausentes, sem tocar no extraído; selos "Derivado" por variante e por estado, regra e evidência na página de evidências; seletor para ocultar derivados; runtime autoral (`catalog_runtime.js`) para modal, abas, dropdown e aviso; amostras congeladas viram `inert`; CSP por hash (`catalog-v5`) em `publication.py`/`web.py`, com a mesma política em `<meta>`. Catálogo antigo, adulterado ou com runtime diferente segue com `script-src 'none'`.
Contrato: `test_us3_base_set_is_derived_in_site_language_and_works_by_keyboard` verde; contratos 001–004 verdes, cinco travas íntegras.
Testes executados: `npm.cmd test` → 248 testes, 247 verdes (o vermelho é o contrato us5, da Phase 7). Novos: `test_ds_derive.py` (21, sem navegador) e `test_ds_runtime.py` (11, Chromium: teclado em cada interação, menos movimento, ocultar derivados, contraste AA dos derivados, HTTP com sandbox e arquivo local). Atualizados: `test_ds_web.py`, `test_ds_motion.py` (CSP por hash; catálogo sem papel, runtime trocado e outros arquivos seguem sem script) e `test_ds_presentation.py` (famílias extraídas × derivadas).
Pendências: (1) descoberto: `add_motion_catalog` regravava o catálogo com CRLF no Windows, o que quebraria o hash do script; corrigido com `newline="\n"` e normalização na verificação. (2) No catálogo do fixture quadrado a variante extraída do botão caiu para a imagem de referência (fidelidade abaixo do limiar); os estados derivados dela são vivos. Ver R-004/T051. (3) T026 continua parcial.

## Phase 5 - US4: layout, ícones e movimento (P2)

### Goal

Demonstrar como o site organiza espaço, ícones e movimento.

### Contrato da fase

Nenhum novo; US4 é visual (justificativa em `plan.md`).

### Implementation

- [X] T042 [US4] Montar contêiner, escala visual de espaço, breakpoints consolidados, raios, bordas e sombras no modelo e no catálogo (FR-007, FR-030).
- [X] T043 [US4] Reconhecer composições recorrentes e mostrar esquema e exemplo real lado a lado, incluindo o hero original (FR-011, FR-030).
- [X] T044 [P] [US4] Montar galeria de ícones e marca, sem repetição por conteúdo do SVG ou da imagem (FR-031).
- [X] T045 [US4] Reunir movimento: transições nos componentes, curvas e durações comparáveis, e exemplos da feature 004 com `[data-motion-static]` e seus controles (FR-032). Contrato 004 verde.

### Tests

- [X] T046 [P] [US4] `tests/test_ds_layout.py`: grade, duas colunas, breakpoints quase iguais, captura só desktop sem afirmar comportamento móvel, ícones repetidos e movimento reduzido.

### Critério de Conclusão

Todos os contratos anteriores verdes e as demonstrações conferidas nas fixtures em 1440 e 390.

### Registro da Fase

Status: concluída em 2026-12-11.
Feito: medição de layout no navegador (`snapshot.LAYOUT_SCRIPT`, `collect_layout`): contêiner (o `max-width` declarado ou a largura centralizada mais comum), composições recorrentes (grade, duas colunas, rodapé, cabeçalho, abertura) com foto de cada uma, ícones e marca. `foundations.py` monta o modelo: contêiner, base do espaçamento (4 ou 8), breakpoints consolidados em régua, composições com esquema ao lado do exemplo real, galeria de ícones sem repetição por conteúdo do SVG e marca, durações e curvas do site. O catálogo ganhou as seções "Layout e espaçamento", "Ícones e marca" e "Movimento". Os exemplos da feature 004 passaram a ser desenhados pelo modelo dentro de "Movimento", com os mesmos ganchos (`#observed-motion`, `iframe[title="Exemplo animado"]`, `[data-motion-static]`); `add_motion_catalog` foi removida. Sem captura móvel, o catálogo diz que o comportamento em telas estreitas não foi verificado.
Contrato: sem contrato nesta fase (US4 é visual); contratos 001–004 e quatro dos cinco de 005 verdes, cinco travas íntegras.
Testes executados: `npm.cmd test` → 257 testes, 256 verdes (o vermelho é o contrato us5, da Phase 7). Novo: `test_ds_layout.py` (9, Chromium: contêiner, escala, breakpoints quase iguais, composições com esquema e foto, ícones repetidos, marca, evidências, demonstração de movimento e menos movimento, 1440 e 390, captura só desktop).
Pendências: o contêiner usa `max-width` declarado, senão a largura centralizada mais comum (heurística geral, calibrar em T051). A foto de cada composição é JPEG de até 1000 px de altura; medir o peso do pacote em T051.

## Phase 6 - Autoverificação e avaliação do limite sem LLM (P1–P2)

### Goal

Corrigir por regra o que ainda sair ruim e entregar as quatro capturas para avaliação do usuário.

### Contrato da fase

Os quatro contratos anteriores permanecem verdes.

### Implementation

- [X] T047 Criar `ds/quality.py` e integrá-lo em `ds/api.py`, com no máximo duas passadas e correção no modelo (logic/derivation-and-quality.md §5; FR-017, FR-040; SC-004).
- [X] T048 Expor em `ds/jobs.py` e `static/design-system.js` extraídos, derivados e pendências, e o link das evidências (FR-034, FR-037).
- [X] T049 Atualizar `design-system-compose` em `.agents/skills/` e `.claude/skills/`: tokens enxutos, inventário, selos e catálogos antigos (R-009).
- [X] T050 Criar `tests/review_ds_limit.py`: gera as quatro capturas em `.cache/ds-limit/review/`, mede SC-001 a SC-012 e monta a folha NeoReader × antes × depois. Forçar o carregamento de imagens antes da foto.
- [X] T051 Rodar a revisão, calibrar regras gerais e limiares (R-004, I-07) e registrar cada ajuste e sua fixture em `verification.md`.
- [X] T053 **PORTÃO DO USUÁRIO (SC-016):** apresentar as quatro capturas e registrar aceite ou ajustes. *Aceito pelo usuário em 2026-12-11, com a limitação R-016 do portfólio mantida.* Pare aqui, mesmo em modo contínuo (I-12). Só depois de T052.

### Tests

- [X] T052 [P] `tests/test_ds_quality.py`: amostra vazia, recurso quebrado, palco ilegível, corte em 390, duplicata, sobreposição, pedido externo e prazo curto.

### Critério de Conclusão

SC-001 a SC-012 e SC-015 medidos nas quatro capturas, com falhas declaradas, e decisão do usuário registrada em T053.

### Registro da Fase

Status: concluída em 2026-12-11. T053: o usuário aceitou o limite sem LLM e manteve R-016 como limitação.
Feito: `quality.py` (medição em 1440 e 390, correção no modelo, no máximo duas passadas, pendências com `item_id`) ligado à geração; resumo extraído/derivado/pendente e link das evidências no resultado do job e na interface; skill `design-system-compose` atualizada nas duas cópias do repositório; `tests/review_ds_limit.py`; calibração geral com as quatro capturas (animações paradas, fidelidade, caixas vazias, links sem texto, destaque opaco, duplicatas por impressão digital, contraste), tudo em `verification.md`.
Contrato: contratos 001–004 e quatro dos cinco de 005 verdes; trava íntegra (ver Phase 8 para a conferência final).
Testes executados: `npm.cmd test` → 268 testes, 267 verdes (o vermelho é o contrato us5, da Phase 7); cinco travas íntegras. Novo: `test_ds_quality.py` (11). Revisão das quatro capturas: 57–165 s, sem corte a 1440 e 390 px, determinismo igual no portfólio.
Pendências: SC-007 não atendido no portfólio (links 1/4, cards 4/8, lista 0/1 como imagem, com motivo); 2 derivados e 35 textos extraídos abaixo de 4,5:1 no Visual-Collaborat; T053 depende do usuário; cópia global da skill em `C:/Users/johns/.codex/skills/` não sincronizada (pergunta ao usuário).

## Phase 7 - US5: camada opcional de LLM (P3)

### Goal

Refinar um catálogo pronto pelo agente do usuário e poder voltar ao original.

### Contrato da fase

`test_us5_refinement_layer_is_validated_typed_and_byte_reversible`.

### Implementation

- [X] T054 [US5] Implementar `export_request` em `ds/refine.py`: alvos, limite de tamanho, limpeza de dados e screenshots opcionais (contracts/refine.md; FR-042 a FR-044). → contrato: us5
- [X] T055 [US5] Implementar a validação por item, incluindo HTML/CSS por lista permitida (FR-045 a FR-049, FR-052). → contrato: us5
- [X] T056 [US5] Aplicar a camada ao modelo em `ds/model.py` e mostrar o selo LLM em `ds/catalog.py` e `ds/evidence_page.py` (FR-029, FR-047, FR-050). → contrato: us5
- [X] T057 [US5] Implementar `apply_response`, `set_enabled` e `remove_layer` pela transação existente; levar a camada antiga como `outdated` em nova geração (I-11; FR-050, FR-051). → contrato: us5
- [X] T058 [P] [US5] Adicionar os comandos `design-system llm-*` em `website_downloader/__main__.py` (FR-041).
- [X] T059 [US5] Adicionar estado, liga/desliga por tipo e remoção em `ds/web.py` e `static/design-system.js`, sem rota que aplique resposta (FR-050).
- [X] T060 [US5] Criar a skill `design-system-refine` em `.agents/skills/` e `.claude/skills/`: aviso de envio, escolha de tipos, leitura só do pedido, resposta JSON e aplicação (FR-041, FR-042, FR-052).

### Tests

- [X] T061 [P] [US5] `tests/test_ds_refine.py`: resposta vazia, parcial e malformada, ids repetidos, HTML/CSS hostil, texto com instruções, dados digitados e parâmetros de URL fora do pedido, crítica conhecida e desconhecida, curadoria, site ocupado, queda durante a aplicação, catálogo antigo e nova geração.

### Critério de Conclusão

5/5 contratos verdes e trava íntegra. Remover a camada devolve os hashes originais (SC-013, SC-014).

### Registro da Fase

Status: concluída em 2026-12-11.
Feito: `refine.py` (pedido com teto de 400 KB e sem campos digitados, parâmetros de URL, caminhos ou seletores; validação por item contra listas permitidas, incluindo HTML/CSS; aplicação, liga/desliga por tipo e remoção pela transação de publicação existente); `model.apply_layer` pura e selo "LLM" no catálogo e nas evidências; a camada de uma geração anterior acompanha a nova geração como desatualizada, sem ser aplicada; comandos `design-system llm-export|llm-apply|llm-toggle|llm-remove`; estado, liga/desliga e remoção na interface e em `GET/POST/DELETE /design-system-api/sites`, sem rota que aplique resposta; skill `design-system-refine` nas duas pastas do repositório.
Contrato: `test_us5_refinement_layer_is_validated_typed_and_byte_reversible` verde; 5/5 contratos de 005 e 001–004 verdes.
Testes executados: `test_ds_refine.py` (16, Chromium): resposta vazia, parcial e malformada, ids repetidos, 30 HTML/CSS hostis recusados um a um, texto com ordens, crítica conhecida e desconhecida, curadoria, site ocupado, queda durante a aplicação, geração nova e HTTP. Suíte completa na Phase 8.
Pendências: o uso com LLM real é prova separada e não foi feito (os testes usam respostas gravadas). Remover a camada devolve os bytes só dentro da mesma versão do gerador (a página é renderizada de novo a partir do modelo). Foi corrigida a ordem de escalas na página de evidências, que dependia da ordem do dicionário.

## Phase 8 - Acabamento

### Goal

Fechar documentação, compatibilidade e evidências.

### Contrato da fase

Todos os contratos 001 a 005.

### Implementation

- [X] T062 Atualizar `tests/smoke_design_system.py` ao novo catálogo e inventário e cobrir evidências, CSP, camada gravada, reinício e cópia da pasta (SC-011 a SC-014).
- [X] T063 [P] Atualizar `README.md`: novo catálogo, arquivos, selos, limites e camada opcional.
- [X] T064 Conferir hashes das quatro capturas e de `design-system/` contra `.cache/ds-limit/baseline/` (FR-038; SC-015). Diferença pedida pelo usuário na interface deve ser identificada como tal.
- [X] T065 Escrever `verification.md` com rastreabilidade FR/SC, medições, limites e provas separadas por tipo; registrar aprendizados em `.planning/memory/design-system-extraction.md` e o backlog.

### Tests

- [X] T066 Rodar `npm.cmd test`, `npm.cmd run test:download`, `smoke_design_system.py`, `smoke_component_capture.py`, `smoke_capture_motion.py` e as cinco travas.

### Critério de Conclusão

Checklist de Release completo. O aceite final continua com o usuário.

### Registro da Fase

Status: concluída em 2026-12-11.
Feito: `smoke_design_system.py` atualizado ao catálogo novo e ao inventário, e estendido para evidências, CSP por hash, camada gravada (liga, desliga, remove), reinício e cópia da pasta; README com o catálogo novo, os arquivos, os selos, os limites e a camada opcional; hashes das quatro capturas e do `design-system/` conferidos contra a linha de base (`check_acervo.sh`: acervo e capturas intactos); `verification.md` com rastreabilidade FR/SC e provas separadas por tipo; memória do projeto e backlog atualizados.
Contrato: 5/5 contratos de 005 e os contratos 001–004 verdes; cinco travas íntegras.
Testes executados: `npm.cmd test` → 284 testes, todos verdes; `npm.cmd run test:download` aprovado; `uv run --locked python tests/smoke_design_system.py`, `tests/smoke_component_capture.py` e `tests/smoke_capture_motion.py` aprovados (logs em `.cache/ds-limit/logs/t066-*.log`).
Pendências: SC-007 no portfólio (R-016) e SC-012 no Visual-Collaborat seguem como limitações declaradas; T026 parcial; uso com LLM real não provado; cópia global da skill de composição não sincronizada; aceite final do usuário.

## Checklist de Release

- [X] Phase 1: modelo e base sem regressão
- [X] Phase 2: identidade, tokens e evidências
- [X] Phase 3: componentes vivos e determinismo (T026 parcial, ver registro)
- [X] Phase 4: conjunto base derivado e operável
- [X] Phase 5: layout, ícones e movimento
- [X] Phase 6: quatro capturas avaliadas pelo usuário sem LLM
- [X] Phase 7: camada LLM validada e reversível
- [X] Phase 8: documentação e evidências
- [X] Todos os testes de contrato verdes e `check-contract-tests.ps1` íntegro nas features 001 a 005
- [X] E2E com Chromium contra servidor local aprovado
- [X] Acervo e capturas preservados por hash
- [X] Nenhuma regra específica de site; padrões reproduzidos em fixtures
- [X] Provas locais, em capturas reais e com LLM real registradas separadamente
- [X] Aceite final registrado pelo usuário (2026-12-11: "Aceita como está", com as limitações declaradas: SC-007 no portfólio por R-016, R-012 só mitigado, LLM real não provado)

## Phase 9: Convergence

Origem: `sdd-converge` de 2026-12-11. Só entram achados acionáveis; limitações já aceitas ou que dependem de decisão do usuário (R-016, R-012, cópia global da skill) ficam em `plan.md`.

- [X] T067 [US3] Corrigir a derivação para que nenhum componente derivado fique abaixo de 4,5:1 (texto sobre superfície, inclusive em estados e variantes), reproduzir o caso do Visual-Collaborat em fixture local e cobrir em `tests/test_ds_derive.py`. Origem: FR-027, SC-012 (achado C-002, HIGH).
- [X] T068 [US2] Concluir T026: unir os estados capturados pela feature 004 em contextos não iniciais aos forçados pelo CSS local, com origem por estado, em `families.py`, sem regra por site. Origem: FR-016, US2/AC2 (achado C-001, MEDIUM).

### Registro da Fase

Status: concluída em 2026-12-11. T026 (Phase 3) também concluída.
Feito: (T067) todo estado derivado, menos `disabled`, leva o texto a 4,5:1 sobre o fundo que de fato tem (`readable_on`); link com fundo próprio segue a regra do botão; `--accent-text` e `--muted` consideram também o painel das faixas alternadas, o que corrigiu 3 títulos de seção da interface a 4,28:1. (T068) o nó guarda `data-capture-node`; `captured_state_index` liga ação de hover/foco da 004 à instância e toma como estado a diferença das propriedades completas contra a observação inicial; capturado vence declarado; cada estado traz `basis` e a página de evidências mostra "Origem dos estados". Dependências de entrada hostil: a evidência malformada não derruba a geração.
Contrato: `check-contract-tests.ps1` nas cinco features: 5/5 casos e SHA256 verificado em todas; contratos de 005: 5/5 verdes (suíte completa). Nenhum arquivo travado foi tocado.
Testes executados: `npm.cmd test` → 295 testes, todos verdes (log em `.cache/ds-limit/logs/t067-t068-npm-test.log`); `uv run --locked python tests/smoke_design_system.py` e `tests/smoke_component_capture.py` aprovados; `check_acervo.sh`: acervo e capturas intactos. Novos: `test_ds_derive.py` (+3), `test_ds_families.py` (+7), `test_ds_snapshot.py` (+1). Prova real: Visual-Collaborat regenerado em 170,8 s com 0 `derived_contrast` e 0 `interface_contrast` (antes 4 e 6); captura local da 004 com hover e foco capturados e `active` declarado. Duas iterações a mais em T067: o foco derivado e o link preenchido só apareceram na captura real.
Pendências: `smoke_capture_motion.py` não foi repetido (a mudança não toca a captura nem o `motion`); SC-007 no portfólio (R-016, aceito em T053); R-012; uso com LLM real não provado; aceite final do usuário. Nas quatro capturas do aceite não há evidências da 004, então T068 só tem efeito em capturas que as tenham.
