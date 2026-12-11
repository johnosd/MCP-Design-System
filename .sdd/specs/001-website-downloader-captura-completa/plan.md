# Implementation Plan: Captura completa e fiel de sites

**Feature:** 001-website-downloader-captura-completa  
**Data:** 2026-12-06  
**Entrega da execução:** 40 tarefas, 8 fases, 6 histórias implementadas; aceite humano pendente.

## Summary

Manter a aplicação local Python/Flask/Playwright e reorganizar a captura em uma pipeline única, com adaptador de navegador, persistência, transformação offline, análise e validação separados. Todas as superfícies usam as mesmas opções e o mesmo orçamento. Guardar originais e DOM renderizado antes das adaptações; publicar referências por página/modo/estado, estilos e diagnóstico sem sobrescrever o acervo.

A spec reúne WD-01 a WD-10. O usuário escolheu referência visual e estados separados, desktop por padrão com opção mobile/both, páginas internas opt-in e limites 5 páginas / profundidade 1 / 600 segundos. Preservar parcial útil; erro sem conteúdo. Aceite final exclusivamente humano.

A constitution foi criada por entrevista nesta sessão. Ela permite substituir a stack com justificativa; esta feature não requer substituição. A execução implementou o pipeline e deixou os cinco contratos verdes, com trava original íntegra; verification.md reúne os resultados e os limites da prova local.

## Technical Context

| Aspecto | Evidência observada / decisão |
| --- | --- |
| Linguagem | Python >=3.12 em pyproject; .python-version=3.12; ambiente local 3.12.12 verificado. |
| Dependências atuais | Flask 3.1.2, Playwright 1.57.0, beautifulsoup4 4.14.3, requests 2.32.5 instalados; uv.lock existente. |
| Dependências propostas | tinycss2 para reescrita CSS por tokens; Pillow para diferenças de imagem, adicionar em T002. Justificativas em research.md; nenhuma instalada neste planejamento. |
| UI e execução | Flask local 127.0.0.1:5001, template HTML/JS, SSE e thread por download; CLI Python; npm como atalhos; .tools/start.sh validado anteriormente em Git Bash. |
| Armazenamento | sites/ persistente, .cache/website-downloader para temporários por execução; acrescentar relatório persistente isolado para erros. Sem banco. |
| Motor atual | downloader.py concentra navegador, captura de rede, HTML/CSS e mutações; service.py faz staging e reserva de nome. Não há camadas de frontend/backend separadas. |
| Testes | unittest; 17 testes existentes em tests/test_downloader.py. tests/smoke_download.py usa Chromium e servidor HTTP local real. |
| Plataforma | Windows atual, Bash/Git Bash opcional. Usar pathlib e nomes válidos em Windows; dependências de Linux/WSL não são assumidas. |
| Escala e performance | Uso local individual; múltiplas sessões possíveis preservam isolamento. Coleta sequencial limitada por orçamento global monotônico de 600s e 5 páginas/depth1; max_states=20 adicionais por página/modo, visível e ajustável. |
| Qualidade | Relatório de cobertura observada e screenshot diff; sem percentual universal de aceite e sem obrigação de amostra pública. |
| Gates existentes | npm test e npm run test:download; não há comandos tsc/lint/build/CI descobertos. Não inventar gates. |
| Git e ADR | Não há .git/branch neste diretório nem .sdd/adr existente. Não inicializar Git ou inventar SHA/branch como parte do plano. |
| Trava | Wrapper PowerShell existia sem scripts/check-contract-tests.cjs. Backend e adaptador unittest foram fornecidos no planejamento. |

## Decisões Invariantes

- **D-001:** originais em bytes e rendered de referência são imutáveis; transformações e inferências pertencem a cópias/analysis. Não injetar tokens novos no CSS da réplica.
- **D-002:** capture.py é a fronteira pública: CaptureOptions/Result e CaptureAdapter. O navegador e o validador offline são injetáveis; sem validador há partial/validation.not_run, nunca navegador oculto nos contratos. capture_site está implementado, mantendo a fronteira dos contratos. Não duplicar motor para CLI/UI/API.
- **D-003:** service.download_site continua retornando Path; a nova operação rica capture_with_options e o adapter mantêm um único pipeline. Testes legados destravados podem adaptar mocks à fronteira nova sem perder cenários; contratos não podem ser editados.
- **D-004:** cada execução possui UUID, staging próprio e reserva final exclusiva. Nunca passar pasta persistente preexistente ao construtor legado que executa rmtree. Relatório final e marcador de publicação controlam quando o resultado é exposto.
- **D-005:** status HTTP/SSE legado processing/complete/error permanece. Qualidade complete/partial/error e validation são campos distintos; resultado útil parcial fecha SSE como complete para compatibilidade. Nenhum deles é aceite humano.
- **D-006:** limite de páginas conta URL, não viewport/estado/frame. Both compartilha páginas e relógio; max_states padrão20 é limite operacional explícito. Não lançar coleta nova após deadline.
- **D-007:** wrapper e todos os frames relevantes permanecem representados; srcdoc original não substitui o DOM renderizado do frame. Bases de cada documento/folha são preservadas.
- **D-008:** index.html e assets/ na raiz do resultado continuam úteis ao fluxo existente; variantes detalhadas ficam sob pages/, com caminhos recalculados para cada nível.
- **D-009:** rede externa bloqueada na validação; mesma configuração visual da origem. Diferenças/limitações são evidência e podem tornar resultado parcial; não existe limiar de autoaceite.
- **D-010:** manter Playwright1.57 nesta feature; implementar serialização de shadow aberto sem include_shadow. Atualização futura precisa justificativa e regressões.
- **D-011:** páginas internas são opcionais e restritas à origem final da entrada; preservar query e estados hash significativos, não substituir links ausentes por # indiscriminadamente.
- **D-012:** testes travados são só cinco casos unittest e fixture, com checksums. E2E local e verificações de navegador real são provas complementares obrigatórias na execução.

## Constitution Check

| Princípio | Pré-Design | Pós-Design | Evidência |
| --- | --- | --- | --- |
| I. Escopo e decisões explícitos | Conforme | Conforme | Spec e 6 respostas preservadas; D-005/006/011; FR/SC associados às 40 tarefas; nenhuma coleta externa no planejamento. |
| II. Preservação de dados e originais | Conforme | Conforme | D-001/004; ArtifactStore, relatório persistente e caminhos confinados; C1/C3; T003/T005/T008. |
| III. Separação de responsabilidades | Conforme | Conforme | CaptureAdapter público, módulos navegador/offline/análise/persistência/validação; C1-C5 sem navegador; T009 mantém fachadas. |
| IV. Qualidade verificável e limitações honestas | Conforme | Conforme | 5 contratos vermelhos pelo stub, 17 testes legados verdes, trava íntegra, integração/E2E local planejados; aceite pending; quickstart e T039/T040. |
| V. Simplicidade e reutilização | Conforme | Conforme | Stack mantida; BS4/unittest/servidor local reutilizados; duas libs justificadas; backend de trava mínimo necessário ao wrapper existente. |

Sem violação pré ou pós-design; nenhuma dispensa de princípio. Módulos novos separam responsabilidades já presentes, sem adicionar serviço ou banco.

## Project Structure

Árvore observada, limitada às áreas relevantes (acervos não foram varridos):

```text
J:/MCP Design System/
  .agents/skills/sdd-plan/SKILL.md
  .planning/
    backlog.md
    memory/constitution.md
    memory/website-downloader.md
    templates/{plan,tasks,constitution}-template.md
    scripts/powershell/{check-prerequisites,check-contract-tests,update-feature-status}.ps1
  .tools/
    start.sh
    check_contract_tests.py                  # adicionado para a trava
  .sdd/specs/001-website-downloader-captura-completa/
    spec.md
    contract-tests.lock                     # gerado no planejamento
  scripts/check-contract-tests.cjs           # backend que faltava ao wrapper
  website_downloader/
    __init__.py
    __main__.py
    app.py
    service.py
    downloader.py
    capture.py                              # fronteira pública e orquestração implementadas
    templates/index.html
  tests/
    test_downloader.py
    smoke_download.py
    test_capture_complete_contract.py        # 5 casos travados
    capture_complete_fixtures.py             # fixture travada
  pyproject.toml
  uv.lock
  package.json
  package-lock.json
  README.md
  index.html                                # arquivo do acervo, fora desta feature
  sites/
  design-system/
  prompts/
```

Design desta pasta de feature: research.md, data-model.md, contracts/capture-api.md, logic/capture-pipeline.md, quickstart.md, plan.md, tasks.md e handoff.md. Arquivos de produção criados na execução: artifact_store.py, browser_capture.py, browser_scripts.py, offline.py, analysis.py e validation.py sob website_downloader/. Os caminhos dos testes complementares estão em tasks.md; não afirmar que já existem.

**Structure Decision:** aplicação local única com módulos por responsabilidade, sem monorepo novo, frontend framework, fila externa ou banco. Sessões em memória continuam transitórias; relatórios e arquivos são persistentes.

## Complexity Tracking

| Violação | Por que é necessária | Alternativa mais simples rejeitada porque |
| --- | --- | --- |
| Nenhuma | Não aplicável | Não aplicável |

Novos módulos e libs não são exceções: substituem regex/monólito onde isso é necessário à preservação e à validação. Async interno serve a cancelamento/saldo; não implica API async pública ou paralelismo irrestrito.

## Estratégia de Testes

Prioridade: unitários de regras -> contratos/integração -> E2E local -> revisão humana final. Os testes travados usam observações sintéticas por CaptureAdapter; não são prova de captura real de JavaScript, frames ou CSS no navegador.

**Contratos 5/5 do orçamento:** tests/test_capture_complete_contract.py. Fixture nova tests/capture_complete_fixtures.py também travada. O FakeDownloader antigo só escreve uma pasta do motor legado e não representa árvore de documentos; por isso não serve à nova fronteira. Reutilizaram-se unittest/TemporaryDirectory/ThreadPoolExecutor e a infraestrutura HTTP real existente para testes adicionais.

| ID | Teste | Origem | Fase que o deixa verde | Saída vermelha confirmada |
| --- | --- | --- | --- | --- |
| C1 | test_us1_preserves_originals_and_css_without_token_collision | US1/AC1-2; FR-004..007; SC-002; Constituição II | Phase2, T005-T007 | NotImplementedError: SDD-001: capture_site not implemented |
| C2 | test_us2_preserves_rendered_nested_frames_and_document_base | US2/AC1-2; FR-008..011; SC-003 | Phase3, T012/T013 | NotImplementedError: SDD-001: capture_site not implemented |
| C3 | test_us1_concurrent_repeated_captures_preserve_existing | US1/AC3; FR-003; SC-010; Constituição II | Phase2, T003/T008 | NotImplementedError: SDD-001: capture_site not implemented |
| C4 | test_quality_preserves_useful_timeout_and_errors_without_content | US2/AC3 e US5/AC2-3; FR-022..024/027/030/033; SC-009 | Phase3, T015; consolidar T029 | NotImplementedError: SDD-001: capture_site not implemented |
| C5 | test_crawl_both_modes_share_page_limit_and_restrict_origin_depth | US6/AC2-5; FR-025..028; SC-006/007 | Phase7, T034/T035 | NotImplementedError: SDD-001: capture_site not implemented |

Baseline do planejamento em 2026-12-06: 5 casos, 5 erros esperados no stub; nenhum ImportError/SyntaxError. Regressão existente: 17/17 verdes. As assertions depois do stub só serão exercitadas ao implementar; o vermelho atual não as substitui.

Comandos exatos a partir da raiz:

```powershell
uv run --locked python -m unittest discover -s tests -p test_capture_complete_contract.py -v
uv run --locked python -m unittest discover -s tests -p test_downloader.py -v
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 001-website-downloader-captura-completa
npm.cmd test
npm.cmd run test:download
```

Na implementação pode-se executar caso específico entrando na raiz de testes pela opção de módulo após descobrir a suíte; o comando de referência de integridade é sempre o mesmo. Não usar skips/only/todo/expectedFailure ou editar fixture para esconder falha.

**Trava:** contract-tests.lock tem SHA256, contagem5 por TestLoader e caminhos de dois arquivos. scripts/check-contract-tests.cjs delega ao adaptador stdlib .tools/check_contract_tests.py. Ele valida importação, count 1..5, ausência de skips e integridade; não é sandbox de execução de código Python. A semântica dos testes foi revisada e o executor é proibido de editar os travados ou a ferramenta para contornar os contratos.

**Evidências:** .cache/sdd-planning/001-website-downloader-captura-completa/contracts-red.log, existing-unit-tests.log e baseline.json. O baseline permite confirmar que código produtivo antigo, spec, README e index.html não foram alterados neste planejamento.

**Gates de entrega:** unitários/contratos verdes, trava íntegra, npm test, E2E real local de T039, quickstart e documentação. Sem comandos tsc/lint/build atuais; não aplicáveis. Hardware físico não é gate. Sites reais são evidência separada e não possuem amostra obrigatória; o aceite é do usuário.

## Estado Atual

| Área | Estado |
| --- | --- |
| Execução | Implementada: 40/40 tarefas; 8 fases concluídas em modo contínuo. |
| Gates | 55/55 testes, contratos 5/5 e E2E Chromium local aprovados; código testado conferido por SHA256. |
| Resultado | 40/40 tarefas implementadas; documentação, rastreabilidade WD/FR/SC e evidências locais concluídas. |
| Aceite | Pendente, exclusivo do usuário. |

## Riscos e Decisões

| ID | Risco/decisão no planejamento | Tratamento |
| --- | --- | --- |
| R-001 | Playwright instalado não suporta include_shadow | Resolvido: D-010; serialização compatível e integração real; research.md.|
| R-002 | Regex/tokenização altera cores, cascata e URLs | Resolvido: tinycss2 só na cópia; originais imutáveis; C1 e testes CSS.|
| R-003 | Escolha arbitrária de frame perde wrapper/srcdoc dinâmico | Resolvido: Árvore com bases/host; C2 e testes reais T017.|
| R-004 | Both/estados/crawl competem pelo orçamento | Resolvido: D-006, relógio global e operações canceláveis; C4/C5; limites e parcialidade visíveis.|
| R-005 | Expiração SSE e reinício perdem diagnóstico | Resolvido: Relatório persistente e acesso por capture_id; T030/T033.|
| R-006 | Backend da trava ausente no repositório | Resolvido: Shim e adaptador fornecidos, contagem5 e checksums verificáveis; sem runner novo.|
| R-007 | Mocks antigos acoplam o teste à variável WebsiteDownloader | Resolvido: T009/T010 adaptam wiring destravado sem eliminar os cenários; contratos usam colaboração pública.|
| R-008 | CSSOM fechado/canvas/virtualização/animação limitam estrutura ou comparação | Representação visual e limitação por caso; T024-T028; não declarar sucesso universal. |
| R-009 | Construtor legado apaga o output_dir recebido | Resolvido: fachada substituída; recusa destino existente e usa pipeline único. Teste legado de preservação e teste da fachada aprovados. |
| R-010 | Ausência de Git impede SHA/branch e diff convencional | Baseline de arquivos; não criar repositório ou inventar evidência Git. |
| R-011 | Interceptação comum não impediu redirecionamento de navegação posterior para outra origem no teste local | Resolvido: interceptar documentos via CDP Fetch.requestPaused antes do envio, incluindo hops redirecionados; Chromium já é a plataforma prevista. Evidência: test_capture_graph.RedirectBrowserTests. Fonte primária: https://github.com/ChromeDevTools/devtools-protocol/blob/master/pdl/domains/Fetch.pdl. |

| R-012 | Fonte real revelou mudanças de modo quirks/standards e encoding na cópia | Resolvido: preservar doctype na serialização visual e declarar UTF-8 na cópia offline. Comparação de fonte idêntica; raw/rendered intactos. Valores de controles e pseudoestados também ficam apenas na cópia visual. |

## Execution Notes

| Data | Fase/Story | Resumo | Pendência Principal |
| --- | --- | --- | --- |
| 2026-12-06 | Phase 1 | Opções estritas, armazenamento isolado e dependências instaladas. | Phase 2: referência fiel. |
| 2026-12-06 | Phase 2 | Pipeline único conectado a serviço e fachada; raw/rendered/offline e análise separados. | Phase 3: frames reais, prontidão e orçamento. |
| 2026-12-06 | Phase 3 | Frames reais, srcdoc aninhado, prontidão observável, rolagem e prazo global com parcial útil. | Phase 4: estados e estilos. |
| 2026-12-06 | Phase 4 | Estados isolados por ação/modo, limites visíveis e estilos computados/pseudo-elementos. | Phase 5: recursos modernos. |
| 2026-12-06 | Phase 5 | Recursos em disco por contexto, cópia visual de shadow/CSSOM e canvas identificado visual_only. | Phase 6: validação offline e revisão. |
| 2026-12-06 | Phase 6 | Validação offline isolada, screenshots/diffs e diagnóstico persistente ligados à API/CLI/UI; aceite sempre pendente. | Phase 7: crawl limitado e navegação local. |
| 2026-12-06 | Phase 7 | BFS restrito à origem final, queries preservadas, hashes não suportados relatados e limites compartilhados entre modos. | Phase 8: documentação, E2E rico e suíte completa. |
| 2026-12-06 | Phase 8 | 40/40 tarefas implementadas; documentação, rastreabilidade WD/FR/SC e evidências locais concluídas. | $sdd-converge 001-website-downloader-captura-completa; aceite final do usuário. |

PRÓXIMO: $sdd-converge 001-website-downloader-captura-completa; aceite final do usuário.

## Arquivos Principais

README.md; verification.md; quickstart.md; tests/smoke_download.py; .cache/sdd-execution/; .cache/website-downloader/evidence/complete/.

## Cuidados para Retomada

- Inicialização Playwright com saldo inferior a 1 segundo não é iniciada: retorna time_limit. Cancelamento durante launch com saldo subsegundo ficou pendurado no driver; foi encerrada somente a árvore própria do teste. Teste reproduzível em test_capture_budget.py.

- O adaptador real grava recursos em temporário e deve permanecer em contexto vivo até a persistência; service.capture_with_options gerencia esse ciclo. Testes diretos devem fechar o adaptador.
- Recursos HTTP redirecionados guardam aliases e final_url; CSS resolve pela base final e pelo contexto de página/modo/estado. Não fundir versões por URL isolada.
- verification.md contém rastreabilidade WD-01 a WD-10 e SC-001 a SC-011. Não interpretar status Implementada como aceite do usuário ou prova em sites públicos.
