# Implementation Plan: Geração determinística do design system original

**Feature:** 002-design-system-extracao-deterministica  
**Data:** 2026-12-06  
**Etapa:** planejamento concluído; implementação ainda não iniciada.

## Summary

Manter Python/Flask/Playwright e acrescentar um subsistema local de geração em website_downloader/design_system/. A entrada é uma captura selecionada, moderna ou legada; a saída é um único design system estável por site. Não haverá LLM, novas chamadas ao site externo ou reexecução de JavaScript original.

Inspecionar cópias sanitizadas, combinar evidências originais e medições locais sem misturá-las, extrair declarações/valores com contexto, construir catálogo fiel e exemplos estáticos e publicar com transação recuperável. A regra de sobrescrita do usuário vale só para o conjunto gerado; index.html/assets e capturas permanecem preservados.

## Technical Context

| Aspecto | Estado observado e decisão |
| --- | --- |
| Runtime/plataforma | Windows em J:/MCP Design System; Python 3.12.12 via .venv/uv. Sem .git ou branch; não inicializar Git. |
| Dependências instaladas | Flask 3.1.2, Playwright 1.57.0, beautifulsoup4 4.14.3, tinycss2 1.5.1, Pillow 13.0.0. Manter versões/uv.lock; nenhuma dependência nova prevista. |
| Arquitetura | App Flask único; capture.py e BrowserCaptureAdapter produzem referências; service.py compartilhado entre CLI e web; ArtifactStore exclusivo para capturas; offline.py reescreve cópias e analysis.py agrupa valores. |
| Reuso | confined/atomic_json, parser/walker CSS, perfis de browser, fixtures PNG/ManualClock e unittest. Não reaproveitar publish com sufixo nem rewrite_html como sanitizador suficiente. |
| Storage | sites/ é entrada imutável; design-system/original/<site_id>/ saída; .cache/design-system/ para staging, locks, journal e diagnósticos. Cache de transação no mesmo volume. |
| API/UI | Blueprint em web.py; painel/template e JS próprios incluídos na UI atual. Rotas existentes, porta 5001, downloader/CLI/start.sh mantidos. Resolver root_provider por requisição, respeitando patches dos testes atuais. |
| Testes reais | unittest; npm.cmd test e npm.cmd run test:download. Contratos 001 5/5 travados. Baseline atual 58/58; após stubs 58/58 em 78,680s, excluindo somente os novos contratos intencionalmente vermelhos. |
| Dados observados | FIAP ~845,6 MB/4.007 arquivos, capture-report 29,64 MiB e tokens inferidos 83,68 MiB; não carregar tudo nem tratar tokens antigos como observed. |
| Limites iniciais | 300s; 80 contextos; 200 exemplos; 10.000 tokens; 512 MiB candidato completo; 64 MiB por arquivo lido; 20.000 arquivos inventariados; 2.000 elementos/documento. Opções públicas e UI, parcial/erro explícitos. |
| Performance | Trabalho por contexto/asset, hashes streaming e corpos em disco. Target de aceitação é respeitar limites e publicar pacote coerente, não uma velocidade não medida. Finalização/rollback podem exceder deadline por I/O; não iniciar inspeção nova após prazo. |
| ADRs | .sdd/adr inexistente; nenhuma ADR contrariada. Esta é extensão local da stack existente. |
| Documentação atual | Context7 consultado; índices de tinycss2 e Playwright não correspondem exatamente às versões instaladas. Probes locais confirmaram parsing aninhado e evaluate/getComputedStyle com scripts da página desabilitados. research.md distingue essas evidências. |

## Decisões Invariantes

- **D-001:** captura selecionada é somente leitura; não visitar origem, executar JS da fonte, chamar LLM ou buscar recursos externos.
- **D-002:** identidade = hostname normalizado/IDNA sem www/caminho/query/hash, portas padrão removidas; outros subdomínios/portas distintos. Chave semântica e site_id/path reversível separados; sem colisão por substituição/truncamento. Entrada sem origem requer site_url; origem conhecida divergente é erro.
- **D-003:** um destino por site, sem -2/-3 e sem histórico. Resultado útil parcial também substitui o anterior; erro sem pacote útil conserva-o. Não fundir capturas.
- **D-004:** a única fronteira de geração é api.generate_design_system. Inspeção, validação e filesystem publisher são colaboradores públicos injetáveis; UI chama a mesma operação.
- **D-005:** observed, declared, local_computed e inferred são naturezas diferentes com evidência verificável. Índice tag@index não é seletor; não associar a DOM transformado por palpite.
- **D-006:** nomes/IDs de tokens e exemplos são determinísticos; nenhuma semântica primary/success inventada. Não injetar tokens nos CSS originais nem fundir escopos incompatíveis.
- **D-007:** exemplos são HTML/CSS estáticos, com contexto/estados/modos identificados; hero real quando identificável. Lógica de interação original está fora. Fragmento pode ampliar ancestrais ou usar full_context com limitação.
- **D-008:** previews isolados por frames/CSP sandbox sem scripts/same-origin. Assets locais sob ds-assets e exemplos sob ds-components; dependências portáteis. Nada de conteúdo ativo capturado na origem gerenciadora.
- **D-009:** publisher próprio usa lock não bloqueante de SO por site, manifesto de ownership restrito, candidato com arquivos não gerados preservados, journal e recuperação. Não alegar que duas renames são atômicas. Startup e leituras persistentes recuperam antes de expor resultado.
- **D-010:** limites explícitos/ajustáveis e checkpoints coerentes; ausência de validação, dependência ou estado não vira sucesso completo. Aceite humano continua pending.
- **D-011:** cinco contratos unittest novos e fixture travados; executor só implementa stubs e testes complementares. Nunca regravar travas de 001/002 ou alterar contratos para encaixar o código.
- **D-012:** jobs da geração separados dos downloads; status de execução e qualidade separados. Heartbeat não renova atividade. A captura permanece funcional mesmo quando a geração falha.
- **D-013:** somente dados gerados conhecidos podem ser substituídos/removidos. Preservar index.html/assets e outros arquivos de referência; colisões não geridas fora da superfície autorizada geram erro.

## Constitution Check

| Princípio | Pré-Design | Pós-Design | Evidência |
| --- | --- | --- | --- |
| I. Escopo e decisões explícitos | Conforme | Conforme | Seis respostas preservadas, especialmente sobrescrita; D-001/003/007; mapa FR/SC e 40 tasks. |
| II. Preservação de dados e originais | Conforme | Conforme | D-003/009/013; C3/C4; manifesto, rollback/recovery, input hashes e testes só em raízes temporárias. Sobrescrita é de derivado autorizada, não captura repetida. |
| III. Separação de responsabilidades | Conforme | Conforme | API/loader/inspector/extractor/assets/render/validator/publisher/HTTP separados, colaboradores públicos sem banco ou motor duplicado. |
| IV. Qualidade verificável e limitações honestas | Conforme | Conforme | C1-C5 vermelhos por NotImplementedError, 58 regressões verdes após stubs, travas íntegras; E2E real e aceite humano planejados; research distingue docs aproximadas/probes. |
| V. Simplicidade e reutilização | Conforme | Conforme | Stack e deps mantidas; Jinja da UI existente pode incluir painel, catálogo estático por builder HTML; transação adicional necessária para requisito de sobrescrita, sem serviço novo. |

Nenhuma violação ou dispensa de princípio. Não alterar a constitution.

## Project Structure

Árvore real observada, limitada às áreas relevantes; (*) foi criado no planejamento, sem implementação funcional:

```text
J:/MCP Design System/
  .planning/{backlog.md,memory/constitution.md,memory/design-system-extraction.md}
  .planning/scripts/powershell/{check-prerequisites,check-contract-tests,update-feature-status}.ps1
  .tools/{start.sh,check_contract_tests.py}
  scripts/check-contract-tests.cjs
  .sdd/specs/001-website-downloader-captura-completa/{spec.md,contract-tests.lock,...}
  .sdd/specs/002-design-system-extracao-deterministica/
    spec.md
    plan.md, tasks.md, research.md, data-model.md, quickstart.md, handoff.md (*)
    contracts/design-system-api.md (*)
    logic/{extraction,publication}.md (*)
    contract-tests.lock (*)
  website_downloader/
    app.py, service.py, capture.py, browser_capture.py, browser_scripts.py
    artifact_store.py, offline.py, analysis.py, validation.py
    templates/index.html
    design_system/{__init__,api,publication}.py (*)  # somente tipos/stubs
  tests/
    test_capture_complete_contract.py, capture_complete_fixtures.py  # trava001
    test_design_system_contract.py, design_system_fixtures.py (*)   # trava002
    test_capture_progress.py, test_analysis.py, test_downloader.py, ...
    smoke_download.py, local_site.py
  sites/                         # acervo existente, somente leitura
  design-system/{original,new}/   # acervo existente, preservado neste plano
  prompts/, index.html, README.md
  pyproject.toml, uv.lock, package.json, package-lock.json
```

Arquivos propostos para a execução, ainda ausentes: design_system/{source,inspect,extract,assets,render,validation,jobs,web}.py; templates/design_system_panel.html; static/design-system.js; tests/test_ds_{source,publication,extraction,exports,generation,contexts,budget,web}.py; tests/smoke_design_system.py. Não apresentar essa lista como código já existente.

## Complexity Tracking

| Violação | Por que é necessária | Alternativa mais simples rejeitada porque |
| --- | --- | --- |
| Nenhuma | Não há violação da constitution. A transação recuperável implementa preservação e sobrescrita simultaneamente. | Apagar/recriar perde dados; publicação exclusiva gera várias versões e contraria o usuário. |

## Estratégia de Testes

Prioridade: regras unitárias -> contratos/integração -> E2E Chromium local -> avaliação manual final.

### Contratos travados (5/5)

Arquivos: tests/test_design_system_contract.py (5 casos) e tests/design_system_fixtures.py (0 casos, helpers travados). Reutilizam PNG/ManualClock de capture_complete_fixtures.py, também protegido pela trava001. Fixtures de medida/validação são sintéticas e não substituem browser.

| ID | Teste | Origem | Fase de verde |
| --- | --- | --- | --- |
| C1 | test_us1_us2_catalog_tokens_and_evidence_without_network | US1/US2 P1; FR-003/006..014/031/034; SC-001..003/010 | 3, T011–T016 |
| C2 | test_us2_exports_are_portable_and_contexts_not_flattened | US2 P1 e US3; FR-015..020; SC-004/005 | 4, T017–T021 |
| C3 | test_us6_same_site_replaces_current_preserving_unowned | US6 P1; FR-026/028/029; SC-006/007 | 5, T022–T024 |
| C4 | test_us6_recovers_interrupted_swap_and_rejects_reentry | US6 P1; FR-027/030; SC-007; Constitution II | 2, T006–T010 |
| C5 | test_us4_legacy_partial_and_empty_keeps_previous | US4 e US6; FR-021..023/027; SC-008 | 6, T025–T030 |

Comando:
```powershell
uv run --locked python -m unittest discover -s tests -p test_design_system_contract.py -v
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 002-design-system-extracao-deterministica
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 001-website-downloader-captura-completa
```

Vermelho observado em .cache/sdd-plan-002/contracts-red.log:
- C1: ERROR NotImplementedError na geração.
- C2: ERROR NotImplementedError na geração.
- C3: ERROR NotImplementedError na geração.
- C4: ERROR NotImplementedError na transação.
- C5: ERROR NotImplementedError na geração.

Não há falha de import/sintaxe ou caso desabilitado. Travas: 5/5 casos, 2 arquivos, SHA256 verificados em cada feature. Não reescrever lock existente.

### Baseline e regressão

Baseline npm.cmd test: 58/58 em 82,179s, antes dos novos contratos.
Após os stubs: os mesmos 58/58 passaram em 78,680s; script de seleção executado:
```python
import unittest
suite = unittest.TestLoader().discover("tests")
def cases(item):
    if isinstance(item, unittest.TestSuite):
        for child in item:
            yield from cases(child)
    else:
        yield item
regression = unittest.TestSuite(t for t in cases(suite)
    if not t.id().startswith("test_design_system_contract."))
result = unittest.TextTestRunner(verbosity=2).run(regression)
raise SystemExit(0 if result.wasSuccessful() else 1)
```
Executado com uv run --locked python -, cwd raiz, somente para distinguir vermelho planejado de regressão. Logs baseline.log e regression-after-stubs.log no cache desta fase. Não transformar exclusão em comando de release.

### Gates de release

```powershell
npm.cmd test
npm.cmd run test:download
uv run --locked python tests/smoke_design_system.py
```
Mais as duas travas. smoke_design_system.py será criado em T038. Sem comandos de lint/tsc/build no projeto: não aplicável. E2E de 002 ainda não existe/passou neste plano; não reaproveitar a prova de captura001 como prova de geração.

Complementares: identidade/ports/IDNA/IPv6/Windows, CSS aninhado/escopos, associação incerta, local-only, fontes em origem opaca, limites, concorrência real, interrupção de processo e recuperação; testes de UI/Blueprint com root_provider sem acervo real. Avaliação manual apenas depois dos gates, com destino de sobrescrita visível.

## Traceability

| Requisito | Tasks |
| --- | --- |
| FR-001 | T001,T002,T003,T014,T031,T033 |
| FR-002 | T031,T033,T036,T038 |
| FR-003 | T011,T017,T020,T028,T038 |
| FR-004 | T002,T004,T012,T025 |
| FR-005 | T009,T013,T014,T015,T018,T022 |
| FR-006 | T011,T013,T019,T038 |
| FR-007 | T011,T013,T018,T038 |
| FR-008 | T013,T033,T038 |
| FR-009 | T012,T016,T025,T029 |
| FR-010 | T004,T012,T015,T016 |
| FR-011 | T012,T016,T027 |
| FR-012 | T012,T016 |
| FR-013 | T012,T016,T026,T030 |
| FR-014 | T011,T018,T026 |
| FR-015 | T017,T018,T021 |
| FR-016 | T019,T026,T029 |
| FR-017 | T011,T017,T019,T020,T038 |
| FR-018 | T002,T019,T026,T029 |
| FR-019 | T017,T020,T021,T027 |
| FR-020 | T017,T018,T020,T021,T038 |
| FR-021 | T003,T025,T029,T038 |
| FR-022 | T014,T015,T024,T025,T028,T030 |
| FR-023 | T015,T025,T030,T035 |
| FR-024 | T014,T032,T034,T036,T038 |
| FR-025 | T031,T033,T035,T038 |
| FR-026 | T006,T007,T009,T022,T023,T024 |
| FR-027 | T008,T010,T024,T038 |
| FR-028 | T007,T010,T022,T024,T038 |
| FR-029 | T001,T003,T005,T023,T031,T033 |
| FR-030 | T006,T008,T010,T032,T036,T038 |
| FR-031 | T004,T012,T016,T023,T028,T030 |
| FR-032 | T013,T019,T033,T034,T038 |
| FR-033 | T004,T005,T007,T010,T017,T020,T031,T035,T036 |
| FR-034 | T015,T035,T039,T040 |
| SC-001 | T013,T016,T038 |
| SC-002 | T011,T017,T020,T029,T038 |
| SC-003 | T012,T016,T021,T037 |
| SC-004 | T019,T026,T029,T038 |
| SC-005 | T017,T018,T020,T021,T038 |
| SC-006 | T022,T023,T024,T038 |
| SC-007 | T007,T008,T010,T024,T038 |
| SC-008 | T015,T025,T028,T029,T030,T038 |
| SC-009 | T031,T032,T033,T034,T035,T036,T038 |
| SC-010 | T004,T012,T016,T028,T030 |
| SC-011 | T037,T038,T039,T040 |

## Estado Atual

| Área | Estado |
| --- | --- |
| Progresso | 52/52 tarefas; fases1–10 concluídas |
| Catálogo | Composição visual, curadoria e exemplos equilibrados; FIAP regenerada sem novo download |
| Verificação | Suíte109/109; contratos5/5; smoke E2E aprovado; QA1440/390 sem overflow |
| Próximo | Avaliação do usuário; sdd-converge sugerido |
| Aceite | Pendente do usuário |

## Riscos e Decisões

- **R-001:** parser e documentação indexada não são versão exata; API de parsing instalada e browser sem scripts confirmados por probes. Manter a stack.
- **R-002:** índice de elemento observado não é seletor estável; association=context_only quando não comprovado, medição local em separado.
- **R-003:** duas renames não são uma operação atômica; journal/lock/recover obrigatório antes de leitura/declaração de disponibilidade.
- **R-004:** entradas grandes e dados duplicados exigem limite por arquivo, processamento incremental e não usar tokens inferidos como observação original.
- **R-005:** CSS global, herança, shadow/canvas e fonte ausente podem limitar exemplar isolado; full_context/visual_only e partial honesto, sem equivalente inventado.
- **R-006:** sandbox pode afetar fontes/recursos; data URI compartilhada e E2E HTTP de portabilidade obrigatórios, file:// evidência complementar.
- **R-007:** roots capturados no import quebrariam testes e poderiam atingir acervo real; Blueprint resolve provider por requisição e E2E usa TemporaryDirectory.
- **R-008:** cache e original devem compartilhar volume; preservar arquivos não gerados pode consumir orçamento e bloquear substituição sem apagá-los.

- **R-009:** generation_id opcional conecta UUID do job ao relatório persistido; chamadas de biblioteca continuam criando ID próprio. Resolvido nos testes HTTP e reinício E2E.
- **R-010:** estilos padrão de HTML vazio não constituem evidência útil. Inspeção descarta documento sem conteúdo/representação/controle visual; caso Chromium adicional aprovado. UI limpa resultado antigo antes de aguardar resolução da nova geração.

## Execution Notes

| Data | Fase/Story | Resumo | Pendência Principal |
| --- | --- | --- | --- |
| 2026-12-06 | 1 | Opções, identidade e fontes modernas/legadas implementadas; leitura confinada e fingerprint. | Fase 2: publicação recuperável. |
| 2026-12-06 | 2 | Publisher transacional: lock do SO, ownership, preservação, journal e recuperação; morte real entre renames testada. | Fase 3: catálogo e tokens. |
| 2026-12-06 | 3 | Catálogo, tokens CSS/JSON, evidências e pipeline de geração implementados; CSS declarado separado de observado. | Fase 4: exemplos portáteis e validação Chromium. |
| 2026-12-06 | 4 | Exemplos HTML/CSS isolados/portáteis; recursos locais, fontes embutidas e validação real por screenshots. | Fase 5: substituição integrada A→B. |
| 2026-12-06 | 5 | Sobrescrita A→B estável, parcial substituindo completo, obsoletos gerados removidos e erro preservando resultado anterior. | Fase 6: contextos, legado e limites. |
| 2026-12-06 | 6 | Contextos, legado, representação visual e limites finalizados; timeout conserva fundamentos já observados sem iniciar novas leituras. | Fase 7: Blueprint, jobs e interface. |
| 2026-12-06 | 7 | Blueprint, jobs independentes, seleção/destino/limites, botão pós-captura, SSE com replay/polling e preview sandbox integrados. | Fase 8: suíte integrada, Chromium E2E e documentação; aceite humano pendente. |
| 2026-12-06 | 8 | Entrega e documentação concluídas: catálogo/tokens/exemplos locais, dois pontos de entrada, sobrescrita recuperável e runtime5001 atualizado sem captura ativa. Evidências em verification.md. | Avaliação e aceite final do usuário; sdd-converge sugerido, não executado automaticamente. |

PRÓXIMO: Avaliação do catálogo visual reformulado; sdd-converge sugerido, aceite do usuário pendente.

## Arquivos Principais

- website_downloader/design_system/
- tests/test_ds_*.py e contratos002
- tasks.md e verification.md

## Cuidados para Retomada

- Windows: usar UTF-8 explícito e shutdown cooperativo do servidor de teste antes da limpeza. QA visual/portabilidade não deve modificar dados reais do usuário.

## Complemento autorizado - qualidade do catálogo (2026-12-06)

Usuário rejeitou a apresentação técnica e indicou Netflix como referência; autorizou melhorar o gerador e refazer FIAP. T041–T045 complementam os requisitos FR-006..008/014..018/024/031/032, sem alterar spec nem contratos. Direção: documentação visual que usa os próprios assets/componentes, com hero real, hierarquia e tipografia aplicada; dados técnicos preservados em detalhes/exports. Seleção equilibrada substitui consumo sequencial do orçamento. Nenhuma extração oficial/semântica é presumida.

- **R-011:** o limite global sequencial concentrava exemplares em poucos contextos. Resolvido com quotas, diversidade de famílias e prioridade de composições/controles. Agrupamento de valores é apenas visual; os escopos exportados são mantidos.
- **R-012:** prévias de referência podem incluir overlays fixos. O catálogo usa screenshot do exemplo isolado quando disponível, identifica diferenças e mantém HTML/contextos originais consultáveis.

Checkpoint9: T041–T045 concluídas em2026-12-06, com104 testes, contratos e E2E final aprovados. Ver verification.md e .cache/design-system/quality-002/.

## Complemento autorizado - aproximação das referências (2026-12-06)

Usuário pediu resultado mais próximo de Netflix, Prime Video e NeoReader. Fase 10 (T046–T052) complementa FR-006..008/011/014..018 sem alterar spec nem contratos. Decisões: organização visual das referências com valores apenas da captura; papéis tipográficos pela tag HTML; cores agrupadas pela propriedade; orçamento de tokens com partilha justa entre naturezas (R-013: o limite sequencial excluía todos os tokens declarados em capturas grandes); prévias uniformes/duplicadas descartadas. Evidências em verification.md e .cache/design-system/quality-003/.
