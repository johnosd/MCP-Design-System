# Tasks: Captura orientada a componentes, estados e movimento

## Path Conventions

Código Python/JS/HTML em `website_downloader/`; gerador em `website_downloader/design_system/`; testes unittest em `tests/`, smoke/benchmark locais no mesmo diretório. Novos caminhos são nomeados nas tasks, sem framework/serviço novo. Artefatos de execução somente em `.cache/capture-components/` ou temporários próprios. Documentos desta feature em `.sdd/specs/004-captura-componentes-estados-motion/`.

Contrato/fixtures004 e helpers001/002 travados não são editáveis pelo executor. Funções/stubs novos são implementáveis. Todas as tarefas abaixo estão pendentes: provas de planejamento não equivalem à execução de uma fase.

## Phase 0 - Setup e baseline

### Goal

Revalidar o estado inicial sem alterar fontes, limites ou acervo.

### Contrato da fase

Nenhum caso004 novo nesta fase; preservar os contratos já verdes. E2E final está no Polish, não substitui casos travados.

### Implementation

- [x] T001 Conferir spec/constitution, quatro locks e hashes de fontes; registrar ambiente e paths em `.cache/capture-components/setup.json`, preservando `.cache/sdd-plan-004/before-hashes.json`. (FR-006, FR-007, FR-066, SC-019, SC-020).
- [x] T002 Reler `.cache/sdd-plan-004/baseline-location.json`, confirmar fixture/configuração e preservar baseline004; se houver drift real, registrar nova baseline em pasta exclusiva antes de alterar o motor, conforme `logic/reuse-and-operations.md`. (FR-059, SC-012).
- [x] T003 Criar corpus adicional em `tests/component_capture_fixtures.py` por classe genérica, reutilizando `tests/local_site.py`; incluir shell/frame, ação/painel, hover aninhado, grid, frame longo, SVG/pseudo e script/canvas. Não editar fixtures travadas. (FR-006, FR-066, SC-001, SC-005, SC-008, SC-009, SC-014, SC-016, SC-020).

### Tests

Conferências de baseline/ambiente acima; não criar testes que apenas espelham configuração.


### Critério de Conclusão

Hashes/ambiente e baseline conferidos, corpus local novo com originais/derivados separados; nenhum teste público ou captura sobre acervo real.

### Registro da Fase

Status: concluída
Feito: Hashes, quatro locks, ambiente, baseline imutável e corpus local conferidos.
Contrato: sem contrato nesta fase
Testes executados: check-contract-tests.ps1 slugs001–004: íntegros; baseline hash e fixture conferidos.
Pendências: nenhuma

## Phase 1 - Foundation — pacote e leitura

### Goal

Estabelecer a extensão compatível e a leitura local verificável.

### Contrato da fase

- `test_evidence_reader_checks_hash_schema_and_root_boundary` — já existente e travado.

```powershell
$env:PYTHONPATH='tests'
uv run --locked python -m unittest test_component_evidence_contract.ComponentEvidenceContract.test_evidence_reader_checks_hash_schema_and_root_boundary -v
```

- `test_us2_idless_instance_matches_but_duplicate_clones_stay_ambiguous` — já existente e travado.

```powershell
$env:PYTHONPATH='tests'
uv run --locked python -m unittest test_component_evidence_contract.ComponentEvidenceContract.test_us2_idless_instance_matches_but_duplicate_clones_stay_ambiguous -v
```

Integridade: `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 004-captura-componentes-estados-motion`.

### Implementation

- [x] T004 Implementar `read_component_evidence` no stub `website_downloader/component_evidence.py`: schema/hash/limites, fronteiras de path/reparse e diagnóstico, conforme `data-model.md`. (FR-009, FR-014, FR-015, FR-065, SC-003, SC-019). → contrato: `test_evidence_reader_checks_hash_schema_and_root_boundary`.
- [x] T005 Acrescentar campo final opcional de evidência às dataclasses e persistir descriptor/artefato em `website_downloader/capture.py` e `artifact_store.py`, sem alterar retorno legado001/003. (FR-006, FR-009, FR-015, SC-003, SC-019). → contrato: `test_evidence_reader_checks_hash_schema_and_root_boundary`.
- [x] T006 Integrar leitura opcional verificada ao `website_downloader/design_system/source.py` e ao fingerprint; legado/descriptor inválido não pode fabricar informação. (FR-014, FR-015, FR-016, SC-003, SC-019). → contrato: `test_evidence_reader_checks_hash_schema_and_root_boundary`.
- [x] T007 Implementar o matching puro compartilhado `match_instances` e modelar denominadores/gaps em `website_downloader/component_evidence.py`, conforme `logic/restoration-and-identity.md` e `data-model.md`; US1 deve usar esta única resolução de unicidade. (FR-009, FR-010, FR-011, FR-014, FR-016, SC-002, SC-003, SC-004, SC-006). → contrato: `test_us2_idless_instance_matches_but_duplicate_clones_stay_ambiguous`.

### Tests

- [x] T008 Criar `tests/test_component_evidence.py` complementar para bytes/tamanho, reparse, legado, schema incompatível e denominadores; não alterar o contratoC5. (FR-015, FR-016, FR-065, SC-003, SC-019).

### Critério de Conclusão

Os comandos dos casos acima → 2/2 verdes e `check-contract-tests.ps1` íntegro. Reader verificado e extensão compatível preservam legado; todos os paths e hashes são auditáveis.

### Registro da Fase

Status: concluída
Feito: Leitura hash/schema/path, extensão compatível, fingerprint e matching conservador implementados.
Contrato: C2/C5: 2/2 verdes; check-contract-tests.ps1004 íntegro
Testes executados: uv run --locked python -m unittest test_component_evidence + C2/C5 + test_ds_source + test_capture_complete_contract: 17/17 verdes (PYTHONPATH=tests).
Pendências: nenhuma

## Phase 2 - US1 — restauração confiável

### Goal

Restaurar documentos e alvos antes da interação, sem permitir serviços de negócio.

### Contrato da fase

- `test_us1_restore_replays_known_reads_and_resolves_reordered_frame` — já existente e travado.

```powershell
$env:PYTHONPATH='tests'
uv run --locked python -m unittest test_component_evidence_contract.ComponentEvidenceContract.test_us1_restore_replays_known_reads_and_resolves_reordered_frame -v
```

Integridade: `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 004-captura-componentes-estados-motion`.

### Implementation

- [x] T009 [US1] Implementar `restore_state`/RestorationPort no stub `website_downloader/restoration.py`, com política replay-only e limite de falhas por frame de `logic/restoration-and-identity.md`. (FR-001, FR-002, FR-004, FR-005, SC-001, SC-002). → contrato: `test_us1_restore_replays_known_reads_and_resolves_reordered_frame`.
- [x] T010 [US1] Criar `website_downloader/browser_state.py` e ledger bootstrap básico em `resource_ledger.py`: frames/alvos por evidência e resposta contextual única, sem índice como identidade. (FR-001, FR-002, FR-003, SC-001, SC-002). → contrato: `test_us1_restore_replays_known_reads_and_resolves_reordered_frame`.
- [x] T011 [US1] Integrar fases/port em `website_downloader/browser_capture.py` sem segundo event loop; conservar guard CDP/timeout/READ_ONLY e sinais de frame/payload tardio. (FR-001, FR-002, FR-003, FR-004, FR-005, FR-007, SC-001, SC-002). → contrato: `test_us1_restore_replays_known_reads_and_resolves_reordered_frame`.
- [x] T012 [US1] Expor resultado/gaps de restauração no relatório/progresso em `website_downloader/capture.py`, `app.py` e `templates/index.html`, sem alterar os estados HTTP existentes. (FR-004, FR-005, FR-008, SC-001, SC-019).

### Tests

- [x] T013 [US1] Criar `tests/test_capture_restoration.py`: adapter real local com fetch/frame tardio, ordem alterada, URL GET de negócio, POST recusado, alvo ambíguo e circuito por causa comum. (FR-001, FR-002, FR-003, FR-004, FR-005, FR-006, SC-001, SC-002, SC-020).

### Critério de Conclusão

Os comandos dos casos acima → 1/1 verdes e `check-contract-tests.ps1` íntegro. Estados do frame tardio são obtidos com zero ações de negócio; perdas/ambiguidade têm causas e resultado útil preservado.

### Registro da Fase

Status: concluída
Feito: Restauração usa leituras gravadas e resolve frames/alvos por evidência; circuito por frame/causa e diagnóstico integrados.
Contrato: C1:1/1 verde; lock004 íntegro
Testes executados: PYTHONPATH=tests: unittest test_capture_restoration+C1:6/6 verdes; circuito adicional1/1; regressões test_capture_states+BrowserOwnership+C1:6/6. Duas iterações nos testes novos: assertion de markup substituída por estado DOM comprovado.
Pendências: nenhuma

## Phase 3 - US2 — identidade e relações

### Goal

Vincular dados ao componente certo, distinguindo família, variante e instância.

### Contrato da fase

- `test_us2_idless_instance_matches_but_duplicate_clones_stay_ambiguous` — já existente e travado.

```powershell
$env:PYTHONPATH='tests'
uv run --locked python -m unittest test_component_evidence_contract.ComponentEvidenceContract.test_us2_idless_instance_matches_but_duplicate_clones_stay_ambiguous -v
```

Integridade: `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 004-captura-componentes-estados-motion`.

### Implementation

- [x] T014 [US2] Integrar o matcher compartilhado da Foundation à montagem de identidades em `website_downloader/component_evidence.py`, preservando correspondências e lacunas entre os contextos reais; clones/IDs duplicados continuam ambíguos. (FR-010, FR-011, FR-014, SC-002, SC-004). → contrato: `test_us2_idless_instance_matches_but_duplicate_clones_stay_ambiguous`.
- [x] T015 [US2] Adicionar observações/refs/fingerprints de nós e estrutura básica em `website_downloader/browser_scripts.py` e `browser_state.py`, somente na derivação, sem inserir marcadores nos originais. (FR-006, FR-009, FR-010, FR-011, SC-003, SC-004). → contrato: `test_us2_idless_instance_matches_but_duplicate_clones_stay_ambiguous`.
- [x] T016 [US2] Organizar instances/families/variants e relações ação/estado/recursos no artefato em `website_downloader/component_evidence.py` e `capture.py`; registrar regra/confiança. (FR-010, FR-011, FR-012, FR-013, FR-014, FR-016, SC-003, SC-004). → contrato: `test_us2_idless_instance_matches_but_duplicate_clones_stay_ambiguous`.
- [x] T017 [US2] Relacionar observações originais com amostras locais em `website_downloader/design_system/source.py`, `extract.py` e `render.py`; fallback context_only sem fusão falsa entre modos. (FR-009, FR-011, FR-012, FR-014, FR-015, SC-003, SC-004).

### Tests

- [x] T018 [US2] Ampliar `tests/test_component_evidence.py` com mesmo nó sem ID, mudança estrutural por modo, famílias iguais/instâncias distintas e snapshots fonte intactos. (FR-010, FR-011, FR-012, FR-014, SC-002, SC-003, SC-004, SC-019).

### Critério de Conclusão

Os comandos dos casos acima → 1/1 verdes e `check-contract-tests.ps1` íntegro. Cada relação tem natureza/fonte; botão sem ID persiste entre estados e clones não são escolhidos arbitrariamente.

### Registro da Fase

Status: concluída
Feito: Identidades/variantes/estrutura e ações ligadas à evidência; gerador resolve node refs e preserva contexto incerto.
Contrato: C2:1/1 verde; lock004 íntegro
Testes executados: PYTHONPATH=tests: unittest test_component_evidence+test_ds_contexts+C2:10/10 verdes, incluindo captura Chromium e bytes originais intactos.
Pendências: nenhuma

## Phase 4 - US3 — movimento por ação

### Goal

Observar a interação no instante correto com disparador e alvo separados.

### Contrato da fase

- `test_us3_click_trigger_and_panel_target_survive_normalization` — já existente e travado.

```powershell
$env:PYTHONPATH='tests'
uv run --locked python -m unittest test_component_evidence_contract.ComponentEvidenceContract.test_us3_click_trigger_and_panel_target_survive_normalization -v
```

Integridade: `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 004-captura-componentes-estados-motion`.

### Implementation

- [x] T019 [US3] Implementar `build_action_motion` em `website_downloader/component_evidence.py`, reusando whitelist/sanitização de `motion.py`, preservando timing e removendo código/bytes crus do JSON. (FR-013, FR-026, FR-027, FR-030, FR-035, SC-005, SC-006). → contrato: `test_us3_click_trigger_and_panel_target_survive_normalization`.
- [x] T020 [US3] Instrumentar action ID/modalidade antes da ação em `website_downloader/browser_scripts.py` e `browser_capture.py`; eliminar histórico de recarga duplicado sem transformar causa desconhecida em load. (FR-025, FR-026, FR-027, SC-005, SC-006). → contrato: `test_us3_click_trigger_and_panel_target_survive_normalization`.
- [x] T021 [US3] Distribuir janela/PNG/bytes globalmente entre load/ações/famílias/frames em `website_downloader/browser_capture.py`, conforme `logic/motion-and-validation.md`; registrar fases e insuficiências. (FR-025, FR-028, FR-029, FR-030, SC-005, SC-006). → contrato: `test_us3_click_trigger_and_panel_target_survive_normalization`.
- [x] T022 [US3] Ampliar runtime local `website_downloader/motion_runtime.js`/`motion.py` com click e alvo separado, reversão/loop suportados, direção/container/geometria e categoria de timeline, sem quebrar legado003. (FR-013, FR-026, FR-031, FR-032, FR-035, FR-036, SC-005, SC-006).
- [x] T023 [US3] Persistir frames/referências e sequências por ação em `website_downloader/capture.py`/`motion.py`, mantendo estados de qualidade e limites existentes. (FR-007, FR-027, FR-028, FR-029, FR-030, FR-035, SC-005, SC-006, SC-019).

### Tests

- [x] T024 [US3] Criar `tests/test_capture_components.py`: click/focus incidental, pai/filho, transição curta/retardada, fase perdida, loop/reversão, vários frames e limites globais; verificar amostras no Chromium local. (FR-025, FR-026, FR-027, FR-028, FR-029, FR-030, FR-031, FR-032, FR-035, SC-005, SC-006, SC-020).

### Critério de Conclusão

Os comandos dos casos acima → 1/1 verdes e `check-contract-tests.ps1` íntegro. Ação, instância e movimento correspondem à evidência; fases perdidas e efeitos incompatíveis ficam explícitos.

### Registro da Fase

Status: concluída
Feito: Gatilho/alvo por ação, orçamento compartilhado e sequências por contexto preservados; runtime de captura suporta clique separado.
Contrato: C3:1/1 verde; lock004 íntegro
Testes executados: PYTHONPATH=tests: unittest test_capture_components+contratos003+C3:8/8 verdes; MotionReplayTests:2/2 verdes após corrigir distribuição entre contextos. Regressão inicial de uma imagem por frame resolvida (R-008).
Pendências: nenhuma

## Phase 5 - US4 — catálogo animado local

### Goal

Gerar exemplos controláveis e estáticos lado a lado com origem verificável.

### Contrato da fase

- `test_us4_generator_consumes_motion_with_controls_and_preserves_source` — já existente e travado.

```powershell
$env:PYTHONPATH='tests'
uv run --locked python -m unittest test_component_evidence_contract.ComponentEvidenceContract.test_us4_generator_consumes_motion_with_controls_and_preserves_source -v
```

Integridade: `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 004-captura-componentes-estados-motion`.

### Implementation

- [x] T025 [US4] Criar `website_downloader/design_system/motion.py` para consumir pacote004, mapear instance/effect a fragmento e gerar `motion_examples` sem rede, conforme `data-model.md`. (FR-044, FR-045, FR-046, FR-050, SC-010, SC-019). → contrato: `test_us4_generator_consumes_motion_with_controls_and_preserves_source`.
- [x] T026 [US4] Criar `website_downloader/design_system/motion_runtime.js` e wrapper motion.html: controles fora do fragmento inerte, runtime/data normalizados e marcadores públicos; não liberar scripts em `assets.py` globalmente. (FR-045, FR-047, FR-048, FR-050, SC-010, SC-011). → contrato: `test_us4_generator_consumes_motion_with_controls_and_preserves_source`.
- [x] T027 [US4] Integrar exemplos e estáticos ao `website_downloader/design_system/api.py`, `render.py` e `catalog.py`; preservar opções/independência e separar efeito real de ilustração declarada. (FR-035, FR-044, FR-045, FR-046, FR-049, FR-050, SC-010, SC-011). → contrato: `test_us4_generator_consumes_motion_with_controls_and_preserves_source`.
- [x] T028 [US4] Estender papéis/hash do manifesto em `website_downloader/design_system/publication.py` e servir CSP por integridade em `web.py`, seguindo `logic/motion-and-validation.md`; estáticos mantêm script-none. (FR-048, FR-049, FR-051, FR-065, SC-010, SC-011, SC-019). → contrato: `test_us4_generator_consumes_motion_with_controls_and_preserves_source`.
- [x] T029 [US4] Incluir informações/links de motion no painel/status em `website_downloader/static/design-system.js`, `templates/design_system_panel.html` e `design_system/jobs.py`, sem gerar automaticamente. (FR-008, FR-044, FR-046, FR-049, FR-051, SC-010, SC-019).

### Tests

- [x] T030 [US4] Criar `tests/test_ds_motion.py`: consumo real da extensão, source_script/handler rejeitado, papel/hash falsificados, schema legado, exportação e substituição recuperável. (FR-044, FR-045, FR-046, FR-048, FR-049, FR-050, FR-051, FR-065, SC-010, SC-019).
- [x] T031 [US4] Ampliar `tests/test_ds_motion.py` com controles reais/teclado/reduced-motion e sandbox opaco em Chromium local; mocks do contratoC4 não provam esse comportamento. (FR-045, FR-047, FR-048, SC-010, SC-011, SC-020).

### Critério de Conclusão

Os comandos dos casos acima → 1/1 verdes e `check-contract-tests.ps1` íntegro. Catálogo usa evidência observada e exemplos autorais locais; controles/isolamento/portabilidade funcionam e o resultado anterior é preservado em falha.

### Registro da Fase

Status: concluída
Feito: Catálogo consome motion observado com controles autorais isolados e estáticos ao lado; publicação CSP/hash e painel integrados.
Contrato: C4 e conjunto004:5/5 verdes; lock004 íntegro
Testes executados: unittest test_ds_motion:5/5 verdes (Chromium, teclado, reduced-motion, portabilidade, tampering e recuperação); contratos004:5/5; contratos002+test_ds_web+004:15/15. Falhas iniciais LF/CRLF e pause assíncrono resolvidas (R-009).
Pendências: nenhuma

## Phase 6 - US5 — diversidade e estrutura responsiva

### Goal

Capturar mais famílias distintas e descrever suas composições nos modos observados.

### Contrato da fase

Nenhum caso004 novo nesta fase; preservar os contratos já verdes. E2E final está no Polish, não substitui casos travados.

### Implementation

- [x] T032 [US5] Ampliar discovery recursivo de CSS condicional/Shadow DOM aberto e hover de cards/wrappers em `website_downloader/browser_scripts.py`; manter ações seguras. (FR-017, FR-018, FR-021, FR-022, FR-024, SC-007, SC-008).
- [x] T033 [US5] Aplicar seleção determinística por diversidade e diferença em `website_downloader/browser_state.py`/`browser_capture.py`, com denominadores e razões no artefato. (FR-019, FR-020, FR-023, FR-024, SC-007, SC-008).
- [x] T034 [US5] Capturar árvore/limites/layout flex/grid/overflow/posição e fontes/ícones/dependências em `website_downloader/browser_scripts.py`, `component_evidence.py` e `analysis.py`. (FR-037, FR-038, FR-039, FR-042, FR-043, SC-009).
- [x] T035 [US5] Relacionar base/variante/estado/condições declaradas e modos observados em `website_downloader/design_system/source.py`, `extract.py` e `catalog.py`; não adquirir viewports adicionais implicitamente. (FR-037, FR-039, FR-040, FR-041, FR-042, FR-043, SC-004, SC-009).

### Tests

- [x] T036 [US5] Ampliar `tests/test_capture_components.py` com regra aninhada, card, disabled/checked, slots abertos, mobile sem hover e muitos links equivalentes antes de menu. (FR-017, FR-018, FR-019, FR-020, FR-021, FR-022, FR-023, FR-024, SC-007, SC-008).
- [x] T037 [US5] Ampliar `tests/test_component_evidence.py`/`test_ds_motion.py` com hero/grid/nav nos dois modos, contexto maior obrigatório, ícone/SVG/fontes e condição não observada. (FR-037, FR-038, FR-039, FR-040, FR-041, FR-042, FR-043, SC-009, SC-011).

### Critério de Conclusão

Mais diversidade é demonstrada no mesmo limite e a estrutura permanece verificável, sem inventar estados/viewports.

### Registro da Fase

Status: concluída
Feito: Discovery por raiz CSS/Shadow aberto e condição ativa, seleção diversa, estrutura/estados/dependências e viewport real de cada documento registrados.
Contrato: Sem contrato novo; lock004 íntegro; contratos anteriores preservados
Testes executados: PYTHONPATH=tests: discovery+test_component_evidence+test_ds_contexts:11/11; seleção e clique temporal:2/2. Regras CSS de Shadow DOM passaram a respeitar sua raiz após primeira contraprova mobile.
Pendências: nenhuma

## Phase 7 - US6 — desempenho equivalente

### Goal

Reduzir repetição com invalidação conservadora e evidência de ganho.

### Contrato da fase

Nenhum caso004 novo nesta fase; preservar os contratos já verdes. E2E final está no Polish, não substitui casos travados.

### Implementation

- [x] T038 [US6] Consolidar `website_downloader/resource_ledger.py` e persistência em `capture.py`/`artifact_store.py`: variantes/contextos, blob por hash sem regravação, cache só elegível e usado por contexto. (FR-052, FR-053, SC-012, SC-013).
- [x] T039 [US6] Memoizar parse/rewrite contextual e agregar issues com contagem/proveniência em `website_downloader/analysis.py`, `offline.py` e `capture.py`, sem apagar dependências faltantes. (FR-052, FR-053, FR-054, SC-012, SC-013).
- [x] T040 [US6] Implementar readiness por sinais e deltas com invalidação CSS/ancestral/fontes/viewport em `website_downloader/browser_scripts.py`, `browser_capture.py` e `component_evidence.py`, mantendo fallback integral. (FR-055, FR-056, FR-057, SC-012, SC-013).
- [x] T041 [US6] Instrumentar tempos/counters/filas sem somar inclusivos em `website_downloader/capture.py`, `app.py` e relatórios; criar `tests/benchmark_component_capture.py` com run-id exclusivo e baseline004 protegida. (FR-058, FR-059, SC-012, SC-013).

### Tests

- [x] T042 [US6] Adicionar regressões de variantes/no-store/base CSS/recurso igual/ancestral/global/fontes tardias em `tests/test_capture_components.py` e `test_component_evidence.py`. (FR-052, FR-053, FR-054, FR-055, FR-056, FR-057, SC-013).
- [x] T043 [US6] Executar benchmark novo comparando baseline antes/depois, coverage e dispersão, sem custo dos detalhes novos disfarçado; registrar `.cache/capture-components/benchmark/<run-id>/`. (FR-058, FR-059, SC-012, SC-013).

### Critério de Conclusão

Mediana menor no escopo equivalente e sem perda de cobertura/fidelidade; reduções de operações e custo incremental documentados separadamente.

### Registro da Fase

Status: concluída
Feito: Ledger por variantes e contexto, blobs deduplicados, memo CSS contextual, readiness por sinais, deltas verificados e fallback integral. Benchmark preservado: mediana 29.703s versus 30.906s (3.89%), dispersão 1.624s; mesma cobertura 2 páginas/4 modos/12 estados/12 recursos/12 documentos. Evidências de componentes já incluídas; motion auto tem custo adicional separado.
Contrato: check-contract-tests.ps1 -Slug 004-captura-componentes-estados-motion: SHA256 5/5, trava íntegra; sem contrato novo nesta fase
Testes executados: uv run --locked python -m unittest test_component_evidence test_capture_reuse test_analysis test_offline test_capture_complete_contract -v: 18 verdes; test_capture_motion.MotionReplayTests: 2 verdes após corrigir abertura da janela antes do Tab; test_capture_restoration: 6 verdes; benchmark_component_capture.py --baseline .cache/capture-components/benchmark/004-baseline-20261210T133434/baseline.json --runs 3: ganho e cobertura equivalente.
Pendências: nenhuma

## Phase 8 - US7 — validação regional e temporal

### Goal

Verificar regiões e fases equivalentes, sem aprovar apenas interpolação.

### Contrato da fase

Nenhum caso004 novo nesta fase; preservar os contratos já verdes. E2E final está no Polish, não substitui casos travados.

### Implementation

- [x] T044 [US7] Registrar referências por componente/frame/container e checkpoints início/meio/fim em `website_downloader/browser_capture.py`/`capture.py`, sob orçamento e cobertura declarada. (FR-060, FR-061, FR-064, SC-014, SC-015).
- [x] T045 [US7] Ampliar `website_downloader/validation.py` com regiões internas, geometria/fontes/assets e comparação por contexto/estado, sem redimensionamento que esconda diferenças. (FR-060, FR-061, FR-063, FR-064, SC-014, SC-015).
- [x] T046 [US7] Verificar gatilho/alvo/timing/fases/repouso com tolerâncias definidas em `logic/motion-and-validation.md`, no `website_downloader/validation.py` e `design_system/validation.py`; rede bloqueada. (FR-061, FR-062, FR-063, FR-065, SC-010, SC-014, SC-015).
- [x] T047 [US7] Expor gaps/validações por categoria, execution versus quality e aceite pendente em `website_downloader/capture.py`, `design_system/api.py`, `catalog.py` e painel. (FR-063, FR-064, FR-066, SC-014, SC-015, SC-020).

### Tests

- [x] T048 [US7] Criar `tests/test_component_validation.py`: conteúdo ausente no meio/fim do iframe, região não alcançada, fonte divergente e viewport diferente. (FR-060, FR-061, FR-063, FR-064, SC-014).
- [x] T049 [US7] Ampliar `tests/test_component_validation.py`/`test_ds_motion.py` com timing/fill/repouso incorreto apesar de interpolação, rede bloqueada e prova estática distinta de temporal. (FR-061, FR-062, FR-063, FR-065, FR-066, SC-010, SC-015, SC-020).

### Critério de Conclusão

Comparações detectam divergências ou deixam a região/fase não validada; nunca promovem interpolação a fidelidade integral.

### Registro da Fase

Status: concluída
Feito: Referências PNG por componente/container e fases start/middle/end com orçamento, geometria/fontes/assets/texto e denominadores explícitos. Comparação sem resize; validação temporal separada compara amostras observadas, timing e repouso; fase ausente não valida fidelidade. Catálogo/relatórios separam execução, qualidade e aceite pendente.
Contrato: check-contract-tests.ps1 -Slug 004-captura-componentes-estados-motion: SHA256 5/5, trava íntegra; sem contrato novo nesta fase
Testes executados: uv run --locked python -m unittest test_component_validation test_validation -v: 5 verdes após corrigir materialização dos checkpoints posteriores ao screenshot; test_ds_motion: 5 verdes; test_capture_motion.MotionReplayTests: 2 verdes na rodada Phase8. Locks verificados.
Pendências: nenhuma

## Phase 9 - US8 — efeitos avançados delimitados

### Goal

Entregar os casos mínimos SVG/pseudo e evidências honestas de efeitos incompatíveis.

### Contrato da fase

Nenhum caso004 novo nesta fase; preservar os contratos já verdes. E2E final está no Polish, não substitui casos travados.

### Implementation

- [x] T050 [US8] Preservar alvo pseudo/defs SVG/propriedades e timing estendido em `website_downloader/browser_scripts.py`, `component_evidence.py` e `motion.py` conforme mínimos de `research.md`. (FR-027, FR-033, FR-034, SC-016).
- [x] T051 [US8] Implementar replay SVG strokeDashoffset e pseudo opacity/transform nos runtimes `website_downloader/motion_runtime.js` e `design_system/motion_runtime.js`, com verificação própria. (FR-032, FR-033, FR-035, SC-016).
- [x] T052 [US8] Registrar timeline contínua/composição e amostras de script/canvas/mídia no `website_downloader/browser_scripts.py`/`browser_capture.py`, mantendo fallback por categoria e orçamento. (FR-028, FR-030, FR-031, FR-034, FR-035, SC-006, SC-016).
- [x] T053 [US8] Propagar natureza/limites e qualquer aproximação identificada ao manifesto e `website_downloader/design_system/catalog.py`/`validation.py`; não promover aproximação a código original. (FR-034, FR-035, FR-036, FR-046, SC-016).

### Tests

- [x] T054 [US8] Ampliar `tests/test_capture_components.py`, `test_ds_motion.py` e `test_component_validation.py` com SVG/pseudo mínimos, timeline incompatível, canvas variável e sequência igual. (FR-027, FR-030, FR-033, FR-034, FR-035, FR-036, SC-006, SC-016, SC-020).

### Critério de Conclusão

Mínimos nativos avançados comprovados e demais categorias identificadas com evidência válida ou lacuna; sem generalização por biblioteca.

### Registro da Fase

Status: concluída
Feito: Pseudo é par elemento/pseudo e SVG mantém defs/traço. Ambos runtimes autorais interpolam opacity/transform de pseudo e strokeDashoffset SVG. Timelines/composição incompatíveis e script/canvas/mídia permanecem evidência identificada; sequência igual não prova mudança.
Contrato: check-contract-tests.ps1 -Slug 004-captura-componentes-estados-motion: SHA256 5/5, trava íntegra; contratos003 5/5 verdes
Testes executados: uv run --locked python -m unittest test_advanced_motion test_capture_components test_ds_motion test_component_validation test_capture_motion_contract -v: 20 verdes em 35.129s; inclui ambos runtimes em Chromium, isolamento SVG defs e rede/portabilidade do catálogo.
Pendências: nenhuma

## Phase 10 - US9 — reprocessar e complementar

### Goal

Reaproveitar material local e observar lacunas por solicitação explícita com isolamento.

### Contrato da fase

Nenhum caso004 novo nesta fase; preservar os contratos já verdes. E2E final está no Polish, não substitui casos travados.

### Implementation

- [x] T055 [US9] Criar `website_downloader/operations.py` para transform/analyze/validate derivados em ArtifactStore, fonte por registry/hash e nenhum acesso externo, conforme `logic/reuse-and-operations.md`. (FR-006, FR-067, FR-069, FR-073, SC-017, SC-019).
- [x] T056 [US9] Implementar complement_capture em `website_downloader/operations.py`/`service.py`: gaps conhecidos/URLs/modos da fonte, novo ID/provenance e nunca geração automática. (FR-068, FR-069, FR-070, FR-073, SC-017, SC-019).
- [x] T057 [US9] Integrar endpoints e capacidade no `website_downloader/app.py`/`capture_jobs.py`, compartilhando a admissão existente e preservando polling/SSE/status persistentes conforme `contracts/capture-operations.md`. (FR-008, FR-068, FR-071, FR-073, SC-017, SC-018).
- [x] T058 [US9] Adicionar UI de operações/complementação em `website_downloader/templates/index.html` e CLI prefixada em `__main__.py`, com limites/escopo visíveis e compatibilidade do comando URL. (FR-007, FR-008, FR-067, FR-068, FR-073, SC-017, SC-018).
- [x] T059 [US9] Medir a hipótese de pequena concorrência interna isolada com um/dois jobs; registrar decisão e manter sequencial se não demonstrar benefício. Não mudar ownership do adaptador ou adicionar pool independente. (FR-058, FR-071, FR-072, SC-018).

### Tests

- [x] T060 [US9] Criar `tests/test_capture_operations.py`: zero rede no reprocess, fonte imutável, gaps desconhecidos, sessões divergentes, IDs novos, legado sem gaps e CLI/API coerentes. (FR-067, FR-068, FR-069, FR-070, FR-073, SC-017, SC-019).
- [x] T061 [US9] Ampliar `tests/test_capture_operations.py` com duas vagas/terceira espera/falha/timeout/liberação e operações competindo na mesma fila; manter clocks e permissões existentes. (FR-071, FR-072, FR-073, SC-018, SC-020).

### Critério de Conclusão

Operações têm origem/saída próprias e capacidade preservada; só complementação explícita pode fazer nova observação externa.

### Registro da Fase

Status: concluída
Feito: Operações transform/analyze/validate usam registry/hash, cópias declaradas e nova saída; complementação deriva URLs/modos de gaps conhecidos sem mesclar sessões. API/UI/CLI integradas à mesma fila de duas vagas, polling/SSE e relatórios persistentes. Hipótese de concorrência medida separadamente; produção permanece sequencial por captura por ausência de prova integrada.
Contrato: check-contract-tests.ps1 -Slug 004-captura-componentes-estados-motion: SHA256 5/5, trava íntegra; 5 contratos004 e5 contratos003 verdes
Testes executados: uv run --locked python -m unittest test_capture_operations test_capture_cli test_capture_motion_contract test_component_evidence_contract -v: 17 verdes em3.569s; benchmark_component_concurrency.py --experiment: fingerprints equivalentes nas4 variantes com warmup+3 medições. Locks íntegros.
Pendências: nenhuma

## Phase 11 - Polish — integração e entrega

### Goal

Comprovar o conjunto integrado e documentar uso, qualidade e limites.

### Contrato da fase

Nenhum caso004 novo nesta fase; preservar os contratos já verdes. E2E final está no Polish, não substitui casos travados.

### Implementation

- [x] T062 Criar `tests/smoke_component_capture.py` com browser/HTTP reais locais e fluxo UI/API/CLI: captura→geração→controles→exportação HTTP→reprocess/complement; usar corpus novo e pastas de teste. (FR-008, FR-045, FR-047, FR-049, FR-065, FR-066, FR-073, SC-001, SC-004, SC-005, SC-007, SC-008, SC-009, SC-010, SC-011, SC-014, SC-015, SC-016, SC-017, SC-018, SC-019, SC-020).
- [x] T063 Atualizar `README.md`, `.planning/backlog.md` e `verification.md` desta feature com saídas, comandos, limitações, baseline/after e prova por categoria; não alterar specs antigas nem marcar aceite humano. (FR-008, FR-049, FR-058, FR-059, FR-064, FR-066, FR-073, SC-012, SC-019, SC-020).
- [x] T064 Conferir preservação por hashes/ownership e contratos/locks001–004, todos os testes e smokes existentes; só limpar temporários próprios depois de preservar evidências. (FR-006, FR-051, FR-065, FR-066, SC-019, SC-020).

### Tests

- [x] T065 Executar `npm.cmd test`, `npm.cmd run test:download` e smokes `smoke_design_system.py`, `smoke_capture_motion.py`, `smoke_component_capture.py`; corrigir falhas em fontes não travadas e repetir checks afetados. (FR-066, SC-020).
- [x] T066 Inspecionar visualmente origem/captura/DS em desktop/mobile emulado e teclado/reduced-motion; conferir recursos, regiões e qualidade; registrar limites de prova e apresentar para aceite humano. (FR-047, FR-060, FR-061, FR-062, FR-063, FR-064, FR-066, SC-010, SC-011, SC-014, SC-015, SC-016, SC-020).

### Critério de Conclusão

Todos os5 contratos004 verdes, quatro locks íntegros, regressões/E2E/benchmark aprovados e provas visuais revisadas; aceite humano separado.

### Registro da Fase

Status: concluída
Feito: Integração e revisão visual concluídas: pacote, captura, catálogo animado e estáticos, controles, sandbox/hash, exportação HTTP e operações UI/API/CLI. Corrigidas inline contenção de leituras, sandbox ancestral, transição de sessão, SVG em menos movimento e persistência dos denominadores. Referências/qualidade parcial e aceite humano permanecem explícitos; originais preservados.
Contrato: 20/20 contratos verdes; check-contract-tests.ps1 para001/002/003/004:5/5 cada, quatro travas SHA256 íntegras
Testes executados: npm.cmd test: 178 verdes em289.457s; uv run --locked python -m unittest test_capture_complete_contract test_design_system_contract test_capture_motion_contract test_component_evidence_contract -v com PYTHONPATH=tests:20 verdes; npm.cmd run test:download e smoke_design_system.py, smoke_capture_motion.py, smoke_component_capture.py aprovados. Novo E2E: quatro falhas iniciais corrigidas e três rodadas posteriores aprovadas, incluindo runtime final. Benchmark final --runs3:28.234s versus30.906s,8.65%, cobertura equivalente e variação registrada. Verify_generation e visual_review aprovados.
Pendências: nenhuma

## Dependencies and Parallel Work

US1–US4 são P1 e entram na ordem das fases. Foundation precede integração do pacote. Cada story possui teste independente com fixture/colaborador; na integração os dados compartilhados precisam das fases anteriores. US5/US6/US7 podem ter testes/corpus preparados depois da Foundation, mas implementações que editam browser_capture/capture/gerador devem ser serializadas. Não há tasks marcadas `[P]` para escrita concorrente nos mesmos arquivos. Adoção de subagentes não é requisito deste plano.

US8 usa o modelo/runtime/validação existentes; US9 pode preparar integração de API depois da Foundation, mas conclui após capacidade e preservação serem verificadas. Polish exige todas as histórias, não só as P1.

## Requirements Traceability

Cada linha aponta tasks específicas; critérios de release não substituem implementação.

| Requisito | Tasks |
| --- | --- |
| FR-001 | T009, T010, T011, T013 |
| FR-002 | T009, T010, T011, T013 |
| FR-003 | T010, T011, T013 |
| FR-004 | T009, T011, T012, T013 |
| FR-005 | T009, T011, T012, T013 |
| FR-006 | T001, T003, T005, T013, T015, T055, T064 |
| FR-007 | T001, T011, T023, T058 |
| FR-008 | T012, T029, T057, T058, T062, T063 |
| FR-009 | T004, T005, T007, T015, T017 |
| FR-010 | T007, T014, T015, T016, T018 |
| FR-011 | T007, T014, T015, T016, T017, T018 |
| FR-012 | T016, T017, T018 |
| FR-013 | T016, T019, T022 |
| FR-014 | T004, T006, T007, T014, T016, T017, T018 |
| FR-015 | T004, T005, T006, T008, T017 |
| FR-016 | T006, T007, T008, T016 |
| FR-017 | T032, T036 |
| FR-018 | T032, T036 |
| FR-019 | T033, T036 |
| FR-020 | T033, T036 |
| FR-021 | T032, T036 |
| FR-022 | T032, T036 |
| FR-023 | T033, T036 |
| FR-024 | T032, T033, T036 |
| FR-025 | T020, T021, T024 |
| FR-026 | T019, T020, T022, T024 |
| FR-027 | T019, T020, T023, T024, T050, T054 |
| FR-028 | T021, T023, T024, T052 |
| FR-029 | T021, T023, T024 |
| FR-030 | T019, T021, T023, T024, T052, T054 |
| FR-031 | T022, T024, T052 |
| FR-032 | T022, T024, T051 |
| FR-033 | T050, T051, T054 |
| FR-034 | T050, T052, T053, T054 |
| FR-035 | T019, T022, T023, T024, T027, T051, T052, T053, T054 |
| FR-036 | T022, T053, T054 |
| FR-037 | T034, T035, T037 |
| FR-038 | T034, T037 |
| FR-039 | T034, T035, T037 |
| FR-040 | T035, T037 |
| FR-041 | T035, T037 |
| FR-042 | T034, T035, T037 |
| FR-043 | T034, T035, T037 |
| FR-044 | T025, T027, T029, T030 |
| FR-045 | T025, T026, T027, T030, T031, T062 |
| FR-046 | T025, T027, T029, T030, T053 |
| FR-047 | T026, T031, T062, T066 |
| FR-048 | T026, T028, T030, T031 |
| FR-049 | T027, T028, T029, T030, T062, T063 |
| FR-050 | T025, T026, T027, T030 |
| FR-051 | T028, T029, T030, T064 |
| FR-052 | T038, T039, T042 |
| FR-053 | T038, T039, T042 |
| FR-054 | T039, T042 |
| FR-055 | T040, T042 |
| FR-056 | T040, T042 |
| FR-057 | T040, T042 |
| FR-058 | T041, T043, T059, T063 |
| FR-059 | T002, T041, T043, T063 |
| FR-060 | T044, T045, T048, T066 |
| FR-061 | T044, T045, T046, T048, T049, T066 |
| FR-062 | T046, T049, T066 |
| FR-063 | T045, T046, T047, T048, T049, T066 |
| FR-064 | T044, T045, T047, T048, T063, T066 |
| FR-065 | T004, T008, T028, T030, T046, T049, T062, T064 |
| FR-066 | T001, T003, T047, T049, T062, T063, T064, T065, T066 |
| FR-067 | T055, T058, T060 |
| FR-068 | T056, T057, T058, T060 |
| FR-069 | T055, T056, T060 |
| FR-070 | T056, T060 |
| FR-071 | T057, T059, T061 |
| FR-072 | T059, T061 |
| FR-073 | T055, T056, T057, T058, T060, T061, T062, T063 |

| Critério | Tasks |
| --- | --- |
| SC-001 | T003, T009, T010, T011, T012, T013, T062 |
| SC-002 | T007, T009, T010, T011, T013, T014, T018 |
| SC-003 | T004, T005, T006, T007, T008, T015, T016, T017, T018 |
| SC-004 | T007, T014, T015, T016, T017, T018, T035, T062 |
| SC-005 | T003, T019, T020, T021, T022, T023, T024, T062 |
| SC-006 | T007, T019, T020, T021, T022, T023, T024, T052, T054 |
| SC-007 | T032, T033, T036, T062 |
| SC-008 | T003, T032, T033, T036, T062 |
| SC-009 | T003, T034, T035, T037, T062 |
| SC-010 | T025, T026, T027, T028, T029, T030, T031, T046, T049, T062, T066 |
| SC-011 | T026, T027, T028, T031, T037, T062, T066 |
| SC-012 | T002, T038, T039, T040, T041, T043, T063 |
| SC-013 | T038, T039, T040, T041, T042, T043 |
| SC-014 | T003, T044, T045, T046, T047, T048, T062, T066 |
| SC-015 | T044, T045, T046, T047, T049, T062, T066 |
| SC-016 | T003, T050, T051, T052, T053, T054, T062, T066 |
| SC-017 | T055, T056, T057, T058, T060, T062 |
| SC-018 | T057, T058, T059, T061, T062 |
| SC-019 | T001, T004, T005, T006, T008, T012, T018, T023, T025, T028, T029, T030, T055, T056, T060, T062, T063, T064 |
| SC-020 | T001, T003, T013, T024, T031, T047, T049, T054, T061, T062, T063, T064, T065, T066 |

## Checklist de Release

- [x] Phase0 concluída e registro preenchido: Setup e baseline.
- [x] Phase1 concluída e registro preenchido: Foundation — pacote e leitura.
- [x] Phase2 concluída e registro preenchido: US1 — restauração confiável.
- [x] Phase3 concluída e registro preenchido: US2 — identidade e relações.
- [x] Phase4 concluída e registro preenchido: US3 — movimento por ação.
- [x] Phase5 concluída e registro preenchido: US4 — catálogo animado local.
- [x] Phase6 concluída e registro preenchido: US5 — diversidade e estrutura responsiva.
- [x] Phase7 concluída e registro preenchido: US6 — desempenho equivalente.
- [x] Phase8 concluída e registro preenchido: US7 — validação regional e temporal.
- [x] Phase9 concluída e registro preenchido: US8 — efeitos avançados delimitados.
- [x] Phase10 concluída e registro preenchido: US9 — reprocessar e complementar.
- [x] Phase11 concluída e registro preenchido: Polish — integração e entrega.
- [x] Todos os cinco contratos004 verdes e locks001–004 íntegros; arquivos/helpers travados preservados.
- [x] Suíte e smokes locais aprovados; runtime/dependências/Chromium verificados; falhas de ambiente separadas.
- [x] Baseline/after equivalentes, cobertura/fidelidade mantidas e custo incremental documentado, sem percentual universal.
- [x] Originais, acervo, specs/contratos antigos e arquivos alheios preservados; limpeza apenas de temporários próprios.
- [x] Soluções por comportamento genérico, sem domínio/template específico; contraprovas entre classes de sites.
- [x] UI/API/CLI, ZIP, portabilidade HTTP, consulta após reinício de servidor de teste e operações comprovados.
- [x] Inspeção visual desktop/mobile emulado, teclado/menos movimento e limites de leitor de tela/dispositivo físico explícitos.
- [x] README/backlog/verification coerentes, qualidade parcial e inferências visíveis, aceite final do usuário pendente.
- [x] Build/lint/typecheck registrados como não aplicáveis enquanto scripts não existirem.
