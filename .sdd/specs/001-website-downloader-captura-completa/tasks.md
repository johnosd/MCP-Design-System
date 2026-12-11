# Tasks: Captura completa e fiel de sites

**Feature:** 001-website-downloader-captura-completa · **Status:** Implementada; 40/40 tarefas, aceite humano pendente.

## Path Conventions

Raiz: J:\MCP Design System. Código Python em website_downloader/, template em website_downloader/templates/index.html, testes unittest em tests/, artefatos em sites/, temporários/diagnósticos nos caminhos de data-model.md. A ferramenta de trava usa scripts/check-contract-tests.cjs e .tools/check_contract_tests.py; os contratos e a fixture já existem, não são tarefas de escrita.

Ler plan.md, data-model.md, contracts/capture-api.md e logic/capture-pipeline.md antes de executar. Preservar todos os arquivos de contrato e fixture indicados no contract-tests.lock. Não substituir o motor inteiro sem respeitar a superfície pública. Os novos arquivos listados abaixo (exceto capture.py stub) serão criados na execução.

Os IDs Txxx contam implementação e testes adicionais, todos inicialmente pendentes. O checklist de release não duplica esses IDs. [P] foi omitido porque as fases compartilham a integração dos mesmos módulos.

## Phase 1 - Fundação

### Goal

Fixar opções, armazenamento e dependências sem trocar a stack nem perder compatibilidade.

### Contrato da fase

Sem contrato específico novo; manter os testes legados e a integridade dos arquivos travados. As verificações complementares ficam abaixo.

### Implementation

- [X] T001 `website_downloader/capture.py`: Validar CaptureOptions e manter a assinatura pública do stub; centralizar defaults 5/1/600/20 e desktop; expor validação reutilizável para UI, API e CLI. → contratos: test_quality_preserves_useful_timeout_and_errors_without_content; test_crawl_both_modes_share_page_limit_and_restrict_origin_depth (FR-001, FR-002, FR-025, FR-026)
- [X] T002 `pyproject.toml; uv.lock`: Adicionar tinycss2 e Pillow com uv, justificativas de research.md; conferir que a resolução não atualizou a stack existente sem necessidade.
- [X] T003 `website_downloader/artifact_store.py`: Criar staging por UUID, caminhos confinados, publicação exclusiva com .publishing, gravação atômica de relatório e diagnóstico persistente fora de sites úteis; seguir data-model.md e logic/capture-pipeline.md. → contratos: test_us1_preserves_originals_and_css_without_token_collision; test_us1_concurrent_repeated_captures_preserve_existing; test_quality_preserves_useful_timeout_and_errors_without_content (FR-003, FR-030, FR-032, SC-010)

### Tests

- [X] T004 `tests/test_capture_options.py; tests/test_artifact_store.py`: Adicionar testes de tipos/limites, paths, falha de publicação, diagnóstico, preservação e limpeza restrita, reaproveitando TemporaryDirectory dos testes existentes. (FR-003, FR-026, FR-032, SC-010)

### Critério de Conclusão

As tarefas e testes adicionais desta fase estão concluídos, os resultados e limitações foram registrados, sem afirmar cobertura de navegador real com base no fixture do contrato. As fases futuras continuam independentes no registro de progresso.

### Registro da Fase

Status: Concluída.
Feito: Opções estritas, armazenamento isolado e dependências instaladas.
Contrato: Sem contrato nesta fase; check-contract-tests.ps1 -Slug 001-website-downloader-captura-completa: trava íntegra.
Testes executados: uv run --locked python -m unittest discover -s tests -p test_capture_options.py -v (2/2); uv run --locked python -m unittest discover -s tests -p test_artifact_store.py -v (3/3); uv run --locked python -m unittest discover -s tests -p test_downloader.py -v (17/17).
Pendências: Fases seguintes; aceite final do usuário pendente.


## Phase 2 - US1 — Referência fiel (P1)

### Goal

Preservar originais e referências renderizadas, publicando uma versão offline sem colisões de tokens.

### Contrato da fase

- `test_us1_preserves_originals_and_css_without_token_collision`
- `test_us1_concurrent_repeated_captures_preserve_existing`

Comando da suíte de contratos: `uv run --locked python -m unittest discover -s tests -p test_capture_complete_contract.py -v`.
Integridade: `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 001-website-downloader-captura-completa`.

### Implementation

- [X] T005 [US1] `website_downloader/capture.py; website_downloader/artifact_store.py`: Implementar captura base por colaborador e persistência de corpos/DOM/manifesto; conferir originais e contextos no contrato público. → contrato: test_us1_preserves_originals_and_css_without_token_collision (FR-004, FR-005, FR-030, SC-002)
- [X] T006 [US1] `website_downloader/offline.py`: Reescrever HTML e CSS da cópia por tokens e bases corretas, preservando regras, cores e ordem; registrar transformações e dependências. → contrato: test_us1_preserves_originals_and_css_without_token_collision (FR-006, FR-007, FR-009, SC-002)
- [X] T007 [US1] `website_downloader/analysis.py`: Produzir análise de tokens em arquivo separado, com proveniência e identidade estável; não substituir valores no CSS original ou gerar --color-1 colidente na réplica. → contrato: test_us1_preserves_originals_and_css_without_token_collision (FR-006, FR-017, SC-002)
- [X] T008 [US1] `website_downloader/artifact_store.py; website_downloader/capture.py`: Gerar index.html de entrada com conteúdo real e capture.json compatível, concluir publicação exclusiva e preservar diretórios anteriores mesmo em corrida. → contrato: test_us1_concurrent_repeated_captures_preserve_existing (FR-003, FR-032, SC-010)
- [X] T009 [US1] `website_downloader/service.py; website_downloader/downloader.py; website_downloader/browser_capture.py`: Extrair o adaptador de navegador básico da aquisição atual (raw, rendered e screenshot da página principal) para permitir US1 utilizável antes das extensões de US2. Criar capture_with_options com colaborador opcional injetável; fazer download_site manter retorno Path e chamadas existentes, delegando ao pipeline único; transformar WebsiteDownloader.process em fachada compatível sem manter um segundo motor. (FR-001, FR-003)

### Tests

- [X] T010 [US1] `tests/test_offline.py; tests/test_analysis.py; tests/test_downloader.py; tests/test_browser_capture.py`: Verificar a aquisição básica com navegador real local e cobrir CSS com media/import/escapes, invariância dos originais e a fachada antiga. Adaptar apenas mocks destravados ao novo colaborador, preservando os cenários e assertions públicas dos 17 testes existentes. (FR-001, FR-004, FR-006, FR-007, SC-002, SC-010)

### Critério de Conclusão

`uv run --locked python -m unittest discover -s tests -p test_capture_complete_contract.py -v` → 2 contrato(s) desta fase verde(s), com as falhas esperadas dos contratos de fases posteriores discriminadas por nome; somente no Polish a suíte integral pode ser declarada verde, e `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 001-website-downloader-captura-completa` íntegro. As tarefas e testes adicionais desta fase estão concluídos, os resultados e limitações foram registrados, sem afirmar cobertura de navegador real com base no fixture do contrato. As fases futuras continuam independentes no registro de progresso.

### Registro da Fase

Status: Concluída.
Feito: Pipeline único conectado a serviço e fachada; raw/rendered/offline e análise separados.
Contrato: uv run --locked python -m unittest discover -s tests -p test_capture_complete_contract.py -v: C1/C3 verdes; C2 também verde pela transformação genérica; C4/C5 ainda vermelhos (deadline/crawl futuros). check-contract-tests.ps1 -Slug 001-website-downloader-captura-completa: trava íntegra.
Testes executados: uv run --locked python -m unittest discover -s tests -p test_offline.py -v (2/2 após corrigir escape na fixture adicional); test_analysis.py (1/1); test_browser_capture.py (2/2, Chromium local); test_downloader.py (17/17). Todos com o mesmo comando discover -s tests -p <arquivo> -v.
Pendências: Fases seguintes; aceite final do usuário pendente.


## Phase 3 - US2 — Conteúdo renderizado e orçamento (P1)

### Goal

Obter frames e conteúdo tardio com prontidão limitada, guardando resultados úteis ao esgotar o orçamento.

### Contrato da fase

- `test_us2_preserves_rendered_nested_frames_and_document_base`
- `test_quality_preserves_useful_timeout_and_errors_without_content`

Comando da suíte de contratos: `uv run --locked python -m unittest discover -s tests -p test_capture_complete_contract.py -v`.
Integridade: `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 001-website-downloader-captura-completa`.

### Implementation

- [X] T011 [US2] `website_downloader/browser_capture.py`: Criar CaptureAdapter real com perfil desktop/mobile existente, ciclo de vida do navegador e operações canceláveis/timeouts derivados do saldo global; encapsular asyncio sem alterar API síncrona. (FR-010, FR-027, SC-003)
- [X] T012 [US2] `website_downloader/browser_capture.py; website_downloader/browser_scripts.py`: Capturar árvore de frames, raw/srcdoc, DOM renderizado, baseURI e host no pai; aguardar e rolar cada contexto relevante, mantendo wrapper e origem. → contrato: test_us2_preserves_rendered_nested_frames_and_document_base (FR-008, FR-009, FR-010, FR-011, SC-003)
- [X] T013 [US2] `website_downloader/offline.py`: Reconstruir hosts de iframe para documentos locais renderizados, remover srcdoc somente da cópia offline e resolver imagens pela base de cada frame. → contrato: test_us2_preserves_rendered_nested_frames_and_document_base (FR-008, FR-009, SC-003)
- [X] T014 [US2] `website_downloader/browser_scripts.py; website_downloader/browser_capture.py`: Implementar sinais de prontidão de fontes/imagens/geometria, rolagem em containers e checkpoints de conteúdo virtualizado; registrar estagnação e limites sem destruir bibliotecas como regra geral. (FR-010, FR-011, SC-003)
- [X] T015 [US2] `website_downloader/capture.py; website_downloader/artifact_store.py`: Aplicar relógio único antes/depois das operações; preservar snapshot útil recebido no limite e publicar parcial; persistir diagnóstico quando não houver conteúdo. → contrato: test_quality_preserves_useful_timeout_and_errors_without_content (FR-022, FR-023, FR-024, FR-027, FR-030, FR-033, SC-009)
- [X] T016 [US2] `website_downloader/browser_capture.py`: Distinguir erro HTTP, tela de bloqueio/erro, documento vazio e conteúdo útil; registrar falhas de recursos/frames; não aceitar apenas a existência de index.html. (FR-023, FR-024, SC-009)

### Tests

- [X] T017 [US2] `tests/test_browser_capture.py; tests/test_capture_budget.py`: Adicionar integração real com Chromium e servidor local para execução tardia, srcdoc, frames aninhados, rolagem e instabilidade; testar deadline com relógio injetado e interrupção do adaptador. (FR-008, FR-009, FR-010, FR-011, FR-024, FR-027, SC-003, SC-009)

### Critério de Conclusão

`uv run --locked python -m unittest discover -s tests -p test_capture_complete_contract.py -v` → 2 contrato(s) desta fase verde(s), com as falhas esperadas dos contratos de fases posteriores discriminadas por nome; somente no Polish a suíte integral pode ser declarada verde, e `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 001-website-downloader-captura-completa` íntegro. As tarefas e testes adicionais desta fase estão concluídos, os resultados e limitações foram registrados, sem afirmar cobertura de navegador real com base no fixture do contrato. As fases futuras continuam independentes no registro de progresso.

### Registro da Fase

Status: Concluída.
Feito: Frames reais, srcdoc aninhado, prontidão observável, rolagem e prazo global com parcial útil.
Contrato: uv run --locked python -m unittest discover -s tests -p test_capture_complete_contract.py -v: 4/5 verdes; C2/C4 da fase verdes; C5 vermelho por crawl futuro. check-contract-tests.ps1 -Slug 001-website-downloader-captura-completa: trava íntegra.
Testes executados: uv run --locked python -m unittest discover -s tests -p test_browser_capture.py -v (4/4 Chromium local); uv run --locked python -m unittest discover -s tests -p test_capture_budget.py -v (2/2, duas iterações; inicialização com saldo subsegundo evita lançamento).
Pendências: Fases seguintes; aceite final do usuário pendente.


## Phase 4 - US3 — Estados, perfis e estilos (P2)

### Goal

Preservar estados isolados e estilos observados em desktop/mobile, sem executar ações de negócio.

### Contrato da fase

Sem contrato específico novo; manter os testes legados e a integridade dos arquivos travados. As verificações complementares ficam abaixo.

### Implementation

- [X] T018 [US3] `website_downloader/capture.py; website_downloader/browser_capture.py`: Executar modos desktop/mobile/both de forma identificada sob orçamento compartilhado, mantendo a lista inicial de documentos como alias estável e resultados por estado. → contrato: test_crawl_both_modes_share_page_limit_and_restrict_origin_depth (regra completa em Phase7) (FR-002, FR-013, SC-006)
- [X] T019 [US3] `website_downloader/browser_scripts.py`: Descobrir controles reconhecidos de menu, aba, accordion, dropdown, hover e foco; classificar aplicabilidade e excluir submit/navegação ou efeitos de negócio, sem confiar só em palavras do rótulo. (FR-012, FR-015, SC-004)
- [X] T020 [US3] `website_downloader/browser_capture.py`: Explorar uma ação por estado restaurado, preservar initial, aplicar max_states e produzir HTML/screenshot/proveniência, incluindo estados ignorados ou com falha. (FR-012, FR-013, FR-014, SC-004)
- [X] T021 [US3] `website_downloader/browser_scripts.py; website_downloader/analysis.py`: Extrair propriedades computadas e pseudo-elementos, vinculando elemento/frame/estado/modo; separar observações de inferências e tornar styles/tokens consultáveis. (FR-016, FR-017, SC-004)

### Tests

- [X] T022 [US3] `tests/test_capture_states.py; tests/test_style_observations.py`: Verificar cada classe de controle, restauração, nenhuma submissão, hover não aplicável, limites, screenshot por estado, proveniência e ausência de colisão entre modos. (FR-002, FR-012, FR-013, FR-014, FR-015, FR-016, FR-017, SC-004, SC-006)

### Critério de Conclusão

As tarefas e testes adicionais desta fase estão concluídos, os resultados e limitações foram registrados, sem afirmar cobertura de navegador real com base no fixture do contrato. As fases futuras continuam independentes no registro de progresso.

### Registro da Fase

Status: Concluída.
Feito: Estados isolados por ação/modo, limites visíveis e estilos computados/pseudo-elementos.
Contrato: Sem contrato específico nesta fase; check-contract-tests.ps1 -Slug 001-website-downloader-captura-completa: trava íntegra.
Testes executados: uv run --locked python -m unittest discover -s tests -p test_capture_states.py -v (2/2 Chromium local); uv run --locked python -m unittest discover -s tests -p test_style_observations.py -v (1/1 Chromium local).
Pendências: Fases seguintes; aceite final do usuário pendente.


## Phase 5 - US4 — Recursos modernos (P2)

### Goal

Ampliar recursos e componentes preservados sem confundir representação visual com estrutura editável.

### Contrato da fase

Sem contrato específico novo; manter os testes legados e a integridade dos arquivos travados. As verificações complementares ficam abaixo.

### Implementation

- [X] T023 [US4] `website_downloader/browser_capture.py; website_downloader/offline.py`: Acrescentar body_path opcional ao snapshot (default None, sem quebrar a fixture), persistir corpos progressivamente sob o contexto vivo do adaptador e tratar versões por URL/contexto e dependências CSS em cadeia, fontes, srcset/picture e recursos de pseudo-elementos; registrar ausências. (FR-018, SC-005)
- [X] T024 [US4] `website_downloader/browser_scripts.py; website_downloader/offline.py`: Serializar shadow roots abertos e CSSOM/adoptedStyleSheets para cópias, usando APIs compatíveis com 1.57; informar roots fechados e estilos inacessíveis. (FR-018, FR-019, SC-005)
- [X] T025 [US4] `website_downloader/browser_capture.py; website_downloader/artifact_store.py`: Guardar canvas como imagem/recorte quando possível e identificar visual_only e limitações; preservar screenshot integral de referência. (FR-014, FR-019, SC-005)

### Tests

- [X] T026 [US4] `tests/test_modern_resources.py; tests/test_offline.py`: Testar com Chromium local shadow aberto/fechado, CSS dinâmico, imports cíclicos, fontes/imagens responsivas e canvas exportável/não exportável; distinguir limitações de sucesso. (FR-018, FR-019, SC-005)

### Critério de Conclusão

As tarefas e testes adicionais desta fase estão concluídos, os resultados e limitações foram registrados, sem afirmar cobertura de navegador real com base no fixture do contrato. As fases futuras continuam independentes no registro de progresso.

### Registro da Fase

Status: Concluída.
Feito: Recursos em disco por contexto, cópia visual de shadow/CSSOM e canvas identificado visual_only.
Contrato: Sem contrato específico nesta fase; check-contract-tests.ps1 -Slug 001-website-downloader-captura-completa: trava íntegra.
Testes executados: uv run --locked python -m unittest discover -s tests -p test_modern_resources.py -v (2/2 Chromium local, canvas exportável e tainted real); uv run --locked python -m unittest discover -s tests -p test_offline.py -v (2/2). Duas iterações da fixture adicional: consulta DOM em vez de buscar texto também presente no script.
Pendências: Fases seguintes; aceite final do usuário pendente.


## Phase 6 - US5 — Verificação offline e revisão (P2)

### Goal

Entregar diagnóstico durável de qualidade e evidências para o aceite humano, preservando compatibilidade da interface.

### Contrato da fase

- `test_quality_preserves_useful_timeout_and_errors_without_content`

Comando da suíte de contratos: `uv run --locked python -m unittest discover -s tests -p test_capture_complete_contract.py -v`.
Integridade: `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 001-website-downloader-captura-completa`.

### Implementation

- [X] T027 [US5] `website_downloader/validation.py`: Reabrir por origem HTTP local isolada, bloquear rede externa/service workers, capturar requests, erros e ausências locais; obedecer deadline e manter verificação não executada explícita. (FR-020, FR-022, SC-008)
- [X] T028 [US5] `website_downloader/validation.py`: Comparar screenshots no mesmo perfil/estado com Pillow, registrar dimensões, diferenças e regiões variáveis; não criar limiar de aceite nem redimensionar para esconder divergência. (FR-021, SC-008)
- [X] T029 [US5] `website_downloader/capture.py; website_downloader/artifact_store.py`: Consolidar complete/partial/error conforme lógica e relatório v1, persistir acceptance.pending; não perder parcial útil nem diagnóstico de erro. → contrato: test_quality_preserves_useful_timeout_and_errors_without_content (FR-022, FR-023, FR-024, FR-030, FR-033, SC-009, SC-011)
- [X] T030 [US5] `website_downloader/app.py`: Manter rotas e SSE antigos, adicionar quality/report_url e consulta persistente de relatório/artefatos por capture_id após reinício; validar fronteiras de caminhos e não executar HTML na origem da UI. (FR-001, FR-030, FR-031, FR-032, SC-010, SC-011)
- [X] T031 [US5] `website_downloader/__main__.py; website_downloader/service.py`: Adicionar opções e resumo equivalentes no CLI/fachada; mostrar parâmetros efetivos, caminhos e faltas; manter exit 0 para parcial útil e erro 1, argumento inválido 2. (FR-001, FR-002, FR-025, FR-026, FR-031, SC-011)
- [X] T032 [US5] `website_downloader/templates/index.html`: Adicionar ambos, páginas internas opt-in e limites, resultado parcial/erro e acesso a evidências; manter rótulos/teclado/foco e ZIP opcional; não afirmar aceite automático. (FR-002, FR-025, FR-026, FR-031, FR-033, SC-011)

### Tests

- [X] T033 [US5] `tests/test_validation.py; tests/test_capture_api.py; tests/test_capture_cli.py`: Verificar isolamento offline real, diferenças/ausências, JSON/SSE compatíveis, relatório após expiração/reinício, traversal, ZIP sem remoção e resumo de qualidade sem aceite. (FR-001, FR-020, FR-021, FR-022, FR-023, FR-024, FR-030, FR-031, FR-032, FR-033, SC-008, SC-009, SC-010, SC-011)

### Critério de Conclusão

`uv run --locked python -m unittest discover -s tests -p test_capture_complete_contract.py -v` → 1 contrato(s) desta fase verde(s), com as falhas esperadas dos contratos de fases posteriores discriminadas por nome; somente no Polish a suíte integral pode ser declarada verde, e `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 001-website-downloader-captura-completa` íntegro. As tarefas e testes adicionais desta fase estão concluídos, os resultados e limitações foram registrados, sem afirmar cobertura de navegador real com base no fixture do contrato. As fases futuras continuam independentes no registro de progresso.

### Registro da Fase

Status: Concluída.
Feito: Validação offline isolada, screenshots/diffs e diagnóstico persistente ligados à API/CLI/UI; aceite sempre pendente.
Contrato: C4 já verde desde US2; check-contract-tests.ps1 -Slug 001-website-downloader-captura-completa: trava íntegra. C5 permanece pendente para US6.
Testes executados: uv run --locked python -m unittest discover -s tests -p test_validation.py -v (2/2); test_capture_api.py (2/2); test_capture_cli.py (2/2); test_downloader.py (17/17). npm.cmd run test:download: passou após restaurar nome legado da pasta; primeiro ensaio encontrou captura pelo nome divergente, corrigido sem tocar acervo.
Pendências: Fases seguintes; aceite final do usuário pendente.


## Phase 7 - US6 — Páginas internas com limites (P3)

### Goal

Expandir opcionalmente a coleta mantendo identidade de páginas e orçamento compartilhado.

### Contrato da fase

- `test_crawl_both_modes_share_page_limit_and_restrict_origin_depth`

Comando da suíte de contratos: `uv run --locked python -m unittest discover -s tests -p test_capture_complete_contract.py -v`.
Integridade: `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 001-website-downloader-captura-completa`.

### Implementation

- [X] T034 [US6] `website_downloader/capture.py`: Implementar BFS, admissão de páginas por URL e escopo da origem inicial final, depth/page/deadline compartilhados entre modos; reportar pendências ao parar. → contrato: test_crawl_both_modes_share_page_limit_and_restrict_origin_depth (FR-025, FR-026, FR-027, SC-006, SC-007)
- [X] T035 [US6] `website_downloader/capture.py; website_downloader/browser_capture.py`: Canonicalizar sem eliminar query/rotas hash silenciosamente, deduplicar e impedir ciclos/redirecionamento fora de escopo; manter limite de páginas independente de estados/modos. → contrato: test_crawl_both_modes_share_page_limit_and_restrict_origin_depth (FR-025, FR-028, SC-007)
- [X] T036 [US6] `website_downloader/offline.py`: Reescrever navegação apenas para páginas/modos capturados, preservar âncoras/destinos originais não coletados e diagnosticar rotas hash não suportadas. (FR-029, SC-007)

### Tests

- [X] T037 [US6] `tests/test_capture_graph.py; tests/test_capture_api.py`: Cobrir uma URL default, 5 páginas/depth 1/600s, both sem contagem dupla, query/hash/redirect/ciclos e navegação entre páginas; tempos reduzidos com clock para testes, sem depender de esperar dez minutos. (FR-025, FR-026, FR-027, FR-028, FR-029, SC-006, SC-007)

### Critério de Conclusão

`uv run --locked python -m unittest discover -s tests -p test_capture_complete_contract.py -v` → 1 contrato(s) desta fase verde(s), com as falhas esperadas dos contratos de fases posteriores discriminadas por nome; somente no Polish a suíte integral pode ser declarada verde, e `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 001-website-downloader-captura-completa` íntegro. As tarefas e testes adicionais desta fase estão concluídos, os resultados e limitações foram registrados, sem afirmar cobertura de navegador real com base no fixture do contrato. As fases futuras continuam independentes no registro de progresso.

### Registro da Fase

Status: Concluída.
Feito: BFS restrito à origem final, queries preservadas, hashes não suportados relatados e limites compartilhados entre modos.
Contrato: uv run --locked python -m unittest discover -s tests -p test_capture_complete_contract.py -v: 5/5 verdes; check-contract-tests.ps1 -Slug 001-website-downloader-captura-completa: trava íntegra.
Testes executados: uv run --locked python -m unittest discover -s tests -p test_capture_graph.py -v (4/4, incluindo Chromium real); uv run --locked python -m unittest discover -s tests -p test_capture_api.py -v (2/2). Três iterações: prioridade do motivo de interrupção e redirecionamento interceptado via CDP.
Pendências: Fases seguintes; aceite final do usuário pendente.


## Phase 8 - Polish, documentação e apresentação

### Goal

Fechar a rastreabilidade, passar os gates e preparar evidências para o aceite do usuário.

### Contrato da fase

Os cinco contratos existentes devem estar verdes.

Comando da suíte de contratos: `uv run --locked python -m unittest discover -s tests -p test_capture_complete_contract.py -v`.
Integridade: `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 001-website-downloader-captura-completa`.

### Implementation

- [X] T038 `README.md; .sdd/specs/001-website-downloader-captura-completa/quickstart.md`: Atualizar opções, layout dos artefatos, relatórios persistentes, classificação e roteiro de revisão; manter .tools/start.sh e não reescrever index.html do acervo fora do escopo. (FR-001, FR-031, FR-032, FR-033, SC-011)

### Tests

- [X] T039 `tests/smoke_download.py`: Estender o E2E existente com fixture rica local e fluxo UI/CLI, ambos/páginas internas, estados, frames, origem bloqueada, partial/error, ZIP e reinício; salvar evidências e remover só os diretórios desta execução. (FR-001, FR-003, FR-008, FR-012, FR-014, FR-018, FR-020, FR-025, FR-029, FR-031, FR-032, SC-003, SC-004, SC-005, SC-006, SC-007, SC-008, SC-009, SC-010)
- [X] T040 `.sdd/specs/001-website-downloader-captura-completa/tasks.md; .planning/backlog.md`: Executar suíte completa, cinco contratos, trava e quickstart; registrar cobertura WD-01 a WD-10 e FR/SC, separar evidências locais/reais e atualizar status técnico sem marcar aceite humano. (FR-030, FR-033, SC-001, SC-002, SC-003, SC-004, SC-005, SC-006, SC-007, SC-008, SC-009, SC-010, SC-011)

### Critério de Conclusão

`uv run --locked python -m unittest discover -s tests -p test_capture_complete_contract.py -v` → 5/5 verdes, e `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 001-website-downloader-captura-completa` íntegro. As tarefas e testes adicionais desta fase estão concluídos, os resultados e limitações foram registrados, sem afirmar cobertura de navegador real com base no fixture do contrato. A aprovação técnica permite apresentar evidências; o aceite final continua pendente até decisão do usuário.

### Registro da Fase

Status: Concluída.
Feito: 40/40 tarefas implementadas; documentação, rastreabilidade WD/FR/SC e evidências locais concluídas.
Contrato: powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 001-website-downloader-captura-completa: 5/5 verdes na suíte completa, trava íntegra; nenhum contrato/fixture regravado.
Testes executados: npm.cmd test: 55/55 verdes (inclui contratos); npm.cmd run test:download: UI/CLI, ambos, frames/estados, offline, partial/error, ZIP e reinício real aprovados. uv sync --locked: 23 pacotes resolvidos, versões anteriores mantidas. uv run --locked python .cache/sdd-execution/check_start.py: start.sh fora do cwd, HTTP200. bash -n .tools/start.sh e AST Python aprovados. Cinco rodadas progressivas da suíte completa/E2E durante refinamentos; fonte e encoding exigiram correção, sem flake aberto. Logs em .cache/sdd-execution/.
Pendências: Convergência técnica e aceite final do usuário; nenhum teste bloqueante aberto.


## Coverage

| Requirement / outcome | Tasks |
| --- | --- |
| FR-001 | T001, T009, T010, T030, T031, T033, T038, T039 |
| FR-002 | T001, T018, T022, T031, T032 |
| FR-003 | T003, T004, T008, T009, T039 |
| FR-004 | T005, T010 |
| FR-005 | T005 |
| FR-006 | T006, T007, T010 |
| FR-007 | T006, T010 |
| FR-008 | T012, T013, T017, T039 |
| FR-009 | T006, T012, T013, T017 |
| FR-010 | T011, T012, T014, T017 |
| FR-011 | T012, T014, T017 |
| FR-012 | T019, T020, T022, T039 |
| FR-013 | T018, T020, T022 |
| FR-014 | T020, T022, T025, T039 |
| FR-015 | T019, T022 |
| FR-016 | T021, T022 |
| FR-017 | T007, T021, T022 |
| FR-018 | T023, T024, T026, T039 |
| FR-019 | T024, T025, T026 |
| FR-020 | T027, T033, T039 |
| FR-021 | T028, T033 |
| FR-022 | T015, T027, T029, T033 |
| FR-023 | T015, T016, T029, T033 |
| FR-024 | T015, T016, T017, T029, T033 |
| FR-025 | T001, T031, T032, T034, T035, T037, T039 |
| FR-026 | T001, T004, T031, T032, T034, T037 |
| FR-027 | T011, T015, T017, T034, T037 |
| FR-028 | T035, T037 |
| FR-029 | T036, T037, T039 |
| FR-030 | T003, T005, T015, T029, T030, T033, T040 |
| FR-031 | T030, T031, T032, T033, T038, T039 |
| FR-032 | T003, T004, T008, T030, T033, T038, T039 |
| FR-033 | T015, T029, T032, T033, T038, T040 |
| SC-001 | T040 |
| SC-002 | T005, T006, T007, T010, T040 |
| SC-003 | T011, T012, T013, T014, T017, T039, T040 |
| SC-004 | T019, T020, T021, T022, T039, T040 |
| SC-005 | T023, T024, T025, T026, T039, T040 |
| SC-006 | T018, T022, T034, T037, T039, T040 |
| SC-007 | T034, T035, T036, T037, T039, T040 |
| SC-008 | T027, T028, T033, T039, T040 |
| SC-009 | T015, T016, T017, T029, T033, T039, T040 |
| SC-010 | T003, T004, T008, T010, T030, T033, T039, T040 |
| SC-011 | T029, T030, T031, T032, T033, T038, T040 |

## Checklist de Release

- [X] Phase 1 — Fundação concluída e registro preenchido.
- [X] Phase 2 — US1 — Referência fiel (P1) concluída e registro preenchido.
- [X] Phase 3 — US2 — Conteúdo renderizado e orçamento (P1) concluída e registro preenchido.
- [X] Phase 4 — US3 — Estados, perfis e estilos (P2) concluída e registro preenchido.
- [X] Phase 5 — US4 — Recursos modernos (P2) concluída e registro preenchido.
- [X] Phase 6 — US5 — Verificação offline e revisão (P2) concluída e registro preenchido.
- [X] Phase 7 — US6 — Páginas internas com limites (P3) concluída e registro preenchido.
- [X] Phase 8 — Polish, documentação e apresentação concluída e registro preenchido.
- [X] Todos os cinco contratos verdes e `check-contract-tests.ps1` íntegro; fixture e testes travados sem alteração.
- [X] `npm.cmd test` e `npm.cmd run test:download` aprovados; evidência de Chromium real contra servidor local.
- [X] Runtime, dependências e navegador disponíveis; configuração/serviço local verificados sem encerrar serviço alheio.
- [X] Preservação, ZIP, sessões/relatórios persistentes, partial/error e limites confirmados no quickstart.
- [X] README, backlog, FR/SC e WD-01 a WD-10 rastreáveis; limitações e evidências locais/reais separadas.
- [X] tsc/lint/build registrados como não aplicáveis enquanto esses gates não existirem; sintaxe/importação verificadas nos arquivos alterados.
- [X] Resultado apresentado ao usuário para aceite, sem marcar aceite automático. Ausência de teste físico não é bloqueio desta ferramenta local.
