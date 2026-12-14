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

- [X] T001 [P] Criar `website_downloader/web_guard.py` (regra de `contracts/web-api.md`) e instalar em `website_downloader/app.py` → contrato: `test_sites_are_listed_with_origin_and_only_the_chosen_one_is_deleted`
- [X] T002 [P] Criar `website_downloader/busy.py` com travas em arquivo sob a raiz, válidas entre processos (`logic/replace-and-delete.md`)
- [X] T003 [P] Criar `website_downloader/dirswap.py` com `swap`, `recover`, `purge_trash`, reusando `retrying_replace`
- [X] T004 Implementar `website_downloader/settings.py` (stub) e as rotas `/api/settings` em `website_downloader/web_management.py` → contrato: `test_saved_settings_drive_download_and_recapture_replaces_only_with_useful_content`
- [X] T005 Em `website_downloader/app.py`, completar `POST /start-download` com `settings.capture`
- [X] T006 [P] Adicionar `cache_dir` opcional a `capture_site` (`capture.py`) e `capture_with_options` (`service.py`)
- [X] T007 [P] Criar `website_downloader/operations_log.py` (marcadores, `interrupted`) e `GET /api/operations`; `_enqueue` aceita `release` e marca início/fim
- [X] T008 [P] Adicionar `app-settings.json` e `design-system/claude/` ao `.gitignore`
- [X] T009 Chamar `dirswap.recover()` e `purge_trash()` em `app.main()` e antes das listagens
- [X] T023 [US3] Casca em abas em `templates/index.html` e `design_system_panel.html` (DOM em `contracts/web-api.md`, ARIA e teclado): mover os campos de opção para `panel-settings`, mantendo ids e o JS atual funcionando; CSS em `static/app.css`, abas em `static/tabs.js` → contrato: `test_saved_settings_drive_download_and_recapture_replaces_only_with_useful_content`
- [X] T029 [US3] Atualizar os smokes existentes (`smoke_download.py`, `smoke_design_system.py`, `smoke_component_capture.py`, `smoke_capture_motion.py`) para abrir a aba antes de preencher opções, sem reduzir asserções

### Tests

- [X] T010 [P] `tests/test_local_protection.py`: GET com `Host` estranho, POST sem cabeçalhos, leitores/escritor em dois processos reais, trava de processo morto liberada, journal interrompido em cada fase, settings ilegível

### Critério de Conclusão

`npm.cmd test` sem regressão fora dos contratos ainda vermelhos; rotas
`/api/settings` e `/api/operations` respondem; os quatro smokes existentes passam com
as abas.

### Registro da Fase

Status: concluída em 2026-12-12; modo contínuo.
Feito: T001–T010, T023 e T029; 15 testes próprios, raízes temporárias e processos reais.
Contrato: nenhum contrato fica verde sozinho nesta fase. `uv run --locked python .tools/check_contract_tests.py --slug 006-gestao-web-claude`: 5 casos/4 arquivos, trava íntegra. Vermelho inicial C1/C3: 501; C2: abas ausentes, conforme esperado.
Testes executados: `uv run --locked python -m unittest discover -s tests -p "test_local_protection.py" -v` (15/15); `uv run --locked python -m unittest discover -s tests -p "test_downloader.py" -v` (17/17); `uv run --locked python -m unittest discover -s tests -p "test_ds_web.py" -v` (5/5). `npm.cmd test`: 315 casos em 907,439 s, 310 aprovados e somente 5 contratos da 006 vermelhos pelos motivos esperados. `uv run --locked python tests/smoke_download.py`, `uv run --locked python tests/smoke_design_system.py`, `uv run --locked python tests/smoke_component_capture.py`, `uv run --locked python tests/smoke_capture_motion.py`: aprovados; execução isolada do último aprovada. Evidências em `.cache/verification-006/`. Travas 001–006 íntegras. Inspeção visual dos três painéis em 390/1440 px sem overflow ou erro JS.
Pendências: instabilidade de replay R-012 aberta para investigação no gate final. Quatro smokes vistos verdes; `smoke_capture_motion.py` exigiu corrigir a espera pela entrada na fila e abrir Configurações no check mobile. Uma execução adicional falhou em replay e a repetição isolada passou: instabilidade aberta (R-012), não baseline estável. Modo contínuo autorizado pelo usuário.

## Phase 2 - US1: gerenciar sites (P1)

### Goal

Listar, informar origem, excluir e recapturar pela API.

### Contrato da fase

`test_sites_are_listed_with_origin_and_only_the_chosen_one_is_deleted` e
`test_saved_settings_drive_download_and_recapture_replaces_only_with_useful_content`.

`uv run --locked python -m unittest discover -s tests -p "test_web_management_contract.py" -v`

### Implementation

- [X] T011 [US1] Listagem e `.library.json` em `website_downloader/library.py`, com cache por `(mtime, tamanho)`; rotas `GET /api/library/sites` e `PUT …/origin`; publicação interrompida listada como `incomplete` → contrato C1
- [X] T012 [US1] Exclusão em `library.py` e rota `DELETE` (`logic/replace-and-delete.md`) → contrato C1
- [X] T013 [US1] Recaptura: runner em `library.py` + rota em `web_management.py` usando o `_enqueue` de `app.py`; campos `replaced`/`replaced_capture_id` → contrato C2
- [X] T014 [US1] Trava compartilhada em reprocessar/complementar, na web (`app.py:capture_operation`) e no CLI (`__main__.py:operations_main`)
- [X] T015 [US1] Rota `/library-files/sites/<id>/<caminho>` com CSP e ACAO de fontes em `web_management.py`

### Tests

- [X] T016 [P] [US1] `tests/test_library.py`: legado sem `capture.json`, recaptura de legado (com e sem URL), falha de rename na exclusão mantém o item, fonte servida com ACAO `null`, `.publishing` recente fica oculto, CLI recusa com código 2 captura travada pelo servidor

### Critério de Conclusão

Os 2 contratos acima verdes e trava íntegra; `npm.cmd test` sem regressão.

### Registro da Fase

Status: concluída em 2026-12-12.
Feito: T011–T016; listagem com leitura limitada/cache de relatórios, origem manual separada, exclusão por rename, recaptura com staging/journal, arquivos com CSP e travas compartilhadas web/CLI.
Contrato: `uv run --locked python -m unittest discover -s tests -p "test_web_management_contract.py" -v`: C1 e C2 verdes (2/2 da fase); C3 ainda 501 esperado para US2. `uv run --locked python .tools/check_contract_tests.py --slug 006-gestao-web-claude`: trava íntegra (5 casos/4 arquivos).
Testes executados: `uv run --locked python -m unittest discover -s tests -p "test_library.py" -v` (7/7), `test_local_protection.py` (15/15), `test_downloader.py` (17/17), `test_capture_operations.py` (5/5), `test_capture_scheduler.py` (3/3), `test_capture_progress.py` (3/3), usando o mesmo comando discover com cada padrão. Sem regressão nos 50 testes afetados. Suíte completa fica para o gate final conforme execução proporcional 5d/5e; linha de base da Fundação registrada acima.
Pendências: UI destas ações entra na US3. Vínculos/exclusão conjunta com design systems entram na US2. Instabilidade transversal R-012 continua aberta.

## Phase 3 - US2: gerenciar design systems (P1)

### Goal

Listar os três tipos e a versão do Claude, abrir com isolamento, excluir e gerar com
as travas.

### Contrato da fase

`test_every_kind_of_design_system_is_listed_and_only_the_chosen_one_is_deleted`
(mesmo comando da fase 2 → 3/3).

### Implementation

- [X] T017 [US2] Listagem em `library.py`: tipos, vínculo com a captura (leitura só do começo do relatório), avisos, estado da versão do Claude → contrato C3
- [X] T018 [US2] Exclusão de design system e da versão do Claude (`publisher.transaction` para gerados) → contrato C3
- [X] T019 [US2] `/library-files/ds|claude/…` com as CSPs do contrato HTTP → contrato C3
- [X] T020 [US2] `delete_design_systems` na exclusão de site, com todas as travas antes de apagar
- [X] T021 [US2] `design_system/web.py` e `jobs.py`: travas via `on_finish`, limites de `settings.generation`, `replaces_manual` no `resolve`

### Tests

- [X] T022 [P] [US2] Em `tests/test_library.py`: vínculo por `site_key` após recaptura, exclusão recusada durante geração (409), `delete_design_systems`, id malicioso → 404

### Critério de Conclusão

Contrato C3 verde; 001, 002 e 005 seguem íntegros e verdes.

### Registro da Fase

Status: concluída em 2026-12-12.
Feito: T017–T022; inventário dos três tipos e da versão do Claude, vínculos por captura/site, exclusão isolada/conjunta com todas as travas, CSPs, settings de geração, aviso de catálogo manual e `on_finish` dos jobs.
Contrato: `uv run --locked python -m unittest discover -s tests -p "test_web_management_contract.py" -v`: 3/3 verdes (C1–C3). Travas 001–006 íntegras (comando por slug: `uv run --locked python .tools/check_contract_tests.py --slug <slug>`).
Testes executados: `uv run --locked python -m unittest discover -s tests -p "test_library.py" -v` (13/13), `test_ds_web.py` (5/5), `test_capture_complete_contract.py` (5/5), `test_design_system_contract.py` (5/5), `test_ds_limit_contract.py` (5/5), cada qual com o mesmo comando discover. 002 emitiu warnings de coroutine/event loop e exceções de destrutor ignoradas, já observados na suíte da Fundação; assertions verdes, sem afirmar logs limpos.
Pendências: UI na US3; Claude executável na US4. R-012 continua aberta. Suíte completa será repetida no gate final; contratos afetados validados nesta fase.

## Phase 4 - US3: interface em abas e minimalista (P1)

### Goal

Acervo e configurações utilizáveis dentro das abas da Fase 1; andamento que sobrevive
a recarregar.

### Contrato da fase

A estrutura das abas já é coberta pelo contrato da Fase 2; o restante é validado por
smoke com Chromium.

### Implementation

- [X] T024 [US3] Aba Sites em `static/library.js`: lista, URL como link, origem manual, abrir, exportar ZIP, relatório, reprocessar/complementar (painel existente, pré-selecionado), recapturar, gerar design system, excluir com confirmação (nome, tamanho, irreversível, caixa “excluir também os design systems” desmarcada, aviso de parcial na recaptura)
- [X] T025 [US3] Aba Design systems: lista por tipo, abrir, gerar, regerar, excluir com aviso extra para antigo/composto, confirmação quando `replaces_manual`
- [X] T026 [US3] Aba Configurações em `static/settings.js`: captura, movimento, geração, paralelismo, Claude; restaurar padrões; a tela inicial envia só a URL
- [X] T027 [US3] Reanexar operações de `GET /api/operations` ao carregar; logs recolhidos, resumo sempre visível

- [X] T057 [US3] Descoberta durante T028: reutilizar a origem manual de `sites/.library.json` no seletor/resolve de geração para não pedir a mesma URL novamente; teste de preservação do legado.
- [X] T056 [US3] Descoberta durante T028: isolar também `smoke_download.py` em raiz temporária (com cópia do pacote para CLI/restart), pois a nova persistência de configurações não pode escrever nos padrões reais do usuário.
- [X] T055 [US3] Descoberta durante T024: exportar ZIP também de captura legada sem `capture_id`, por `/api/library/sites/<id>/archive`, reutilizando o exportador existente.

### Tests

- [X] T028 [US3] Criar `tests/smoke_web_management.py` (raiz temporária, Chromium, fixture local): baixar só com URL, recarregar no meio, recapturar, excluir, gerar e excluir design system, persistir configuração, 390 px sem overflow horizontal

### Critério de Conclusão

Smoke novo e os quatro existentes aprovados; `test_ds_web` e `test_downloader`
verdes; contrato da Fase 2 continua verde.

### Registro da Fase

Status: concluída em 2026-12-12.
Feito: T024–T027 e T055–T057; UI dos acervos com ações e confirmações, settings com salvar/restaurar, request de download só com URL, resumo ativo e histórico recolhido, reanexo por operação da aba após recarga. Nova listagem evita o endpoint que carrega relatórios de até 145 MB.
Contrato: `uv run --locked python -m unittest discover -s tests -p "test_web_management_contract.py" -v`: 3/3 verdes; `uv run --locked python .tools/check_contract_tests.py --slug 006-gestao-web-claude`: trava íntegra.
Testes executados: `uv run --locked python tests/smoke_web_management.py`: aprovado duas vezes (captura/recaptura/geração reais, reload, exclusão, configurações, legado ZIP, 390 px); `uv run --locked python tests/smoke_download.py`, `uv run --locked python tests/smoke_design_system.py`, `uv run --locked python tests/smoke_component_capture.py`: aprovados. `test_library.py` 14/14, `test_downloader.py` 17/17, `test_ds_web.py` 5/5, cada um por `uv run --locked python -m unittest discover -s tests -p "<arquivo>" -v`. `node --check` nos três JS novos/alterados, `git diff --check` aprovados. Evidências `.cache/verification-006/us3-*`.
Pendências: `uv run --locked python tests/smoke_capture_motion.py` aprovado isoladamente após esperar o estado real da fila; stderr ainda contém avisos do logger HTTP usando o stream fechado durante o encerramento do smoke, sem falha de assertion. R-012 permanece aberta. Durante os testes: abrir logs recolhidos no smoke; ocultar resultado anterior antes de await de settings na geração para evitar ler a geração errada (corrigidos inline, duas iterações dos smokes antigos). Configuração real do usuário não criada/alterada.

## Phase 5 - US4: versão pelo Claude (P2)

### Goal

Gerar, acompanhar, cancelar e abrir a versão do Claude.

### Contrato da fase

`test_claude_runs_confined_and_only_valid_output_replaces_the_version`

`uv run --locked python -m unittest discover -s tests -p "test_claude_design_contract.py" -v`

### Implementation

- [X] T030 [US4] `claude_design/cli.py`: localizar, `status()`, `build_command`, `run` com stream-json UTF-8, cancelamento, prazo e `atexit` (`logic/claude-design.md`) → contrato C5
- [X] T031 [P] [US4] `claude_design/bundle.py` e `prompt.md` (três seções `data-section` e marcações de interação) → contrato C5
- [X] T032 [P] [US4] `claude_design/live.py`: reusar `BrowserCaptureAdapter` para estado inicial desktop/mobile e antes/depois das interações seguras, com `live/index.md` (90 s)
- [X] T033 [P] [US4] `claude_design/validate.py`: regras que recusam (inclui seções e rolagem horizontal) e avisos (contraste, famílias ausentes) → contrato C5
- [X] T053 [P] [US4] `claude_design/runtime.js` (autoral, sem alterar `catalog_runtime.js`), injeção após validar e política por hash em `/library-files/claude/…` → contrato C5
- [X] T034 [US4] `generate_claude_version` em `claude_design/__init__.py`, publicação por `dirswap.swap` → contrato C5
- [X] T035 [US4] `claude_design/jobs.py` e rotas `/api/claude/*` (consentimento, um por vez, SSE, cancelar, travas, marcador de operação)
- [X] T054 [US4] Smoke do runtime em Chromium: abas, diálogo, dropdown e aviso por mouse e teclado, sem requisições e sem erros de console
- [X] T036 [US4] UI: avisos de contraste e botão nas duas abas (oferecer gerar o catálogo antes), aviso de consentimento, progresso, cancelar, abrir ao lado do original, resumo das mudanças, selo “desatualizada”, excluir versão; status e modelo em Configurações

### Tests

- [X] T037 [P] [US4] `tests/test_claude_design.py`: parser de eventos (inclui tipos desconhecidos), prazo e cancelamento com processo falso, `status()` sem CLI/sem login/versão antiga, consentimento 409, modelo inválido, limites do pacote, coleta ao vivo em fixture local com menu e abas (estados presentes), avisos de contraste
- [X] T038 [US4] Uma execução real pelo quickstart (consome o plano do usuário): registrar tempo, custo informado e resultado, separados dos testes com fake

### Critério de Conclusão

Contrato C5 verde e trava íntegra; T038 registrado.

### Registro da Fase

Status: concluída em 2026-12-12, com prova real separada.
Feito: T030–T037, T053–T054. CLI atual 2.1.346 com as quatro flags verificadas em `--help`; ferramentas fixas, modelo validado (também recusa prefixo de opção), env sem chaves, inputs copiados e saída separada; coleta ao vivo com estados; validação de referências/HTML/CSS/layout e avisos; runtime por hash; jobs com consentimento e cancelamento; interface nas duas abas.
Contrato: `uv run --locked python -m unittest discover -s tests -p "test_claude_design_contract.py" -v`: 1/1 verde (C5); trava 006 íntegra. `catalog_runtime.js` não alterado.
Testes executados: `uv run --locked python -m unittest discover -s tests -p "test_claude_design.py" -v` (10/10); `uv run --locked python -m unittest discover -s tests -p "test_claude_runtime.py" -v` (1/1, Chromium real sob CSP por hash); `test_local_protection.py` 15/15. Casos de comando e stream UTF-8 repetidos após ajustes, verdes (`-k command` e `-k stream`). `uv run --locked python tests/smoke_claude_real.py --run-real --model haiku --cancel-check` em andamento; referência é fixture localhost, não acervo do usuário, e usa o plano real.
Pendências: avaliação humana SC-007 permanece pendente; R-012 transversal aberta. T038 aprovada em `.cache/verification-006/claude-real-a86034e1f0/result.json`: CLI 2.1.346, Haiku, 242,782 s ponta a ponta, `total_cost_usd` informado pelo CLI 0,05187953 (não equivale a cobrança confirmada do plano). Referência ao vivo coletada com antes/depois em `live-index.md`; um aviso de contraste (publicável por FR-022); desktop/mobile sem overflow; abas/diálogo/menu usados; segunda execução real cancelada após init. Captura, catálogo original e versão anterior após cancelamento preservados por hashes; nenhum erro JS. Um teste adicional recusa ferramentas inesperadas no init (verde); modelo com prefixo de opção recusado. Não executar novamente o cenário pago só para repetir evidência sem mudança no caminho do CLI.

## Phase 6 - US5: captura paralela (P2)

### Goal

Mesma captura, em menos tempo.

### Contrato da fase

`test_parallel_capture_overlaps_work_and_keeps_the_same_content`

`uv run --locked python -m unittest discover -s tests -p "test_parallel_capture_contract.py" -v`

### Implementation

- [X] T039 [US5] Conferir `tests/benchmark_parallel.py --degrees 1` contra a linha de base de `research.md` **antes** de mudar o motor (máquina ou acervo diferentes mudam o número)
- [X] T040 [US5] `browser_capture.py`: extrair `_open_page` sem mudar comportamento; rodar a suíte
- [X] T041 [US5] Lanes de estado e integração ordenada (`logic/parallel-capture.md` §2) → contrato C4
- [X] T042 [US5] `capture_many` + lotes em `capture.py:_acquire`, semáforo por captura e teto do processo (§1) → contrato C4
- [X] T043 [P] [US5] Reescrita offline em processos (`offline.py`, `capture.py:_transform`) (§3)
- [X] T044 [P] [US5] Validação offline em paralelo (`validation.py`) (§4)
- [X] T045 [US5] Padrão `parallelism=3` em `CaptureOptions`; `--parallelism` em `__main__.py`; grau efetivo no relatório
- [X] T058 [US5] Descoberta durante T047: usar o grau efetivo também na validação e liberar reservas mesmo se a limpeza de corpos falhar; verificar ambos
- [X] T059 [US5] Descoberta durante T047: sobrepor os modos iniciais após a primeira navegação resolver a origem, sem ampliar escopo; conferir conteúdo e benchmark
- [X] T060 [US5] Descoberta bloqueante durante T047: serialização visual em documento inerte para evitar requisições e construtores causados pela própria cópia; provar ausência de efeitos e repetir cobertura/benchmark

### Tests

- [X] T046 [US5] `tests/test_capture_parallel.py` (lista em `logic/parallel-capture.md`)
- [X] T047 [US5] Rodar o benchmark e registrar medianas e cobertura (SC-005, SC-006)

### Critério de Conclusão

Contrato C4 verde (3 execuções seguidas, sem intermitência); contratos 001, 003 e 004
verdes; números do benchmark registrados, atingindo ou não as metas.

### Registro da Fase

Status: Concluída; seguir Polish em modo contínuo.
Feito: T039–T047/T058–T060 concluídas. Grau padrão3, lanes privadas, lotes/modos iniciais com origem resolvida, teto6 e grau efetivo inclusive na validação, processo de rewrite com fallback, validação ordenada, serialização inerte sem I/O/construtores colaterais.
Contrato: C4 emendado por aprovação explícita (R-015), três execuções consecutivas verdes em50,191/57,198/56,141s; trava006 e001–005 íntegras. Contratos001/003/004:15/15 verdes por comandos discover reais.
Testes executados: `test_capture_parallel.py`12/12 em56,004s; teste adicional modos iniciais com paridade1/3 em10,867s; serialização sem efeitos em3,118s; modern_resources5/5, browser_capture4/4, capture_components4/4. Benchmark final `uv run --locked python tests/benchmark_parallel.py --degrees 1,3 --runs 3`: aprovado, `.cache/parallel-006/20261212T150650.json`, A80,45→46,30s (42,4%), B19,50→12,64s (35,2%). Mesma cobertura nos dois graus e nas três rodadas: A3p/6modos/30capturados/0falhos/4ignorados/60recursos; B1p/1modo/9capturados/0falhos/0ignorados/18recursos. Aquecimento também igual após correção.
Pendências: gate integrado e cinco smokes finais na Polish; R-012 e SC-007 humano continuam abertos. Medições intermediárias reprovadas preservadas em R-017/R-018; não foram substituídas nem os critérios afrouxados.

## Phase 7 - Polish

### Goal

Documentar, verificar tudo e apresentar para aceite.

### Contrato da fase

Os 5 da feature e os das features 001–005.

### Implementation

- [X] T048 [P] Atualizar `README.md` (abas, exclusão, recaptura, configurações, Claude, paralelismo, novas rotas)
- [X] T049 [P] Ajustar `.agents/skills/design-system-refine/SKILL.md` só se a descrição “não chama LLM” ficar incorreta para o projeto
- [X] T050 Criar `.sdd/specs/006-gestao-web-claude/verification.md` com rastreabilidade FR/SC e limitações
- [X] T051 Registrar em `.planning/memory/web-management.md` o que só a execução revelar

### Tests

- [ ] T052 Rodar todo o `quickstart.md`, inclusive o cenário manual
- [X] T061 Descoberta no feedback do usuário: reduzir ações visíveis por item, recolher geração/controles secundários e melhorar hierarquia, busca e leitura do acervo
- [X] T062 Descoberta no feedback do usuário: atividade central com feedback imediato e estados explícitos de início, fila, execução, conclusão, falha e reconexão, inclusive ao mudar de aba
- [X] T063 Validar simplificação e estados com Chromium, teclado, 390/1440 px e fluxos existentes; registrar evidências sem substituir o aceite do usuário

### Critério de Conclusão

Checklist abaixo completo; aceite humano permanece pendente.

### Registro da Fase

Status: Gate técnico e revisão UI/UX T061–T063 aprovados; revisão interativa integral T052 pendente.
Feito: README e verification atualizados com rastreabilidade FR/SC, benchmark e limites; memória do projeto atualizada. T049 verificada: nenhuma mudança necessária; a skill de refinamento continua sem chamar API e é independente da versão Claude, como esclarecido no README. Removidos restos não usados do stub HTTP.
Contrato: todos os contratos verdes na suíte de355 testes; seis travas001–006 íntegras no encerramento, sem nova alteração após a emenda aprovada de C4.
Testes executados: `uv sync --locked`, Chromium e `npm.cmd test` aprovados (355/355 em964,265s). Cinco smokes aprovados: gestão43,282s; download passou na repetição isolada após corrigir espera/limpeza e logs de lanes (R-019); design system101,547s; componentes81,938s; motion27,234s. Depois do ajuste de log,13 testes de paralelismo aprovados em70,087s. Logs preservados em `final-gate.json`, `final-smoke_download-rerun1.log` e `final-gate-resumed.json`. QA automatizado adicional em cópias do legado/NeoReader/Claude, com imagens revisadas visualmente: fontes,24 ícones, modal e toast NeoReader sem erros JS; original/Claude abrem; três painéis390 e Claude390/1440 sem overflow. Cinco referências de imagens do legado apontam para pasta vizinha ausente já no acervo de origem; arquivos preservados. `git diff --check` aprovado; settings da raiz real ausente.
Checkpoint anterior à revisão UI/UX: T052 não marcada por falha do Browser e do host CUA; QA automatizado e screenshots não substituem o cenário manual integral. O servidor descartável foi encerrado. Naquele checkpoint eram59/60 tarefas. A revisão abaixo registra o estado atual; R-012, T052 e aceite SC-007 permanecem pendentes.

Revisão após feedback do usuário: T061–T063 concluídas;62/63 tarefas. Duas ações visíveis por item, seis itens iniciais com busca/Mostrar mais, nomes legíveis, formulários/resultados técnicos recolhidos, estado central transversal às abas e feedback imediato. R-021 corrige falso Em uso por sondagens concorrentes; confirmação/menu com Escape e foco estável verificados. Quarenta testes da área aprovados (15 biblioteca +15 proteção +5 web DS +3 contratos web +1 C5 +1 API Claude); seis smokes Chromium aprovados e travas001–006 íntegras. Após ajuste final de foco, UI6,844s e gestão real40,594s verdes. Evidências em `ui-feedback-gate*.json`, `ui-focus-validation3.json` e `live-ui-review/result.json`. A rodada completa355/355 é anterior a esta revisão, não foi reexecutada. Sem nova chamada paga. Servidor real reiniciado após confirmar workspace/zero operações; HTML novo servido em5001 e settings preservados. Leitura automatizada do acervo real em390/1440 sem overflow/erros JS; sem executar ações de captura/exclusão/Claude nele. T052 integral, R-012 e aceite humano continuam pendentes.

## Checklist de Release

- [X] Fundação: guarda, travas, troca com journal e configurações
- [X] US1: listar, excluir, recapturar
- [X] US2: design systems dos três tipos
- [X] US3: abas e tela minimalista, smokes aprovados
- [X] US4: versão do Claude, com uma execução real registrada
- [X] US5: paralelismo com benchmark registrado
- [X] `npm.cmd test` e os cinco smokes aprovados; lint/tipos/build não aplicáveis
- [X] Todos os testes de contrato verdes e `check_contract_tests.py` íntegro (001–006)
- [X] Mudança de captura genérica, com fixture local e riscos registrados (constitution VI)
- [X] Nenhuma exclusão ou recaptura executada no acervo real durante os testes
- [X] README, backlog e verification coerentes; limitações visíveis
- [ ] Aceite final do usuário solicitado (inclui SC-007)
