# Tasks: Gestão completa pela aplicação web

## Path Conventions

Pacote `website_downloader/` (backend Flask, motor e interface em `templates/` e
`static/`); testes em `tests/` (`unittest`, `discover`); dados em `sites/` e
`design-system/`. `[P]` = pode ser feita em paralelo com as vizinhas.

Contratos travados (não editar): `tests/test_web_management_contract.py`,
`tests/test_claude_design_contract.py`, `tests/test_parallel_capture_contract.py`,
`tests/web_management_fixtures.py`.

## Phase 1 - Fundação

### Goal

Guarda local, travas, troca de pasta, configurações, base de operações e casca em abas.

### Contrato da fase

Nenhum fica verde sozinho; C1 e C2 dependem desta fase.

### Implementation

- [ ] T001 [P] Criar `website_downloader/web_guard.py` (regra de `contracts/web-api.md`) e instalar em `website_downloader/app.py` → contrato: `test_sites_are_listed_with_origin_and_only_the_chosen_one_is_deleted`
- [ ] T002 [P] Criar `website_downloader/busy.py` com travas em arquivo sob a raiz, válidas entre processos (`logic/replace-and-delete.md`)
- [ ] T003 [P] Criar `website_downloader/dirswap.py` com `swap`, `recover`, `purge_trash`, reusando `retrying_replace`
- [ ] T004 Implementar `website_downloader/settings.py` (stub) e as rotas `/api/settings` em `website_downloader/web_management.py` → contrato: `test_saved_settings_drive_download_and_recapture_replaces_only_with_useful_content`
- [ ] T005 Em `website_downloader/app.py`, completar `POST /start-download` com `settings.capture`
- [ ] T006 [P] Adicionar `cache_dir` opcional a `capture_site` (`capture.py`) e `capture_with_options` (`service.py`)
- [ ] T007 [P] Criar `website_downloader/operations_log.py` (marcadores, `interrupted`) e `GET /api/operations`; `_enqueue` aceita `release` e marca início/fim
- [ ] T008 [P] Adicionar `app-settings.json` e `design-system/claude/` ao `.gitignore`
- [ ] T009 Chamar `dirswap.recover()` e `purge_trash()` em `app.main()` e antes das listagens
- [ ] T023 [US3] Casca em abas em `templates/index.html` e `design_system_panel.html` (DOM em `contracts/web-api.md`, ARIA e teclado): mover os campos de opção para `panel-settings`, mantendo ids e o JS atual funcionando; CSS em `static/app.css`, abas em `static/tabs.js` → contrato: `test_saved_settings_drive_download_and_recapture_replaces_only_with_useful_content`
- [ ] T029 [US3] Atualizar os smokes existentes (`smoke_download.py`, `smoke_design_system.py`, `smoke_component_capture.py`, `smoke_capture_motion.py`) para abrir a aba antes de preencher opções, sem reduzir asserções

### Tests

- [ ] T010 [P] `tests/test_local_protection.py`: GET com `Host` estranho, POST sem cabeçalhos, leitores/escritor em dois processos reais, trava de processo morto liberada, journal interrompido em cada fase, settings ilegível

### Critério de Conclusão

`npm.cmd test` sem regressão fora dos contratos ainda vermelhos; rotas
`/api/settings` e `/api/operations` respondem; os quatro smokes existentes passam com
as abas.

### Registro da Fase

Status:
Feito:
Contrato:
Testes executados:
Pendências:

## Phase 2 - US1: gerenciar sites (P1)

### Goal

Listar, informar origem, excluir e recapturar pela API.

### Contrato da fase

`test_sites_are_listed_with_origin_and_only_the_chosen_one_is_deleted` e
`test_saved_settings_drive_download_and_recapture_replaces_only_with_useful_content`.

`uv run --locked python -m unittest discover -s tests -p "test_web_management_contract.py" -v`

### Implementation

- [ ] T011 [US1] Listagem e `.library.json` em `website_downloader/library.py`, com cache por `(mtime, tamanho)`; rotas `GET /api/library/sites` e `PUT …/origin`; publicação interrompida listada como `incomplete` → contrato C1
- [ ] T012 [US1] Exclusão em `library.py` e rota `DELETE` (`logic/replace-and-delete.md`) → contrato C1
- [ ] T013 [US1] Recaptura: runner em `library.py` + rota em `web_management.py` usando o `_enqueue` de `app.py`; campos `replaced`/`replaced_capture_id` → contrato C2
- [ ] T014 [US1] Trava compartilhada em reprocessar/complementar, na web (`app.py:capture_operation`) e no CLI (`__main__.py:operations_main`)
- [ ] T015 [US1] Rota `/library-files/sites/<id>/<caminho>` com CSP e ACAO de fontes em `web_management.py`

### Tests

- [ ] T016 [P] [US1] `tests/test_library.py`: legado sem `capture.json`, recaptura de legado (com e sem URL), falha de rename na exclusão mantém o item, fonte servida com ACAO `null`, `.publishing` recente fica oculto, CLI recusa com código 2 captura travada pelo servidor

### Critério de Conclusão

Os 2 contratos acima verdes e trava íntegra; `npm.cmd test` sem regressão.

### Registro da Fase

Status:
Feito:
Contrato:
Testes executados:
Pendências:

## Phase 3 - US2: gerenciar design systems (P1)

### Goal

Listar os três tipos e a versão do Claude, abrir com isolamento, excluir e gerar com
as travas.

### Contrato da fase

`test_every_kind_of_design_system_is_listed_and_only_the_chosen_one_is_deleted`
(mesmo comando da fase 2 → 3/3).

### Implementation

- [ ] T017 [US2] Listagem em `library.py`: tipos, vínculo com a captura (leitura só do começo do relatório), avisos, estado da versão do Claude → contrato C3
- [ ] T018 [US2] Exclusão de design system e da versão do Claude (`publisher.transaction` para gerados) → contrato C3
- [ ] T019 [US2] `/library-files/ds|claude/…` com as CSPs do contrato HTTP → contrato C3
- [ ] T020 [US2] `delete_design_systems` na exclusão de site, com todas as travas antes de apagar
- [ ] T021 [US2] `design_system/web.py` e `jobs.py`: travas via `on_finish`, limites de `settings.generation`, `replaces_manual` no `resolve`

### Tests

- [ ] T022 [P] [US2] Em `tests/test_library.py`: vínculo por `site_key` após recaptura, exclusão recusada durante geração (409), `delete_design_systems`, id malicioso → 404

### Critério de Conclusão

Contrato C3 verde; 001, 002 e 005 seguem íntegros e verdes.

### Registro da Fase

Status:
Feito:
Contrato:
Testes executados:
Pendências:

## Phase 4 - US3: interface em abas e minimalista (P1)

### Goal

Acervo e configurações utilizáveis dentro das abas da Fase 1; andamento que sobrevive
a recarregar.

### Contrato da fase

A estrutura das abas já é coberta pelo contrato da Fase 2; o restante é validado por
smoke com Chromium.

### Implementation

- [ ] T024 [US3] Aba Sites em `static/library.js`: lista, URL como link, origem manual, abrir, exportar ZIP, relatório, reprocessar/complementar (painel existente, pré-selecionado), recapturar, gerar design system, excluir com confirmação (nome, tamanho, irreversível, caixa “excluir também os design systems” desmarcada, aviso de parcial na recaptura)
- [ ] T025 [US3] Aba Design systems: lista por tipo, abrir, gerar, regerar, excluir com aviso extra para antigo/composto, confirmação quando `replaces_manual`
- [ ] T026 [US3] Aba Configurações em `static/settings.js`: captura, movimento, geração, paralelismo, Claude; restaurar padrões; a tela inicial envia só a URL
- [ ] T027 [US3] Reanexar operações de `GET /api/operations` ao carregar; logs recolhidos, resumo sempre visível

### Tests

- [ ] T028 [US3] Criar `tests/smoke_web_management.py` (raiz temporária, Chromium, fixture local): baixar só com URL, recarregar no meio, recapturar, excluir, gerar e excluir design system, persistir configuração, 390 px sem overflow horizontal

### Critério de Conclusão

Smoke novo e os quatro existentes aprovados; `test_ds_web` e `test_downloader`
verdes; contrato da Fase 2 continua verde.

### Registro da Fase

Status:
Feito:
Contrato:
Testes executados:
Pendências:

## Phase 5 - US4: versão pelo Claude (P2)

### Goal

Gerar, acompanhar, cancelar e abrir a versão do Claude.

### Contrato da fase

`test_claude_runs_confined_and_only_valid_output_replaces_the_version`

`uv run --locked python -m unittest discover -s tests -p "test_claude_design_contract.py" -v`

### Implementation

- [ ] T030 [US4] `claude_design/cli.py`: localizar, `status()`, `build_command`, `run` com stream-json UTF-8, cancelamento, prazo e `atexit` (`logic/claude-design.md`) → contrato C5
- [ ] T031 [P] [US4] `claude_design/bundle.py` e `prompt.md` (três seções `data-section` e marcações de interação) → contrato C5
- [ ] T032 [P] [US4] `claude_design/live.py`: reusar `BrowserCaptureAdapter` para estado inicial desktop/mobile e antes/depois das interações seguras, com `live/index.md` (90 s)
- [ ] T033 [P] [US4] `claude_design/validate.py`: regras que recusam (inclui seções e rolagem horizontal) e avisos (contraste, famílias ausentes) → contrato C5
- [ ] T053 [P] [US4] `claude_design/runtime.js` (autoral, sem alterar `catalog_runtime.js`), injeção após validar e política por hash em `/library-files/claude/…` → contrato C5
- [ ] T034 [US4] `generate_claude_version` em `claude_design/__init__.py`, publicação por `dirswap.swap` → contrato C5
- [ ] T035 [US4] `claude_design/jobs.py` e rotas `/api/claude/*` (consentimento, um por vez, SSE, cancelar, travas, marcador de operação)
- [ ] T054 [US4] Smoke do runtime em Chromium: abas, diálogo, dropdown e aviso por mouse e teclado, sem requisições e sem erros de console
- [ ] T036 [US4] UI: avisos de contraste e botão nas duas abas (oferecer gerar o catálogo antes), aviso de consentimento, progresso, cancelar, abrir ao lado do original, resumo das mudanças, selo “desatualizada”, excluir versão; status e modelo em Configurações

### Tests

- [ ] T037 [P] [US4] `tests/test_claude_design.py`: parser de eventos (inclui tipos desconhecidos), prazo e cancelamento com processo falso, `status()` sem CLI/sem login/versão antiga, consentimento 409, modelo inválido, limites do pacote, coleta ao vivo em fixture local com menu e abas (estados presentes), avisos de contraste
- [ ] T038 [US4] Uma execução real pelo quickstart (consome o plano do usuário): registrar tempo, custo informado e resultado, separados dos testes com fake

### Critério de Conclusão

Contrato C5 verde e trava íntegra; T038 registrado.

### Registro da Fase

Status:
Feito:
Contrato:
Testes executados:
Pendências:

## Phase 6 - US5: captura paralela (P2)

### Goal

Mesma captura, em menos tempo.

### Contrato da fase

`test_parallel_capture_overlaps_work_and_keeps_the_same_content`

`uv run --locked python -m unittest discover -s tests -p "test_parallel_capture_contract.py" -v`

### Implementation

- [ ] T039 [US5] Conferir `tests/benchmark_parallel.py --degrees 1` contra a linha de base de `research.md` **antes** de mudar o motor (máquina ou acervo diferentes mudam o número)
- [ ] T040 [US5] `browser_capture.py`: extrair `_open_page` sem mudar comportamento; rodar a suíte
- [ ] T041 [US5] Lanes de estado e integração ordenada (`logic/parallel-capture.md` §2) → contrato C4
- [ ] T042 [US5] `capture_many` + lotes em `capture.py:_acquire`, semáforo por captura e teto do processo (§1) → contrato C4
- [ ] T043 [P] [US5] Reescrita offline em processos (`offline.py`, `capture.py:_transform`) (§3)
- [ ] T044 [P] [US5] Validação offline em paralelo (`validation.py`) (§4)
- [ ] T045 [US5] Padrão `parallelism=3` em `CaptureOptions`; `--parallelism` em `__main__.py`; grau efetivo no relatório

### Tests

- [ ] T046 [US5] `tests/test_capture_parallel.py` (lista em `logic/parallel-capture.md`)
- [ ] T047 [US5] Rodar o benchmark e registrar medianas e cobertura (SC-005, SC-006)

### Critério de Conclusão

Contrato C4 verde (3 execuções seguidas, sem intermitência); contratos 001, 003 e 004
verdes; números do benchmark registrados, atingindo ou não as metas.

### Registro da Fase

Status:
Feito:
Contrato:
Testes executados:
Pendências:

## Phase 7 - Polish

### Goal

Documentar, verificar tudo e apresentar para aceite.

### Contrato da fase

Os 5 da feature e os das features 001–005.

### Implementation

- [ ] T048 [P] Atualizar `README.md` (abas, exclusão, recaptura, configurações, Claude, paralelismo, novas rotas)
- [ ] T049 [P] Ajustar `.agents/skills/design-system-refine/SKILL.md` só se a descrição “não chama LLM” ficar incorreta para o projeto
- [ ] T050 Criar `.sdd/specs/006-gestao-web-claude/verification.md` com rastreabilidade FR/SC e limitações
- [ ] T051 Registrar em `.planning/memory/web-management.md` o que só a execução revelar

### Tests

- [ ] T052 Rodar todo o `quickstart.md`, inclusive o cenário manual

### Critério de Conclusão

Checklist abaixo completo; aceite humano permanece pendente.

### Registro da Fase

Status:
Feito:
Contrato:
Testes executados:
Pendências:

## Checklist de Release

- [ ] Fundação: guarda, travas, troca com journal e configurações
- [ ] US1: listar, excluir, recapturar
- [ ] US2: design systems dos três tipos
- [ ] US3: abas e tela minimalista, smokes aprovados
- [ ] US4: versão do Claude, com uma execução real registrada
- [ ] US5: paralelismo com benchmark registrado
- [ ] `npm.cmd test` e os cinco smokes aprovados; lint/tipos/build não aplicáveis
- [ ] Todos os testes de contrato verdes e `check_contract_tests.py` íntegro (001–006)
- [ ] Mudança de captura genérica, com fixture local e riscos registrados (constitution VI)
- [ ] Nenhuma exclusão ou recaptura executada no acervo real durante os testes
- [ ] README, backlog e verification coerentes; limitações visíveis
- [ ] Aceite final do usuário solicitado (inclui SC-007)
