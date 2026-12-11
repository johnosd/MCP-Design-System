# Tasks: Geração determinística do design system original

Feature: 002-design-system-extracao-deterministica. Total: 40 tarefas, 8 fases. Nenhuma task concluída pelo planejamento.

## Path Conventions

- Runtime existente: website_downloader/; novo subsistema website_downloader/design_system/. Contratos públicos/stubs em api.py e publication.py.
- UI existente templates/index.html; novos templates/design_system_panel.html e static/design-system.js ficam sob website_downloader/.
- Entradas sites/ são imutáveis. Saída design-system/original/<site_id>/; cache .cache/design-system/. Testes usam TemporaryDirectory, nunca o destino real.
- Docs desta feature em .sdd/specs/002-design-system-extracao-deterministica/. data-model.md, contracts/design-system-api.md e logic/{extraction,publication}.md delimitam interfaces e algoritmos.
- Tests adicionais test_ds_*.py e smoke_design_system.py ainda serão criados. tests/test_design_system_contract.py + tests/design_system_fixtures.py já existem e estão travados: nenhuma task os reescreve.
- Não editar contratos/fixtures/locks da feature001 nem o adaptador de lock. Não reiniciar serviço do usuário ou modificar capturas durante testes.
- Ordem necessária: 1 → 2 → 3 → 4 → 5 → 6 → 7 → 8. T037/T038 executados antes da consolidação T039/T040. Tasks não sinalizadas [P] não devem ser concorridas sobre os mesmos módulos.
- Mapa detalhado FR/SC → tasks em plan.md; as referências abaixo não substituem a leitura da spec.

## Phase 1 - Foundation — opções, identidade e fontes

### Goal

Disponibilizar entradas e identidades locais verificadas sem alterar as fontes.

### Contrato da fase

Sem contrato novo nesta fase. Preservar contratos já verdes e registrar os que continuam vermelhos por implementação pendente.

### Implementation

- [X] T001 [Foundation] Implementar validação estrita de GenerationOptions e site_identity em website_downloader/design_system/api.py, conforme data-model.md; host/www/IDNA/portas, campos inválidos e raízes não sobrepostas. Referências: FR-001, FR-029.
- [X] T002 [Foundation] Criar website_downloader/design_system/source.py para relatórios modernos, contextos reais por documento/frame/modo/estado e resolução de origem; seguir logic/extraction.md, sem consumir tokens.json como observado. Referências: FR-001, FR-004, FR-018.
- [X] T003 [Foundation] Acrescentar a source.py inventário legado HTML/CSS/assets, prioridade index.html e identidade solicitada quando ausente; modo desconhecido e limitações não podem virar observação original. Referências: FR-001, FR-021, FR-029.
- [X] T004 [Foundation] Implementar em source.py paths confinados, rejeição de symlink/junction, hashing incremental e fingerprint determinístico dos arquivos efetivamente usados. Referências: FR-004, FR-010, FR-031, FR-033, SC-010.

### Tests

Testes adicionais ao contrato (ou execução dos gates na fase Polish):

- [X] T005 [Tests] Criar tests/test_ds_source.py com identidade/colisões/IDNA/IPv6/ports/Windows, origem divergente, relatório inválido, legado sem URL, traversal/reparse e entrada vazia. Referências: FR-029, FR-033.

### Critério de Conclusão

Testes test_ds_source.py verdes; fontes modernas/legadas representadas sem identidade inventada e sem escrita fora da raiz. Os contratos de geração podem continuar vermelhos nesta base.

### Registro da Fase

Status: concluída
Feito: Opções, identidade e fontes modernas/legadas implementadas; leitura confinada e fingerprint.
Contrato: Sem contrato nesta fase; trava002 íntegra.
Testes executados: uv run --locked python -m unittest discover -s tests -p test_ds_source.py -v: 6/6 verdes (2 iterações; expectativa IDNA corrigida em teste adicional).
Pendências: nenhuma nesta fase.

## Phase 2 - US6 (P1) — publicação recuperável

### Goal

Preparar a sobrescrita de um único destino com preservação e recuperação.

### Contrato da fase

- C4: `test_us6_recovers_interrupted_swap_and_rejects_reentry`.

`uv run --locked python -m unittest discover -s tests -p test_design_system_contract.py -k test_us6_recovers_interrupted_swap_and_rejects_reentry -v`

`powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 002-design-system-extracao-deterministica`

Os testes já estão escritos e travados; não são itens de implementação.

### Implementation

- [X] T006 [US6] Implementar DesignSystemPublisher.transaction em website_downloader/design_system/publication.py com lock não bloqueante de SO por site, ciclo completo e SiteBusyError, inclusive entre instâncias. Seguir logic/publication.md. → contrato: C4. Referências: FR-026, FR-030.
- [X] T007 [US6] Implementar preparação do candidato/manifesto em publication.py: allowlist gerada, preservação de index.html/assets e arquivos não gerados, colisões desconhecidas, fingerprint pré-commit e limites de volume/bytes. → contratos: C3,C4. Referências: FR-026, FR-028, FR-033, SC-007.
- [X] T008 [US6] Implementar journal, commit e recover em publication.py; rollback operacional e recuperação idempotente após BaseException/processo morto, paths/propriedade antes de limpeza. → contrato: C4. Referências: FR-027, FR-030, SC-007.
- [X] T009 [US6] Implementar PublicationTransaction.publish e gestão dos arquivos gerados no destino estável, sem nomes -2/-3, mantendo pacote de entrada do publisher intacto. → contratos: C1,C3,C4. Referências: FR-005, FR-026.

### Tests

Testes adicionais ao contrato (ou execução dos gates na fase Polish):

- [X] T010 [Tests] Criar tests/test_ds_publication.py para lock entre processos, falha nas duas renames, journal inválido, arquivo aberto, morte entre renames e preservação de arquivos não gerados. → contrato: C4. Referências: FR-027, FR-028, FR-030, FR-033, SC-007.

### Critério de Conclusão

Comando C4 → 1/1 verde e check-contract-tests.ps1 de 002 íntegro. Recuperar interrupção e recusar concorrência sem perder referência não gerada.

### Registro da Fase

Status: concluída
Feito: Publisher transacional: lock do SO, ownership, preservação, journal e recuperação; morte real entre renames testada.
Contrato: uv run --locked python -m unittest discover -s tests -p test_design_system_contract.py -k test_us6_recovers_interrupted_swap_and_rejects_reentry -v: 1/1 verde; trava íntegra.
Testes executados: uv run --locked python -m unittest discover -s tests -p test_ds_publication.py -v: 7/7; contrato C4: 1/1.
Pendências: nenhuma nesta fase.

## Phase 3 - US1 + fundamentos de US2 (P1) — catálogo e tokens

### Goal

Gerar catálogo e tokens com identidade da fonte e evidência sem rede/LLM.

### Contrato da fase

- C1: `test_us1_us2_catalog_tokens_and_evidence_without_network`.

`uv run --locked python -m unittest discover -s tests -p test_design_system_contract.py -k test_us1_us2_catalog_tokens_and_evidence_without_network -v`

`powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 002-design-system-extracao-deterministica`

Os testes já estão escritos e travados; não são itens de implementação.

### Implementation

- [X] T011 [US1/US2] Criar website_downloader/design_system/inspect.py: Inspector real sem scripts/SW/rede, origem virtual fulfill apenas local, medidas locais e reconhecimento conservador de hero/componentes. Seguir protocolo/logic/extraction.md. → contrato: C1. Referências: FR-003, FR-006, FR-007, FR-014, FR-017, SC-002.
- [X] T012 [US1/US2] Criar website_downloader/design_system/extract.py para Evidence/Token, parsing CSS aninhado e scopes, observed versus declared/local_computed/inferred, IDs estáveis e exports CSS/JSON da mesma lista. → contrato: C1. Referências: FR-004, FR-009, FR-010, FR-011, FR-012, FR-013, FR-031, SC-003, SC-010.
- [X] T013 [US1/US2] Criar website_downloader/design_system/render.py: catálogo estático com identidade extraída, fundamentos, hero/layouts disponíveis, navegação acessível e conteúdo textual identificável; metadados escapados. → contrato: C1. Referências: FR-005, FR-006, FR-007, FR-008, FR-032, SC-001.
- [X] T014 [US1/US2] Implementar generate_design_system em api.py: pipeline único e colaboradores opcionais, transaction do publisher, deadline/checkpoints, callback de etapas reais e GenerationResult/erro sem conteúdo útil. → contratos: C1,C5. Referências: FR-001, FR-005, FR-022, FR-024.
- [X] T015 [US1/US2] Implementar relatório, metadados, inventário/evidence e classificação em api.py/extract.py; separar qualidade, validação e aceite pending, diagnóstico fora de original/. → contratos: C1,C5. Referências: FR-005, FR-010, FR-022, FR-023, FR-034, SC-008.

### Tests

Testes adicionais ao contrato (ou execução dos gates na fase Polish):

- [X] T016 [Tests] Criar tests/test_ds_extraction.py para CSS variável/escopo/important/media, valor bruto versus normalizado, evidência uncertain/context_only, tokens equivalentes/reproduzíveis e rejeição de semântica inventada. → contrato: C1. Referências: FR-009, FR-010, FR-011, FR-012, FR-013, FR-031, SC-001, SC-003, SC-010.

### Critério de Conclusão

Comando C1 → 1/1 verde, C4 permanece verde e trava002 íntegra. Catálogo real, exports CSS/JSON coerentes, proveniência e reprodutibilidade demonstrados.

### Registro da Fase

Status: concluída
Feito: Catálogo, tokens CSS/JSON, evidências e pipeline de geração implementados; CSS declarado separado de observado.
Contrato: uv run --locked python -m unittest discover -s tests -p test_design_system_contract.py -k test_us1_us2_catalog_tokens_and_evidence_without_network -v: 1/1 verde; trava íntegra.
Testes executados: uv run --locked python -m unittest discover -s tests -p test_ds_extraction.py -v: 3/3; C1: 1/1.
Pendências: nenhuma nesta fase.

## Phase 4 - US2 (P1) — exemplos portáteis e isolados

### Goal

Entregar HTML/CSS reutilizável com dependências locais e contextos identificados.

### Contrato da fase

- C2: `test_us2_exports_are_portable_and_contexts_not_flattened`.

`uv run --locked python -m unittest discover -s tests -p test_design_system_contract.py -k test_us2_exports_are_portable_and_contexts_not_flattened -v`

`powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 002-design-system-extracao-deterministica`

Os testes já estão escritos e travados; não são itens de implementação.

### Implementation

- [X] T017 [US2] Criar website_downloader/design_system/assets.py para grafo local de CSS/import/fontes/imagens, sanitização HTML/CSS e recursos hashados portáteis; retirar navegação/ações sem handlers JS e preservar bases/escopos. → contrato: C2. Referências: FR-003, FR-015, FR-017, FR-019, FR-020, FR-033, SC-002, SC-005.
- [X] T018 [US2] Implementar em extract.py/render.py fragmentos HTML/CSS com ancestrais ou full_context documentado, dependências ds-assets e exports ds-components; sem scripts ou componentes equivalentes inventados. → contrato: C2. Referências: FR-005, FR-007, FR-014, FR-015, FR-020, SC-005.
- [X] T019 [US2] Renderizar em render.py as amostras de cada contexto lado a lado em frames sandbox, com modo/estado explícitos; não inferir viewport observado e não contaminar documentação com CSS global. → contrato: C2. Referências: FR-006, FR-016, FR-017, FR-018, FR-032, SC-004.
- [X] T020 [US2] Criar website_downloader/design_system/validation.py com PackageValidator real: reabrir pacote sem rede/scripts, conferir fontes/recursos/erros e comparar referência local quando verificável; diferenças/not_run explícitos. → contrato: C2. Referências: FR-003, FR-017, FR-019, FR-020, FR-033, SC-002, SC-005.

### Tests

Testes adicionais ao contrato (ou execução dos gates na fase Polish):

- [X] T021 [Tests] Criar tests/test_ds_exports.py para mover pacote, resolver URLs relativas, CSS aninhado/srcset/SVG/fonts data URI, pseudo-elementos, sanitização e isolamento; usar browser local nos casos que exigem prova visual. → contrato: C2. Referências: FR-015, FR-019, FR-020, SC-003, SC-005.

### Critério de Conclusão

Comando C2 → 1/1 verde, C1/C4 preservados e trava002 íntegra. Pacote movido conserva recursos locais e exemplos sem ações/scripts; integração real de fontes/sandbox passa.

### Registro da Fase

Status: concluída
Feito: Exemplos HTML/CSS isolados/portáteis; recursos locais, fontes embutidas e validação real por screenshots.
Contrato: C2 já verde ao entrar pela base compartilhada; uv run --locked python -m unittest discover -s tests -p test_design_system_contract.py -k test_us2_exports_are_portable_and_contexts_not_flattened -v: 1/1; trava íntegra.
Testes executados: uv run --locked python -m unittest discover -s tests -p test_ds_exports.py -v: 2/2; Chromium real e file:// movido; MIME ajustado em 2 iterações.
Pendências: nenhuma nesta fase.

## Phase 5 - US6 (P1) — substituição integrada do resultado atual

### Goal

Substituir A por B no mesmo site com remoção somente de artefatos gerados obsoletos.

### Contrato da fase

- C3: `test_us6_same_site_replaces_current_preserving_unowned`.

`uv run --locked python -m unittest discover -s tests -p test_design_system_contract.py -k test_us6_same_site_replaces_current_preserving_unowned -v`

`powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 002-design-system-extracao-deterministica`

Os testes já estão escritos e travados; não são itens de implementação.

### Implementation

- [X] T022 [US6] Integrar api.py/publication.py para regeneração atual: lista de ownership completa, substituição útil inclusive parcial, remoção somente de obsoletos gerados e metadados da fonte atual. → contrato: C3. Referências: FR-005, FR-026, FR-028, SC-006.
- [X] T023 [US6] Consolidar identidade/destino estáveis e registro de origem em api.py/source.py para diferentes paths/schemes/www, sem fundir capturas ou colidir com subdomínios/portas. → contrato: C3. Referências: FR-026, FR-029, FR-031, SC-006.

### Tests

Testes adicionais ao contrato (ou execução dos gates na fase Polish):

- [X] T024 [Tests] Criar tests/test_ds_generation.py para A→B, parcial substituindo completo, falha preservando resultado anterior, hashes de entrada/arquivos alheios e artefatos obsoletos removidos. → contrato: C3. Referências: FR-022, FR-026, FR-027, FR-028, SC-006, SC-007.

### Critério de Conclusão

Comando C3 → 1/1 verde, C1/C2/C4 preservados e trava002 íntegra. Um destino único, fontes intactas, parcial útil substitui e erro não apaga o anterior.

### Registro da Fase

Status: concluída
Feito: Sobrescrita A→B estável, parcial substituindo completo, obsoletos gerados removidos e erro preservando resultado anterior.
Contrato: C3 já verde ao entrar; uv run --locked python -m unittest discover -s tests -p test_design_system_contract.py -k test_us6_same_site_replaces_current_preserving_unowned -v: 1/1 verde; trava íntegra.
Testes executados: uv run --locked python -m unittest discover -s tests -p test_ds_generation.py -v: 3/3; C3: 1/1.
Pendências: nenhuma nesta fase.

## Phase 6 - US3 + US4 (P2) — contextos e legado honestos

### Goal

Completar cobertura de estados/modos e aproveitar legado sem inventar observações.

### Contrato da fase

- C5: `test_us4_legacy_partial_and_empty_keeps_previous`.

`uv run --locked python -m unittest discover -s tests -p test_design_system_contract.py -k test_us4_legacy_partial_and_empty_keeps_previous -v`

`powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 002-design-system-extracao-deterministica`

Os testes já estão escritos e travados; não são itens de implementação.

### Implementation

- [X] T025 [US3/US4] Completar em source.py/api.py a qualidade de legado/fallback e associação de estilo original incerto: declarações/medidas locais não viram observed, fonte ausente e entrada inútil geram motivos corretos. → contrato: C5. Referências: FR-004, FR-009, FR-021, FR-022, FR-023, SC-008.
- [X] T026 [US3/US4] Implementar em extract.py o agrupamento verificável de variantes/estados por página/frame/modo e famílias candidatas, sem deduplicação que apague diferenças ou pareamento por aparência apenas. → contratos: C2,C5. Referências: FR-013, FR-014, FR-016, FR-018, SC-004.
- [X] T027 [US3/US4] Completar extract.py/assets.py para ícones/imagens, motion declarado, pseudo-elementos e representações visuais de canvas/shadow já presentes; não prometer estrutura editável ou executar animações JS originais. Referências: FR-011, FR-019.
- [X] T028 [US3/US4] Aplicar em api.py/source.py/inspect.py/assets.py os limites em tempo de execução, processamento incremental, fronteiras de checkpoint e saída parcial coerente; não iniciar unidade nova após deadline. → contrato: C5. Referências: FR-003, FR-022, FR-031, SC-008, SC-010.

### Tests

Testes adicionais ao contrato (ou execução dos gates na fase Polish):

- [X] T029 [Tests] Criar tests/test_ds_contexts.py para legado parcial/empty, estados indisponíveis, mobile ausente, fonte faltante, frame independente e associação incerta; validar que screenshot sozinho não gera código fictício. → contrato: C5. Referências: FR-009, FR-016, FR-018, FR-021, SC-002, SC-004, SC-008.
- [X] T030 [Tests] Criar tests/test_ds_budget.py com ManualClock/limites de contexto/arquivo/output, reprodutibilidade e validação incompleta; garantir erro sem pacote coerente e preservação do anterior. → contrato: C5. Referências: FR-013, FR-022, FR-023, FR-031, SC-008, SC-010.

### Critério de Conclusão

Comando C5 → 1/1 verde; contrato completo → 5/5 verdes e trava002 íntegra. Legado útil parcial, vazio com diagnóstico, limites e diferenças de contexto demonstrados.

### Registro da Fase

Status: concluída
Feito: Contextos, legado, representação visual e limites finalizados; timeout conserva fundamentos já observados sem iniciar novas leituras.
Contrato: uv run --locked python -m unittest discover -s tests -p test_design_system_contract.py -v: 5/5; travas001/002 íntegras.
Testes executados: test_ds_contexts.py: 3/3; test_ds_budget.py: 3/3; test_design_system_contract.py: 5/5 verdes.
Pendências: nenhuma nesta fase.

## Phase 7 - US5 (P2) — interface, API e acompanhamento

### Goal

Permitir geração independente pelos dois pontos de entrada e consulta persistente com progresso.

### Contrato da fase

Sem contrato novo nesta fase. Preservar contratos já verdes e registrar os que continuam vermelhos por implementação pendente.

### Implementation

- [X] T031 [US5] Criar website_downloader/design_system/web.py com Blueprint, catálogo de source_id, resolve e acesso persistente por site_id/manifesto; provider de root por requisição, paths validados e erro por campo. Referências: FR-001, FR-002, FR-025, FR-029, FR-033, SC-009.
- [X] T032 [US5] Criar website_downloader/design_system/jobs.py para reserva local por site, worker da API pública, conflito de lock externo explícito, status/qualidade separados e retenção só de jobs finalizados; não reutilizar estado de download. Referências: FR-024, FR-030, SC-009.
- [X] T033 [US5] Criar website_downloader/templates/design_system_panel.html e website_downloader/static/design-system.js e incluir na templates/index.html: seleção, origem/destino/limites, botão após download e consulta do catálogo, sem geração automática. Referências: FR-001, FR-002, FR-008, FR-025, FR-029, FR-032, SC-009.
- [X] T034 [US5] Acrescentar jobs.py/web.py/static/design-system.js: SSE com replay limitado, tempo/última atividade, reconexão e polling; teclado/foco/status acessíveis e formulário bloqueado até término confirmado. Referências: FR-024, FR-032, SC-009.
- [X] T035 [US5] Registrar Blueprint em website_downloader/app.py com mudanças mínimas; integrar recuperação no startup/leituras e rotas de preview/download com CSP sandbox, relatórios persistentes e aceite pending; preservar rotas de captura. Referências: FR-023, FR-025, FR-033, FR-034, SC-009.

### Tests

Testes adicionais ao contrato (ou execução dos gates na fase Polish):

- [X] T036 [Tests] Criar tests/test_ds_web.py para contratos HTTP, identidade inválida, roots patchados, geração independente, jobs concorrentes, replay/status, reinício e CSP/manifesto/traversal; conferir regressão da API de captura. Referências: FR-002, FR-024, FR-030, FR-033, SC-009.

### Critério de Conclusão

test_ds_web.py e regressão da captura verdes; contratos C1–C5 e ambas as travas íntegros. API/seleção/pós-download funcionam sem gatilho automático, com preview isolado e resultado consultável após reinício.

### Registro da Fase

Status: concluída
Feito: Blueprint, jobs independentes, seleção/destino/limites, botão pós-captura, SSE com replay/polling e preview sandbox integrados.
Contrato: uv run --locked python -m unittest discover -s tests -p test_design_system_contract.py -v: 5/5; check-contract-tests.ps1 -Slug 002-design-system-extracao-deterministica: trava íntegra.
Testes executados: uv run --locked python -m unittest discover -s tests -p test_ds_web.py -v: 5/5; fixtures HTTP corrigidas na primeira iteração, sem mudar contratos.
Pendências: nenhuma nesta fase.

## Phase 8 - Polish — verificação integrada e documentação

### Goal

Concluir evidências reproduzíveis e deixar a feature pronta para o aceite do usuário.

### Contrato da fase

- C1: `test_us1_us2_catalog_tokens_and_evidence_without_network`.
- C2: `test_us2_exports_are_portable_and_contexts_not_flattened`.
- C3: `test_us6_same_site_replaces_current_preserving_unowned`.
- C4: `test_us6_recovers_interrupted_swap_and_rejects_reentry`.
- C5: `test_us4_legacy_partial_and_empty_keeps_previous`.

`uv run --locked python -m unittest discover -s tests -p test_design_system_contract.py -v`

`powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 002-design-system-extracao-deterministica`

Os testes já estão escritos e travados; não são itens de implementação.

### Implementation

- [X] T039 [Polish] Atualizar README.md, quickstart.md e .planning/memory/design-system-extraction.md com uso real, saída/limites/sobrescrita, limitações e evidências confirmadas; não declarar aceite humano ou prova de sites públicos por teste local. Referências: FR-034, SC-011.
- [X] T040 [Polish] Conferir checklist de release, rastreabilidade FR/SC e documentação final; atualizar backlog pelo script e status de execução da feature sem reescrever a spec, mantendo aceite do usuário pendente. Referências: FR-034, SC-011.

### Tests

Testes adicionais ao contrato (ou execução dos gates na fase Polish):

- [X] T037 [Tests] Executar suíte completa e ambas as travas e registrar correções/evidências em verification.md; distinguir os cinco contratos sintéticos de integrações/browser, manter baseline de captura e todos os testes adicionais verdes. Referências: SC-003, SC-011.
- [X] T038 [Tests] Criar e executar tests/smoke_design_system.py: Chromium real/servidores locais em raízes temporárias, dois pontos de entrada, estados/modos, fontes, portabilidade, legado, A→B, falhas/conflitos, recuperação de processo, SSE e reinício; evidências .cache/design-system/evidence/002/. Referências: FR-002, FR-003, FR-006, FR-007, FR-008, FR-017, FR-020, FR-021, FR-024, FR-025, FR-027, FR-028, FR-030, FR-032, SC-001, SC-002, SC-004, SC-005, SC-006, SC-007, SC-008, SC-009, SC-011.

### Critério de Conclusão

Contrato completo → 5/5 verdes e ambas as travas íntegras; npm.cmd test, npm.cmd run test:download e smoke_design_system.py aprovados. Documentação consistente, evidências identificadas, aceite final pendente do usuário.

### Registro da Fase

Status: concluída
Feito: Entrega e documentação concluídas: catálogo/tokens/exemplos locais, dois pontos de entrada, sobrescrita recuperável e runtime5001 atualizado sem captura ativa. Evidências em verification.md.
Contrato: Cinco contratos002 verdes na suíte completa; check-contract-tests.ps1 de 001 e002: SHA256 íntegros; spec preservada.
Testes executados: npm.cmd test:95/95; test_ds_exports.py:3/3 após caso adicional; npm.cmd run test:download aprovado; uv run --locked python tests/smoke_design_system.py aprovado (dez cenários Chromium locais). Iterações/correções registradas em verification.md.
Pendências: nenhuma nesta fase.

## Checklist de Release

- [X] Fase 1 concluída e registro preenchido com evidências reais.
- [X] Fase 2 concluída e registro preenchido com evidências reais.
- [X] Fase 3 concluída e registro preenchido com evidências reais.
- [X] Fase 4 concluída e registro preenchido com evidências reais.
- [X] Fase 5 concluída e registro preenchido com evidências reais.
- [X] Fase 6 concluída e registro preenchido com evidências reais.
- [X] Fase 7 concluída e registro preenchido com evidências reais.
- [X] Fase 8 concluída e registro preenchido com evidências reais.
- [X] Todos os cinco contratos 002 verdes; check-contract-tests.ps1 de 001 e 002 íntegros.
- [X] npm.cmd test aprovado, incluindo regressão atual e novos testes complementares.
- [X] npm.cmd run test:download aprovado sem comprometer captura/UI legadas.
- [X] uv run --locked python tests/smoke_design_system.py aprovado em raízes temporárias, com Chromium real.
- [X] Fonte/resultado movido, assets/fontes, contextos, legado, substituição, interrupção e reinício verificados.
- [X] Runtime, dependências, Chromium e serviços locais necessários disponíveis; evidência local separada de real pública.
- [X] Limites, progresso e partial/error honestos; heartbeat não substitui avanço comprovado.
- [X] Nenhum original/acervo não relacionado alterado; limpeza somente de paths próprios validados.
- [X] README, quickstart, verification e backlog consistentes; ausência de lint/tsc/build registrada como não aplicável.
- [X] Sem achados críticos abertos antes de apresentar; aceite final do usuário continua pendente.

## Phase 9 - Qualidade visual após avaliação do usuário

Solicitada em 2026-12-06: usar o acervo Netflix como referência de qualidade, mantendo identidade e evidência de cada site. Sem LLM, novo download, modificação dos originais ou cópia de marca alheia.

- [X] T041 Melhorar classificação/priorização dos exemplares, reservar orçamento entre contextos/modos/estados e identificar header/hero/layout reais sem depender de h1.
- [X] T042 Refazer a composição do catálogo: abertura com hero real, tipografia aplicada, paleta agrupada, escalas visuais e biblioteca de componentes; inventário completo nos detalhes/exports, sem alterar valores/evidências.
- [X] T043 Adicionar regressões de seleção equilibrada, redução apenas visual dos tokens, hero sem h1 e E2E de catálogo responsivo; manter contratos travados.
- [X] T044 Gerar novamente FIAP a partir da captura existente, validar o resultado real e preservação das fontes, com QA desktop/mobile.
- [X] T045 Atualizar verificação/plano/backlog e recarregar o runtime se ocioso; aceite final permanece do usuário.

### Registro da Fase

Status: concluída.
Feito: seleção equilibrada, header/hero sem h1, composição visual do catálogo e FIAP regenerada: 88 exemplares/17 grupos/22 contextos. Fonte/exports preservados; partial e aceite pendente mantidos.
Contrato: contratos002 5/5 verdes; travas001/002 íntegras; spec preservada.
Testes executados: npm.cmd test 104/104; curation4/4 e contratos5/5 novamente após ajuste final; smoke_design_system.py aprovado; QA desktop/mobile sem overflow/requests externos; detector[] e runtime5001 atualizado. Evidências em verification.md.
Pendências: avaliação visual e aceite final do usuário.

## Phase 10 - Aproximação das referências Netflix, Prime Video e NeoReader

Solicitada em 2026-12-06: o resultado final deve ficar mais próximo de design-system/original/netflix, design-system/original/prime-video e design-system/new/NeoReader. Referências usadas somente como organização visual; cores, fontes, textos e marcas continuam vindo da captura selecionada (FR-006). Sem LLM, novo download ou alteração dos originais e do acervo de referência.

Lacunas observadas na comparação (screenshots 1440px): hero dividido em vez de abertura em sangria com imagem real, eyebrow e CTAs; cabeçalhos de seção sem numeração/eyebrow; tipografia com texto genérico em vez de papéis e textos reais; paleta plana sem grupos de fundo/texto/borda/destaque/gradiente; componentes com prévias vazias, texto repetido e sem variantes lado a lado; layout sem raios, sombras e breakpoints; ausência de motion declarado; tokens declarados (motion/@media) excluídos pelo limite sequencial.

- [X] T046 Inspeção: registrar tag e texto próprio curto em cada observação local e propriedades visuais dos exemplares, sem alterar identidade das evidências.
- [X] T047 Extração: aplicar o limite de tokens por seleção determinística equilibrada entre naturezas (observed/local_computed/declared), em vez de consumo sequencial; relatar o corte.
- [X] T048 Catálogo: navegação fixa com marca, hero em sangria com a referência real e CTAs no estilo do botão encontrado, cabeçalhos "NN — SEÇÃO", escala tipográfica por papel com textos e estilos reais, card de família/pesos.
- [X] T049 Catálogo: cores agrupadas por uso (destaque, fundos, texto, bordas, gradientes); componentes por família com amostras vivas a partir das propriedades medidas, variantes/estados lado a lado, descarte de prévias vazias; layout com espaçamentos, raios, sombras, breakpoints declarados e composições; motion somente declarado.
- [X] T050 Testes complementares da nova apresentação (papéis, grupos, prévia vazia, quotas de tokens); contratos travados intactos.
- [X] T051 Regenerar FIAP a partir da captura existente; QA visual desktop/mobile comparando com as três referências.
- [X] T052 Atualizar verification/plan/backlog; aceite final permanece com o usuário.

### Registro da Fase

Status: concluída em 2026-12-06.
Feito: inspeção registra tag/texto próprio; exemplares guardam propriedades medidas; limite de tokens com seleção equilibrada por natureza/categoria (antes 10.000 observed e 0 declared no FIAP); catálogo reescrito no padrão das referências (nav fixa, hero em sangria com imagem real, seções "NN — ", escala por papel com textos reais, card de família/pesos, cores por uso + gradientes, componentes por família com amostras vivas e variantes lado a lado, prévias uniformes/duplicadas descartadas, espaçamentos/raios/sombras/breakpoints/composições e motion declarado). FIAP regenerada da captura salva: 8 papéis tipográficos, 5 grupos de cor, 11 demos + 22 itens sem prévia recolhidos, 3 breakpoints, 4 itens de motion; hashes da captura preservados; qualidade partial.
Contrato: contratos002 5/5; travas001/002 íntegras; spec preservada.
Testes executados: npm.cmd test 109/109; test_ds_presentation.py 5/5 (novo); smoke_design_system.py aprovado; QA 1440/390 sem overflow nem erros de página. npm.cmd run test:download não reexecutado (captura não alterada).
Pendências: avaliação visual e aceite final do usuário.
