# Implementation Plan: Captura orientada a componentes, estados e movimento

Data:2026-12-10, America/Sao_Paulo. Feature `004-captura-componentes-estados-motion`. Spec preservada: SHA256 `de08c11686480734cb6557b3c6642324291cad22b8f2dd6bab5048fbc8390387`.

## Summary

Implementar O01–O10 sem substituir a arquitetura local: restauração com replay de leituras observadas, identidade conservadora de elementos, observação por ação e pacote de evidências versionado. O gerador consome esse pacote para mostrar estados estáticos e exemplos animados autorais com controles. Otimizações preservam variantes/coverage; validação regional/temporal, SVG/pseudo e operações de reprocessamento/complementação completam as entregas.

Sequência: Setup/baseline → fundamento de dados/leitura → US1 restauração → US2 identidade → US3 ação/motion → US4 catálogo → US5 diversidade/estrutura → US6 desempenho → US7 validação → US8 avançados → US9 operações → Polish. Os contratos centrais existem e estão vermelhos; o planejamento não integra os stubs ao runtime.

## Technical Context

| Item | Estado observado / decisão |
| --- | --- |
| Linguagem/runtime | Python3.12.12 instalado; requisito3.12+ em pyproject; JS autoral no navegador, HTML/CSS e atalhos Node/npm. |
| Dependências instaladas | Playwright 1.57.0, Flask 3.1.2, BeautifulSoup 4.14.3, Pillow 13.0.0, tinycss2 1.5.1, requests 2.32.5; `uv.lock` preservado. Nenhuma nova dependência proposta. |
| Plataforma | Windows, ferramenta local individual; Chromium143.0.7499.4 confirmado em prova isolada. Mobile é emulação. |
| Arquitetura | Flask app/service → CaptureOptions/capture_site → BrowserCaptureAdapter → transformação/análise/persistência → OfflineValidator. Geração independente em design_system/api/source/inspect/extract/render/catalog/validation/publication. |
| Armazenamento | Arquivos em `sites/`, `design-system/original/` e `.cache/`; staging exclusivo e publicação própria existente. Sem banco/serviço adicional. |
| Contratos | unittest + `.tools/check_contract_tests.py`, wrapper PS/Node. Cinco casos no máximo por lock. Helpers001/002 e seus locks são dependências protegidas. |
| Limites vigentes | Desktop padrão; crawl opcional5 páginas/profundidade1/600s compartilhados; até20 estados; motion auto3s/6PNG/16MiB por página/modo, com limites finitos existentes. Não aumentar padrões. |
| Escala/concorrência | Dois jobs web por instância; um loop/browser por captura, contextos isolados por URL/modo. Manter sequencial interno por padrão; CLI independente não compartilha fila entre processos. |
| Performance | Nova baseline equivalente antes de alterar motor; reduzir duplicação/restauração/espera sem perda. Histórico003 não é baseline nova nem promessa pública. |
| Superfícies | API/UI de captura e geração existentes; operações de reprocessamento/complementação novas e CLI com prefixos explícitos. Relatórios schema1 com extensão opcional, sem ruptura de consumidores legados. |
| Segurança/preservação | Originais e acervo imutáveis; replay somente de dados normalizados e runtime próprio isolado; gerador/reprocess local sem rede externa. |
| ADRs | `.sdd/adr/` não existe na inspeção. Constituição1.1.0 vigente; decisões técnicas locais registradas aqui. Não há troca fundamental de stack a justificar. |
| Build/lint/tipos | Não há script de build, lint ou typecheck no package.json; não aplicáveis como gates atuais. Testes e E2E reais locais são obrigatórios. |

### Arquivos e padrões que orientam o design

- `browser_capture.py::_states` recarrega por ação, bloqueia fetch/xhr e usa índice do frame; precisa do port/restoration, mantendo deadline e browser ownership.
- `browser_scripts.py` contém readiness, discovery, estilos, serialização e observer; ampliar por operações pequenas, com assinaturas testáveis, sem desmontar bibliotecas da origem.
- `capture.py` contém dataclasses públicas e orquestração; acrescentar somente campos opcionais finais. Persistência preserva versões/used_by e schema1.
- `design_system/source.py` lê schema1 e paths confinados; consumir descriptor004 verificado, sem tratar tokens inferidos antigos como observações novas.
- `design_system/assets.py` remove scripts e aplica inert; não retirar proteção global. Wrapper de motion é novo e autoral, controles fora da região de referência.
- `design_system/web.py` publica arquivos manifestados com CSP script-none; exceção precisa de papel/hash compilados e sandbox opaco, não permissão por nome de arquivo.
- `publication.py` controla lock/journal/um destino por site; manter essa fonte de verdade e a preservação de arquivos não gerados.
- Testes usam unittest, colaboradores públicos/fixtures locais, `local_site` e smoke com servidor temporário; não usar a instância5001/acervo real como ambiente de teste.

## Decisões Invariantes

1. Sem serviços/dependências novas. Manter a arquitetura descrita; módulos especializados são colaboradores do pipeline único, não motores paralelos de captura.
2. Preservar a spec, contratos/locks001–003, originais e resultados existentes. Stubs004 são novos e não conectados até execução. Report schema1 permanece; extensão versionada possui caminho/hash verificados.
3. Restauração usa somente leituras bootstrap já observadas com chave contextual única; não libera fetch/xhr live ou GET de negócio. Redirects de documentos continuam sob proteção CDP atual.
4. Matching só confirma correspondência única por evidência contextual; índice, primeiro nó, ID duplicado ou semelhança visual não autorizam ação. Família e instância são entidades diferentes.
5. Ação conhecida tem gatilho/disparador explícitos antes do efeito; alvo pode ser outro elemento. Históricos de recarga não são renomeados como efeito de clique. Causa desconhecida permanece desconhecida.
6. Motion tem orçamento total por página/modo; limites não reiniciam por ação. Diversidade antes do corte, fases e perdas explícitas. Sequência idêntica não comprova movimento.
7. Manter motion legado003 e sua sanitização; dados004 estendem sem alterar contratos antigos. Replay novo normaliza whitelist e nunca contém source_script/funções/código externo.
8. SVG strokeDashoffset e pseudo opacity/transform são os mínimos avançados obrigatórios; timelines especiais/scripts/canvas/mídia mantêm evidência com categoria correta. Não prometer suporte universal nem usar fallback para dispensar os mínimos.
9. Catálogo raiz/estáticos continuam script-none. HTML novo de motion tem wrapper e runtime autorais com hash fixo, sandbox allow-scripts sem allow-same-origin e connect/form/object bloqueados. Nenhum documento capturado pode conceder permissões.
10. Geração manual, local e independente; um DS ativo por site e publicação recuperável existente. Complementar captura nunca gera/substitui DS automaticamente.
11. Estado base/deltas só são reutilizados com invalidação de ancestral/CSS/fontes/viewport; dúvida amplia coleta ou registra lacuna. Recurso igual pode compartilhar bytes, nunca apagar versão/contexto.
12. Validação estática e temporal separadas; comparação por frame/região/fase. Interpolação prova movimento local, não fidelidade à origem nem aceite humano.
13. Reprocess gera derivação nova sem rede externa; complementar é ação explícita com novo capture ID, escopo derivado dos gaps e proveniência. Não misturar sessões automaticamente.
14. Manter duas vagas e propriedade do loop/browser. Paralelismo interno fica desativado por padrão e só entra com benchmark equivalente de um/dois jobs; manter sequencial é decisão válida documentada.
15. Medir baseline nova e preservar artefatos; comparar mediana/variação/coverage. Não diminuir escopo, ocultar falhas ou selecionar rodada favorável para declarar velocidade.

## Constitution Check

| Princípio | Pré-Design | Pós-Design | Evidência |
| --- | --- | --- | --- |
| I Escopo e decisões explícitos | Conforme | Conforme | Spec73FR/20SC; decisão de exemplos animados; dez oportunidades rastreadas; limites/fora de escopo preservados. |
| II Preservação de dados e originais | Conforme | Conforme | Staging/publisher existentes; derivação de operações; hashes da spec/fontes e contratos C4/C5. |
| III Separação de responsabilidades | Conforme | Conforme | Policy/identidade puras, port browser, dados versionados, persistência e gerador/validador separados. |
| IV Qualidade verificável e limitações honestas | Conforme | Conforme | Cinco contratos vermelhos confirmados;134 testes existentes verdes; quickstart/benchmark/E2E e status parcial por categoria. |
| V Simplicidade e reutilização | Conforme | Conforme | Mesma stack e fontes de verdade; wrappers existentes; nenhum serviço/dependência adicional. |
| VI Evolução geral da captura | Conforme | Conforme | Fixtures por classe observável, sem domínio/classe/template de site em regras; contraprovas e riscos entre sites. |

## Project Structure

Recorte **real encontrado**, incluindo os stubs/testes004 já criados pelo planejamento:

```text
website_downloader/
  app.py, service.py, capture.py, capture_jobs.py, browser_session.py
  browser_capture.py, browser_scripts.py, motion.py, motion_runtime.js
  artifact_store.py, offline.py, analysis.py, validation.py, local_server.py
  restoration.py                  # stub público004, ainda não integrado
  component_evidence.py           # stubs públicos004, ainda não integrados
  __main__.py
  templates/index.html, templates/design_system_panel.html
  static/design-system.js
  design_system/
    api.py, source.py, inspect.py, extract.py, render.py, catalog.py
    assets.py, validation.py, publication.py, jobs.py, web.py
tests/
  local_site.py, capture_complete_fixtures.py, design_system_fixtures.py
  test_capture_complete_contract.py, test_design_system_contract.py
  test_capture_motion_contract.py, test_component_evidence_contract.py
  component_evidence_fixtures.py
  smoke_download.py, smoke_design_system.py, smoke_capture_motion.py
  benchmark_capture.py
.planning/templates/{plan,tasks}-template.md
.planning/scripts/powershell/{check-prerequisites,check-contract-tests,update-feature-status}.ps1
.tools/check_contract_tests.py
scripts/check-contract-tests.cjs
.sdd/specs/004-captura-componentes-estados-motion/
  spec.md, plan.md, tasks.md, research.md, data-model.md
  contracts/capture-operations.md
  logic/restoration-and-identity.md
  logic/motion-and-validation.md
  logic/reuse-and-operations.md
  quickstart.md, handoff.md, contract-tests.lock
```

Arquivos **a criar na execução**, não apresentados como implementação existente: `website_downloader/browser_state.py` (port/identificação), `resource_ledger.py` (reuso privado), `operations.py` (serviço), `design_system/motion.py` e `design_system/motion_runtime.js` (compilação/runtime), testes adicionais e runners004 listados nas tasks. Separar scripts browser por tema só se reduzir complexidade sem duplicar source of truth.

### Integração técnica

```mermaid
flowchart LR
    A[Service e limites] --> B[BrowserCaptureAdapter e port]
    B --> C[Policy de restauracao e identidade]
    B --> D[Observer por acao e estrutura]
    C --> E[Evidencia004 normalizada]
    D --> E
    E --> F[Persistencia e validacao regional temporal]
    F --> G[Capture report1 e extensao]
    G --> H[Gerador local e reader verificado]
    H --> I[Estaticos e motion autoral isolado]
    G --> J[Operacoes locais ou complemento explicito]
```

Detalhes normativos: `data-model.md`, `contracts/capture-operations.md` e três arquivos `logic/`. As interfaces públicas já importadas pelos contratos são `restore_state`, `RestorationPort`, `match_instances`, `build_action_motion`, `read_component_evidence` e `generate_design_system` existente.

## Complexity Tracking

Nenhuma violação da constitution identificada nos gates pré/pós-design. As separações novas têm responsabilidade concreta e usam o pipeline vigente. O custo adicional do wrapper de motion é necessário para a escolha do usuário; a alternativa mais simples de liberar scripts globalmente foi rejeitada e não constitui exceção aceita.

## Estratégia de Testes

### Contratos004 — cinco de cinco, imutáveis para o executor

Arquivos travados: `tests/test_component_evidence_contract.py` (**5 casos**) e `tests/component_evidence_fixtures.py` (**0 casos/helper**). Fixture reaproveita `PNG`/helpers001 e `make_modern`, `FixtureInspector`, `FixtureValidator`, `tree_hashes` já protegidos por contratos002. Não editar helpers antigos para adaptar o teste novo.

Comando real:

```powershell
uv run --locked python -m unittest discover -s tests -p test_component_evidence_contract.py -v
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 004-captura-componentes-estados-motion
```

| Caso | Origem / fase | Saída vermelha confirmada em10/12 |
| --- | --- | --- |
| `test_us1_restore_replays_known_reads_and_resolves_reordered_frame` | US1; FR-001–004; SC-001/002; Phase2 | NotImplementedError:004 restauração por evidência. |
| `test_us2_idless_instance_matches_but_duplicate_clones_stay_ambiguous` | US2; FR-010/011/014; SC-002/004; matcher na Phase1, integração na Phase3 | NotImplementedError:004 associação de instâncias. |
| `test_us3_click_trigger_and_panel_target_survive_normalization` | US3; FR-013/025–030/035; SC-005/006; Phase4 | NotImplementedError:004 movimento por ação. |
| `test_us4_generator_consumes_motion_with_controls_and_preserves_source` | US4; FR-044–051; SC-010/019; Phase5 | AssertionError:Observed motion must reach the generated catalog. |
| `test_evidence_reader_checks_hash_schema_and_root_boundary` | FR-009/014/015/065; SC-003/019; Phase1 | NotImplementedError:004 leitura de evidências. |

Execução: **5 casos,4 errors esperados de stub e1 failure esperado por motion não consumido**, sem erro de import/sintaxe. Log: `.cache/sdd-plan-004/contracts-red.log`. Lock004 gravado pelo wrapper real:5/5,2 arquivos, SHA256; locks001/002/003 também íntegros. Um vermelho de NotImplemented é estado correto do planejamento, não implementação aprovada. O caso C4 usa inspector/validator sintéticos e não comprova funcionamento real dos controles/CSP, que é gate E2E.

### Regressão conferida agora

Após criar os stubs, os **134 testes existentes passaram em209,315s**: `.cache/sdd-plan-004/existing-suite.log`. Comando executado, equivalente à suíte sem os novos contratos deliberadamente vermelhos:

```powershell
$env:PYTHONPATH='tests'
$testModules=Get-ChildItem -LiteralPath tests -Filter test_*.py | Where-Object Name -ne 'test_component_evidence_contract.py' | ForEach-Object BaseName
uv run --locked python -m unittest @testModules -v
```

`npm.cmd test`/discovery completo incluirá os5 vermelhos até implementação. Não ocultar isso com skip/expectedFailure nem afrouxar o lock. Na entrega final toda a suíte deve passar.

### Complementares e prova real

Ordem: unitários puros de matching/policy/normalização → integração de adapter/persistência/gerador/API → contratos já travados → E2E Chromium local → inspeção visual/manual como complemento. Adicionais vão em arquivos próprios `test_component_evidence.py`, `test_capture_restoration.py`, `test_capture_components.py`, `test_ds_motion.py`, `test_capture_operations.py`, `test_component_validation.py`; não duplicar contratos como única prova.

Polish deve criar/executar:

```powershell
npm.cmd test
npm.cmd run test:download
uv run --locked python tests/smoke_design_system.py
uv run --locked python tests/smoke_capture_motion.py
uv run --locked python tests/smoke_component_capture.py
```

Novo smoke verifica UI/API/CLI, restore com fetch/frame, classificação de clique, catálogo com controles reais, menos movimento/teclado, portabilidade HTTP isolada, CSS/fontes/SVG/pseudo, frame longo e operações; não usar5001/acervo real. Revalidar os quatro locks com seus slugs. Gate visual: revisar origem/captura/DS nas mesmas condições em desktop e mobile emulado; identificar diferenças, sem aceitar automaticamente por nota.

Prova de viabilidade já executada: `.cache/sdd-plan-004/platform-probe.json` para CSP/hash/opacidade e SVG/pseudo; não substitui smoke futuro.

Baseline004 nova e imutável: `.cache/capture-components/benchmark/004-baseline-20261210T133434/baseline.json`, SHA256 `07aa57fc74f89c5f42e7cefda72ae018935da467360cc1475a226698bab3709b`; ponteiro em `.cache/sdd-plan-004/baseline-location.json`. Aquecimento31,219s; medidas32,312/30,016/30,906s; **mediana30,906s**, amplitude2,296s. Todas as rodadas:2 páginas,4 modos,12 estados capturados,12 recursos e12 documentos, motion off; qualidade partial por limites declarados. Fixture SHA256 `1f08ac7144b241a14997c686fb0110ee2aad5497c9a97ddd529652a3b07a2e9a`. Nenhum ganho004 foi alegado: este é o valor anterior à implementação. Método obrigatório em `logic/reuse-and-operations.md`. Testes públicos/dispositivo físico não são gate aprovado nesta spec; qualquer prova futura fica separada.

## Estado Atual

| Área | Estado |
| --- | --- |
| Execução | Implementada em modo contínuo; 12 fases concluídas |
| Progresso | 66/66 tarefas |
| Contratos | 20/20 contratos verdes; check-contract-tests.ps1 para001/002/003/004:5/5 cada, quatro travas SHA256 íntegras |
| Próximo | Revisão do usuário e convergência formal quando solicitada |
| Aceite | Pendente do usuário |

## Riscos e Decisões

| ID | Risco / decisão de planejamento |
| --- | --- |
| R-001 | Replay bootstrap desconhecido/variante pode servir dado errado; chave contextual única e desconhecido abortado, sem liberar GET de negócio. |
| R-002 | Motion no catálogo conflita com inert/CSP; wrapper próprio e exceção por papel/hash/sandbox, estáticos/legado intocados. |
| R-003 | Mais classes de efeito podem aparentar suporte universal; mínimos SVG/pseudo fixados e fallback classificado por categoria. |
| R-004 | Schema/global pool pode quebrar consumidores/isolamento; extensão opcional e sequencial interno por padrão. |
| R-005 | Otimização pode reduzir coverage ou congelar estilo errado; baseline equivalente, invalidação conservadora e provas de variantes/fontes. |
| R-006 | Orçamento curto não cobre todas as fases/ações; alocação compartilhada e partial por insuficiência, nunca novo limite silencioso. |
| R-007 | Complementação pode misturar sessões ou trocar DS; novo ID/provenance e nenhuma geração automática. |
| R-008 | Resolvido: sequência precisa de duas imagens do mesmo contexto. Em orçamento configurado inferior a seis imagens, reservar duas para uma evidência visual contínua pode superar a fração heurística de1/3, sem aumentar o teto global. Canvas/mídia recebem prioridade sobre load nativo que já possui keyframes; contextos não amostrados permanecem lacunas. Regressão003 demonstrou que dividir duas imagens entre dois frames não preservava sequência válida. |
| R-009 | Resolvido: Windows converte LF em CRLF no write_text padrão, alterando os bytes do script usados na política por hash. HTML autoral usa newline LF explícito. Pause nativo pode ter tarefa pendente; o controle fixa currentTime ao pausar, e o teste real verifica estabilidade antes/depois. |
| R-010 | Resolvido: experimento opt-in `tests/benchmark_component_concurrency.py --experiment` mede aquisição com largura1/2 sob1/2 jobs e preserva fingerprints. A prova exclui restauração, motion, persistência e validação integrais; não demonstra ganho integrado com cobertura equivalente. Manter produção sequencial por captura, duas vagas web compartilhadas e ownership do adaptador. Evidência em `.cache/capture-components/benchmark/concurrency-20261210T175345-56e6e977/experiment.json`; CPU/heap só Python, sem afirmar RSS/CPU do Chromium. |
| R-011 | Resolvido no Polish: catálogo com múltiplos iframes revelou leituras concorrentes disputando a trava OS de publicação. Leituras do mesmo site agora são coordenadas por RLock local, conservando a exclusão OS para geração/recuperação. A sandbox do documento pai também propaga restrições aos filhos: a raiz usa sandbox allow-scripts com script-src none; filhos estáticos mantêm sandbox vazio, e apenas o runtime autoral com hash/papel verificados recebe sua política de script. Testes paralelos e HTTP real cobrem as duas condições; contratos antigos preservados. |
| R-012 | Resolvido no Polish: em loop infinito, posicionar currentTime exatamente em uma duração volta ao primeiro frame. Menos movimento usa o instante imediatamente anterior à fronteira do ciclo, mantendo o traço SVG visível; é fase representativa do ciclo, sem inventar repouso natural. Teste Chromium dos dois runtimes verifica strokeDashoffset próximo de zero, e loops usam a categoria cycle_boundary na validação. |

## Execution Notes

| Data | Fase/Story | Resumo | Pendência Principal |
| --- | --- | --- | --- |
| 2026-12-10T16:34:43-03:00 | Phase0 | Hashes, quatro locks, ambiente, baseline imutável e corpus local conferidos. | nenhuma |
| 2026-12-10T16:37:24-03:00 | Phase1 | Leitura hash/schema/path, extensão compatível, fingerprint e matching conservador implementados. | nenhuma |
| 2026-12-10T16:43:42-03:00 | Phase2 | Restauração usa leituras gravadas e resolve frames/alvos por evidência; circuito por frame/causa e diagnóstico integrados. | nenhuma |
| 2026-12-10T16:48:32-03:00 | Phase3 | Identidades/variantes/estrutura e ações ligadas à evidência; gerador resolve node refs e preserva contexto incerto. | nenhuma |
| 2026-12-10T16:59:14-03:00 | Phase4 | Gatilho/alvo por ação, orçamento compartilhado e sequências por contexto preservados; runtime de captura suporta clique separado. | nenhuma |
| 2026-12-10T17:08:16-03:00 | Phase5 | Catálogo consome motion observado com controles autorais isolados e estáticos ao lado; publicação CSP/hash e painel integrados. | nenhuma |
| 2026-12-10T17:17:20-03:00 | Phase6 | Discovery por raiz CSS/Shadow aberto e condição ativa, seleção diversa, estrutura/estados/dependências e viewport real de cada documento registrados. | nenhuma |
| 2026-12-10T17:38:35-03:00 | Phase7 | Ledger por variantes e contexto, blobs deduplicados, memo CSS contextual, readiness por sinais, deltas verificados e fallback integral. Benchmark preservado: mediana 29.703s versus 30.906s (3.89%), dispersão 1.624s; mesma cobertura 2 páginas/4 modos/12 estados/12 recursos/12 documentos. Evidências de componentes já incluídas; motion auto tem custo adicional separado. | nenhuma |
| 2026-12-10T17:44:54-03:00 | Phase8 | Referências PNG por componente/container e fases start/middle/end com orçamento, geometria/fontes/assets/texto e denominadores explícitos. Comparação sem resize; validação temporal separada compara amostras observadas, timing e repouso; fase ausente não valida fidelidade. Catálogo/relatórios separam execução, qualidade e aceite pendente. | nenhuma |
| 2026-12-10T17:47:58-03:00 | Phase9 | Pseudo é par elemento/pseudo e SVG mantém defs/traço. Ambos runtimes autorais interpolam opacity/transform de pseudo e strokeDashoffset SVG. Timelines/composição incompatíveis e script/canvas/mídia permanecem evidência identificada; sequência igual não prova mudança. | nenhuma |
| 2026-12-10T17:54:17-03:00 | Phase10 | Operações transform/analyze/validate usam registry/hash, cópias declaradas e nova saída; complementação deriva URLs/modos de gaps conhecidos sem mesclar sessões. API/UI/CLI integradas à mesma fila de duas vagas, polling/SSE e relatórios persistentes. Hipótese de concorrência medida separadamente; produção permanece sequencial por captura por ausência de prova integrada. | nenhuma |
| 2026-12-10T18:46:30-03:00 | Phase11 | Integração e revisão visual concluídas: pacote, captura, catálogo animado e estáticos, controles, sandbox/hash, exportação HTTP e operações UI/API/CLI. Corrigidas inline contenção de leituras, sandbox ancestral, transição de sessão, SVG em menos movimento e persistência dos denominadores. Referências/qualidade parcial e aceite humano permanecem explícitos; originais preservados. | nenhuma |

PRÓXIMO: revisão e aceite do usuário; sdd-converge 004-captura-componentes-estados-motion quando solicitado. Execução concluída, sem fase adicional.

## Arquivos Principais

- `website_downloader/component_evidence.py`: pacote, identidades e cobertura.
- `website_downloader/browser_capture.py` e `browser_state.py`: aquisição, restauração e observação.
- `website_downloader/design_system/motion.py`, runtimes, `validation.py` e `web.py`: exemplos, provas e isolamento.
- `website_downloader/operations.py`, `app.py`, CLI e UI: derivações e complementação explícitas.
- `verification.md`, `README.md` e `.cache/capture-components/`: uso e evidências finais.

## Cuidados para Retomada

- Para gerar documentos autorais com CSP por hash, gravar newline LF explicitamente; o hash deve corresponder ao runtime compilado, não a uma normalização ad hoc de conteúdo recebido. Pausa da animação deve manter currentTime estável mesmo com a tarefa nativa pendente.
