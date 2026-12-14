# Implementation Plan: Gestão completa pela aplicação web

## Summary

Transformar a interface local numa área de administração com três abas (Sites,
Design systems, Configurações): listar, excluir e recapturar sites; gerar, regerar e
excluir design systems; pedir ao Claude Code local uma versão melhorada, confinada e
validada; e paralelizar o trabalho dentro de uma captura. Tudo sobre a stack atual,
em arquivos, sem dependência nova. Fases em ordem de prioridade: fundação, US1, US2,
US3, US4, US5.

## Technical Context

- **Linguagem:** Python ≥ 3.12; JavaScript, HTML e CSS sem framework nem build.
- **Dependências:** Flask 3.1.2, Playwright 1.57.0, BeautifulSoup 4, tinycss2,
  Pillow, requests. Nenhuma nova. Externo opcional: Claude Code ≥ 2.1.248
  (instalado: 2.1.346, login claude.ai, plano pro).
- **Storage:** arquivos (ver [data-model.md](data-model.md)). Sem banco.
- **Testes:** `unittest` (`npm.cmd test`), smokes com Chromium real em servidores
  locais, contratos travados por `.tools/check_contract_tests.py`. Sem lint, tipos
  ou build no projeto.
- **Plataforma:** Windows 11, uso local, `127.0.0.1:5001`, uma instância.
- **Performance:** SC-005 ≥ 40% (multipágina, desktop+mobile; base 75,5 s) e
  SC-006 ≥ 20% (página única com estados; base 19,4 s) sobre o grau 1 na mesma
  máquina (research R-003).
- **Escala:** acervo atual ~750 MB em 8 capturas e 17 design systems;
  `generation-report.json` até 145 MB; `capture-report.json` até 22 MB.
- **Constraints:** contratos 001–005 intactos; `app.py` recebe `PROJECT_ROOT` por
  patch nos testes; a página `/` precisa manter `id="captureForm"`, `id="dsForm"`,
  `id="savedPath"`, o texto `/status/` e “Exportar ZIP” (testes existentes).
- **ADRs:** `.sdd/adr/` não existe. A decisão anterior de não acionar LLM (features
  002/005) é alterada pela spec 006 a pedido do usuário.

## Decisões Invariantes

- **DI-01** Exclusão é definitiva; sem lixeira nem desfazer. A pasta sai por rename
  atômico para `.cache` e é apagada em seguida; a sobra só é removida, nunca
  restaurada.
- **DI-02** Recapturar captura fora de `sites/` e troca com journal. Substitui
  quando `output_dir` existe (completa ou parcial). Erro, cancelamento ou queda
  preservam. O nome da pasta se mantém.
- **DI-03** Id de site = `sha256(pasta)[:24]`; id de design system
  `g-`/`l-`/`c-`. Nunca montar caminho com texto do cliente.
- **DI-04** Arquivos de uma captura nunca são editados. Dados do usuário ficam em
  `sites/.library.json`.
- **DI-05** `app-settings.json` na raiz. `POST /start-download` completa campos
  ausentes com `settings.capture`; sem o arquivo, o comportamento é o atual.
- **DI-06** Proteção por `Host` de loopback e `Origin`/`Sec-Fetch-Site`, sem token.
- **DI-07** Captura e catálogos de terceiros só são servidos com CSP `sandbox` sem
  `allow-same-origin`.
- **DI-08** `CaptureOptions.parallelism` 1–6, padrão 3; 1 é o caminho sequencial de
  hoje. Seleção de estados e orçamento de motion são decididos antes de despachar;
  integração na ordem original.
- **DI-09** Claude: `--safe-mode --restricted --permission-mode dontAsk`, só
  `Read,Write,Edit,Glob,Grep`, `cwd` na pasta do job, entradas copiadas, sem chave de
  API, uma geração por vez. Nunca relaxar para “fazer funcionar”.
- **DI-10** A referência ao vivo é coletada pelo app, **incluindo as interações
  seguras** que o motor de captura já executa (antes e depois de cada uma); o Claude
  não tem rede.
- **DI-11** O Claude não escreve JavaScript nem usa URL externa. Abas, diálogo,
  dropdown e aviso funcionam por um runtime autoral que o app injeta depois de
  validar, liberado por hash. Publicação em `design-system/claude/<ds_id>/` só depois
  de validar.
- **DI-12** Travas por item em arquivo, válidas entre o servidor e o CLI.

## Constitution Check

Constitution 2.0.0.

| Princípio | Pré-Design | Pós-Design | Evidência |
| --- | --- | --- | --- |
| I. Escopo e decisões explícitos | OK | OK | Decisões da spec viram DI-01..12; escolhas novas em R-001..R-011 |
| II. Preservação de dados e originais | OK (emenda 2.0.0) | OK | Apagar/substituir só por ação do item; DI-02 e journal; versão do Claude separada; confirmação ao sobrescrever catálogo manual (R-007) |
| III. Separação de responsabilidades | OK | OK | `busy`, `dirswap`, `settings`, `library`, `claude_design` sem Flask; blueprint só traduz HTTP; UI e CLI usam o mesmo pipeline |
| IV. Qualidade verificável e limites honestos | OK | OK | 5 contratos, smoke novo, benchmark com metas, Claude real separado dos testes com fake |
| V. Simplicidade e reutilização | OK | OK com justificativa | Sem dependência nem banco; reusa `retrying_replace`, `safe_path`, SSE e `_enqueue`; complexidade em Complexity Tracking |
| VI. Evolução geral da captura | OK | OK | Paralelismo genérico, fixtures locais, sem regra por site; riscos R-008..R-010 |

## Project Structure

```
website_downloader/
  app.py                  # registra o blueprint, guarda, settings no start-download, release por job
  web_management.py       # NOVO (stub): rotas /api/*, /library-files/*
  web_guard.py            # NOVO: Host/Origin
  busy.py                 # NOVO: travas por item, em arquivo (servidor e CLI)
  dirswap.py              # NOVO: troca de pasta com journal
  settings.py             # NOVO (stub): carregar/validar/salvar
  library.py              # NOVO (stub): sites e design systems
  operations_log.py       # NOVO: marcadores e lista de operações
  claude_design/          # NOVO (stub em __init__.py): cli, bundle, live, validate, jobs, prompt.md, runtime.js
  capture.py              # parallelism, cache_dir, lote de páginas/modos, transform em processos
  browser_capture.py      # forks por job, lanes de estado, _open_page
  offline.py              # worker de reescrita
  validation.py           # contextos em paralelo
  service.py              # repassa cache_dir
  __main__.py             # --parallelism; trava compartilhada em reprocess/complement
  design_system/web.py, jobs.py   # settings, travas, replaces_manual, on_finish
  templates/index.html, design_system_panel.html
  static/  design-system.js, capture-operations.js, tabs.js, library.js, settings.js, app.css (NOVOS os quatro últimos)
tests/
  test_web_management_contract.py, test_claude_design_contract.py,
  test_parallel_capture_contract.py, web_management_fixtures.py   # travados
  smoke_web_management.py, benchmark_parallel.py                  # NOVOS
.gitignore                # app-settings.json, design-system/claude/
```

Estrutura: projeto único, pacote `website_downloader/`; sem separação
backend/frontend.

## Complexity Tracking

| Violação | Por que é necessária | Alternativa mais simples rejeitada porque |
| --- | --- | --- |
| Lanes de estado com contexto próprio e integração ordenada | Estados são a maior fatia do tempo (R-003 do research) e o caso padrão é uma página só | Paralelizar só páginas/modos não acelera a captura padrão |
| `ProcessPoolExecutor` na reescrita offline | 89 de 229 s numa captura real, CPU pura | Threads não ganham com o GIL |
| Journal de troca de pasta | Recaptura substitui; queda no meio não pode perder a anterior | Apagar e publicar em sequência perde dados numa queda |
| Processo externo `claude` | Pedido explícito; usa o plano, sem chave | API exigiria chave e dependência (recusada na spec) |

## Estratégia de Testes

Prioridade: unitário → contrato/integração → E2E → manual.

```powershell
npm.cmd test
uv run --locked python -m unittest discover -s tests -p "test_web_management_contract.py" -v
uv run --locked python -m unittest discover -s tests -p "test_claude_design_contract.py" -v
uv run --locked python -m unittest discover -s tests -p "test_parallel_capture_contract.py" -v
uv run --locked python .tools/check_contract_tests.py --slug 006-gestao-web-claude
```

(`-m unittest tests.<módulo>` não acha os apoios; usar `discover -p`.)

### Contratos (5/5, travados)

| Teste | Origem | Vermelho esperado no planejamento |
| --- | --- | --- |
| `test_sites_are_listed_with_origin_and_only_the_chosen_one_is_deleted` | US1/AC1-3, FR-004/005/006/020/021, publicação interrompida | `501 != 200` em `GET /api/library/sites` |
| `test_saved_settings_drive_download_and_recapture_replaces_only_with_useful_content` | US3/AC1-2, FR-001/002/007, SC-002, US1/AC5, Const. II | lista de abas vazia em `GET /` |
| `test_every_kind_of_design_system_is_listed_and_only_the_chosen_one_is_deleted` | US2/AC1,3-5, FR-008/010/014/017 | `501 != 200` em `GET /api/library/design-systems` |
| `test_claude_runs_confined_and_only_valid_output_replaces_the_version` | US4/AC3-7, FR-011..014/016, DI-11, SC-007 (parte estrutural) | `NotImplementedError` em `generate_claude_version` |
| `test_parallel_capture_overlaps_work_and_keeps_the_same_content` | US5/AC1-4, FR-018/019, Const. VI | `1 not greater than or equal to 2 : parallel capture did not overlap any document load` |

O adaptador conta casos e recusa skips; a trava cobre também
`web_management_fixtures.py` (0 casos).

**Fora do contrato:** logs recolhidos e reanexo após recarregar (US3/AC3) —
`smoke_web_management.py`; consentimento, cancelamento real e o Claude verdadeiro —
quickstart; ganho de tempo — `tests/benchmark_parallel.py`, porque tempo não é
critério determinístico de unittest.

A trava foi regravada em 2026-12-12, antes de qualquer task de execução, para
incorporar as resoluções do Analyze.

## Estado Atual

| Área | Estado |
| --- | --- |
| Execução | Em Execução,62/63 tarefas; revisão UI/UX pedida pelo usuário entregue; T052 integral e aceite pendentes |
| Fundação | Concluída: 12 tasks, 310/315 aprovados (5 contratos pendentes esperados), quatro smokes aprovados; R-012 aberta |
| US1 | Concluída: C1/C2 verdes e 50 testes afetados aprovados |
| US2 | Concluída: C3 e contratos 001/002/005 verdes; 13 testes de biblioteca e 5 web aprovados |
| US3 | Revisada após feedback de excesso de controles/andamento confuso: listas compactas, menus, busca/Mostrar mais, geração recolhida e atividade central; validação local aprovada |
| US4 | Concluída: C5, 11 testes próprios e runtime Chromium; Haiku real válido em 242,782s, custo CLI US$ 0,05187953, cancelamento real preservou versão; SC-007 humano pendente |
| US5 | Concluída; benchmark final A42,4% e B35,2%, cobertura igual e zero falhos; suíte final e13 regressões de paralelismo aprovadas |
| Polish | Revisão:40 testes da área, seis smokes e seis travas verdes; T061–T063 concluídas.355/355 é o gate anterior. T052 integral pendente; servidor real atualizado e QA somente de leitura aprovado |
| Contratos 006 | 5/5 verdes na suíte integrada de 355 testes; C4 emendado por aprovação R-015; trava íntegra |
| Acervo real | Nenhuma exclusão ou recaptura de dados reais |
| Aceite humano | Pendente |

## Riscos e Decisões

- **R-001** (Decisão) Claude isolado por `--restricted`; provado nesta máquina
  (research R-001). Uma versão futura do CLI pode mudar flags: `status()` confere a
  versão e o contrato fixa o comando.
- **R-002** (Decisão) Referência ao vivo coletada pelo app, sem rede para o Claude.
  Ele vê antes e depois das interações seguras que o app executa; não escolhe
  interações por conta própria nem preenche formulários.
- **R-003** (Decisão) Interações da versão do Claude limitadas às do runtime autoral
  (abas, diálogo, dropdown, aviso) mais HTML/CSS nativo. Componente que peça outro
  comportamento fica estático.
- **R-004** (Risco) Conteúdo da captura vai ao Claude (inclusive dados pessoais, ex.
  LinkedIn): consentimento antes do primeiro envio; injeção por página não alcança
  disco nem rede.
- **R-005** (Risco) Servidor encerrado à força pode deixar o `claude` rodando até o
  prazo: `atexit` + prazo; ele só escreve na pasta do job.
- **R-006** (Risco) Recaptura parcial ruim substitui uma boa (escolha do usuário):
  confirmação avisa; sem recuperação.
- **R-007** (Risco) Gerar sobre pasta antiga com nome de domínio sobrescreve
  `design-system.html` manual: `replaces_manual` + confirmação.
- **R-008** (Risco) Lanes partem de `storage_state` (cookies e localStorage), não de
  `sessionStorage` nem de mutações feitas por estados anteriores. Site que dependa
  disso pode divergir do grau 1.
- **R-009** (Risco) Mais carga simultânea na origem (limite de taxa, bloqueio) e na
  máquina (`readiness_limit` por CPU). Grau configurável; 1 volta ao atual.
- **R-010** (Risco) Metas de 40%/20% com base medida, mas o ganho ainda é
  estimativa; se não forem atingidas, reportar os números sem afrouxar cobertura.
- **R-011** (Decisão) Sem token na guarda local, para não quebrar contratos
  travados; processo local malicioso fora do modelo de ameaça.

- **R-012** (Risco observado na Fundação) `smoke_capture_motion.py` falhou uma vez em `offline_change_not_verified` para a primeira captura, enquanto a segunda verificou replay. Repetição isolada aprovou todos os checks. Pendente investigar a instabilidade de replay no gate final; não considerar baseline estável. Logs em `.cache/verification-006/foundation-smoke-motion*.log`; não houve mudança no motor de movimento nesta fase.

- **R-013** (Decisão de execução) Reescrita em processos usa lotes de no máximo `workers`, com HTML derivado temporário no cache e escrita no processo principal. Evita manter todos os HTMLs grandes na memória. Falha do pool/worker volta ao caminho sequencial para preservar também a semântica de erros e diagnóstico. Validação estática integra listas privadas por estado na ordem original; motion permanece sequencial. Provado em três testes novos com processos/Chromium reais.

- **R-014** (Bloqueio de contrato resolvido por R-015) C4 mede GETs simultâneos da origem numa cadeia `/` → `/b`, mas a restauração prevista usa replay local. Evidência real: grau3 com três estados/contextos simultâneos, zero estados falhos e conteúdo idêntico, origem pico1. Fixture adicional com dois filhos independentes alcançou pico2 e conteúdo idêntico. Proposta revisável em `contract-amendment-proposal.md`/`.patch`; exige aprovação explícita antes de editar/regravar contrato. Parada obrigatória do passo 5b, inclusive em modo contínuo.

- **R-015** (Emenda aprovada pelo usuário em 2026-12-12) Resolvido R-014: adicionada `/c` independente à fixture C4 e `max_pages=3`, preservando todas as asserções. Aprovação explícita: “aprovado”. Regravada somente a trava 006, alterando apenas o SHA256 de C4; os quatro arquivos e cinco casos foram preservados. O adaptador de lock recusa sobrescrita mesmo com `--write`: trava anterior arquivada no cache próprio e recriada pelo mesmo verificador, sem alterar o verificador. Retomada em modo contínuo.

- **R-016** (Decisão de execução, T058/T059) Grau efetivo reservado passa ao relatório antes da validação; o validador respeita esse grau reduzido. Reservas são liberadas mesmo se a limpeza de corpos falhar (12 testes verdes, 56,004s). Para sobrepor os modos iniciais, o primeiro job sinaliza a origem final após a resposta de navegação; os demais aguardam essa sinalização antes de abrir contexto. Mantém guarda de origem, prazo único e teto compartilhado. Teste real dos graus1/3 comprovou dois contextos simultâneos, origem conhecida antes do mobile e conteúdo igual (10,867s). O caminho de grau1 não muda.
- **R-017** (Medição intermediária) Benchmark pareado `.cache/parallel-006/20261212T144229.json`: A81,42→49,17s (39,6%, abaixo de40%), B19,74→13,19s (33,2%, acima de20%), mesma cobertura nas três rodadas medidas. Retorno1 devido somente à meta A, preservado. Aquecimento A3 teve76 recursos em vez75; rodadas medidas tiveram75. Não inferir ausência universal de variação. Após sobrepor modos iniciais, medir novamente grau3 e comparar com grau1 do mesmo caminho, mantendo também o registro intermediário.

- **R-018** (Bug bloqueante de T047, tratado nesta execução) Segunda medição `.cache/parallel-006/20261212T145015.json` reprovou cobertura: B3 teve19 recursos em uma rodada e18 nas demais. Seis diagnósticos B não reproduziram; relatório A preservado em `.cache/verification-006/resource-diagnostic-A/report-1.json` provou75 registros,60 únicos,15 imagens com mesmo hash/contexto. Serialização usava `node.cloneNode` no documento ativo: teste Chromium com componente customizado mostrou construtor chamado6 vezes em vez1. Cópia passou a `inert.importNode` em documento sem browsing context; teste verde confirma DOM original intacto, nenhum novo request e nenhum construtor repetido. Não deduplicar por URL nem afrouxar benchmark: repetir benchmark pareado com o pipeline corrigido para ambos os graus. Risco: importação deve preservar Shadow DOM/canvas/CSSOM; regressões afetadas e suíte completa são gates.

- **R-019** (Correção bloqueante de T052) O smoke de download esperava `Capturando página` antes do prefetch paralelo terminar; expirou em10s com a captura ainda ativa. A limpeza do teste tentou remover um lock em uso e gerou WinError32/EPIPE secundários. Espera agora pelo início real do navegador; limpeza aguarda os workers próprios. Lanes voltaram a emitir log numerado de cada estado, preservando observabilidade do caminho sequencial. Repetição isolada passou; falha e repetição preservadas em `final-smoke_download*.log`. Nenhum novo contrato alterado.

- **R-020** (Impedimento operacional de T052) Browser não conectou por bridge nativo indisponível/não confiável; fallback CUA confirmou host indisponível e inventário vazio. Sem navegador interativo, não declarar o cenário manual cumprido. QA automatizado adicional em cópias descartáveis e revisão visual de screenshots passaram, incluindo NeoReader fontes/ícones/modal/toast e Claude1440/390. Não substituem T052 nem aceite SC-007. Servidor próprio encerrado; retomar quando o controle de navegador estiver disponível. Não houve rejeição de aprovação automática. Referências de cinco imagens do NeoReader já apontam para pasta vizinha ausente na origem; limitação do artefato preservada, sem editar o acervo.

- **R-021** (Correção bloqueante da revisão UI/UX) Sondagens concorrentes de inventário usavam a mesma trava exclusiva temporária e podiam se reportar mutuamente como ocupadas, mesmo sem job. Reproduzido por teste concorrente vermelho; sondagens serializadas no mesmo processo,15 testes da biblioteca verdes com leitor real ainda detectado. Em uso indica trava; a atividade central usa estado do job. Não inferir processamento de uma sondagem de disponibilidade.
- **R-022** (Decisão e correção da revisão UI/UX) Operações expõem `job_phase` aditivo e a UI central distingue solicitação/fila/execução/resultado/reconexão, sem percentual inventado. Menus fecham antes de executar callbacks; confirmação retorna foco ao resumo, respeitando Escape. Fechar o menu somente no finally produzia corrida ao reabrir após cancelar; caso adicional e smoke real passaram após correção. Atualizações de outros itens preservam os nós/foco existentes. Conclusão técnica não significa aceite visual.

## Execution Notes

| Data | Fase/Story | Resumo | Pendência Principal |
| --- | --- | --- | --- |
| 2026-12-12 | Fundação (em validação) | Guarda local, travas em arquivo, journal recuperável, settings, operações e abas implementados; 15 novos + 22 existentes verdes | Suíte completa e quatro smokes |

| 2026-12-12 | Fundação concluída | 315 testes (310 verdes, 5 vermelhos esperados), quatro smokes aprovados, travas 001–006 íntegras e render em 390/1440 px | Instabilidade de replay R-012 permanece aberta |

| 2026-12-12 | US1 concluída | Listar, origem, exclusão, recaptura, arquivos e travas CLI/web; C1/C2 e 50 testes afetados verdes | UI na US3; R-012 aberta |

| 2026-12-12 | US2 concluída | Três tipos, versões, vínculos, exclusão conjunta e jobs com travas; C1–C3, contratos 001/002/005 e testes da área verdes | UI na US3; R-012 aberta |

| 2026-12-12 | US3 (em validação) | Acervos, configurações, URL-only e reanexo de operações; novo E2E completo aprovado; ZIP legado e raiz temporária do smoke adicionados | Revalidar quatro smokes antigos após ocultar logs/configurações |

| 2026-12-12 | US3 concluída | Acervos e ações completos, settings persistentes, recarga de operações, cinco smokes e contratos web verdes; dados/configurações reais preservados | Claude e paralelismo pendentes; R-012 aberta |

| 2026-12-12 | US4 (em validação real) | CLI confinado, bundle/live, validação offline, runtime por hash, jobs/consentimento/cancelamento e UI; C5 + 10 testes próprios + runtime Chromium verdes | T038 real em andamento; US5 pendente |

| 2026-12-12 | US4 concluída | Contrato, 11 testes próprios/runtime e Claude real aprovados; inputs localhost, modelo Haiku, 242,782s, custo CLI US$ 0,05187953; cancelamento real preservou saída | SC-007 humano e R-012 pendentes; seguir US5 |

| 2026-12-12 | US5 baseline | T039: 3 rodadas + aquecimento, grau 1: A mediana 78,28s (75,47–79,09), B 19,44s (19,11–19,91); cobertura igual; `.cache/parallel-006/20261212T135601.json` | T040 semântica preservada em validação |

| 2026-12-12 | US5 extração | T040: `npm.cmd test`, 341 testes em 885,741s: 340 verdes, só C4 vermelho esperado (aquisição ainda sequencial); log `.cache/verification-006/us5-open-page-suite.log`. T043/T044: três testes específicos verdes | Implementar e verificar lanes/lotes |

| 2026-12-12 | US5 bloqueada em C4 | Tentativa real demonstrou três estados simultâneos, conteúdo idêntico e origem pico1 por replay; fixture independente demonstrou origem pico2 e conteúdo idêntico. Proposta mínima de fixture preparada sem alterar contrato/trava | Decisão explícita de emenda, skill passo 5b |

| 2026-12-12 | US5 retomada | Emenda C4 aprovada/aplicada, mesma cobertura/asserções; primeiro C4 verde, dez testes de paralelismo verdes, grau padrão 3 e flag CLI | Repetições C4, contratos anteriores e benchmark isolado |

| 2026-12-12 | US5 benchmark/ajuste | C4 três verdes e contratos001/003/004 15/15. Primeiro benchmark A39,6%/B33,2%, cobertura medida igual; T058 concluída; T059 modos iniciais testados com paridade | Benchmark grau3 após ajuste, depois gate integrado e Polish |

| 2026-12-12 | US5 concluída | Benchmark final pareado aprovado: A80,45→46,30s (42,4%), B19,50→12,64s (35,2%), cobertura estável; diagnóstico e correção de clone ativo registrados | Polish/gate integrado final, R-012 e aceite humano |

| 2026-12-12 | Polish: gate técnico aprovado | 355/355, cinco smokes e seis travas íntegros; espera/limpeza do smoke corrigida (R-019),13 regressões de paralelismo verdes; QA extra legado/NeoReader/Claude e screenshots; docs sincronizadas | T052 interativa bloqueada por ambiente (R-020); R-012 e aceite humano pendentes |

| 2026-12-12 | Revisão UI/UX T061–T063 | Feedback do usuário tratado: duas ações por item, seis itens iniciais/busca, geração recolhida, atividade central e correção dos falsos ocupados.40 testes, seis smokes e seis travas verdes; Escape/foco revalidado. Servidor5001 atualizado sem jobs ativos; QA390/1440 com acervo real somente leitura verde | T052 integral, R-012 e aceite visual do usuário;62/63 |

PRÓXIMO: usuário revisar a interface atualizada em127.0.0.1:5001; concluir T052 integral em raiz descartável quando houver controle interativo. Manter62/63 e Em Execução; não declarar aceite/Implementada nem commitar automaticamente.

## Arquivos Principais

- `verification.md`, `tasks.md`, `quickstart.md`, `README.md` e `.planning/backlog.md`
- `website_downloader/static/{activity,library,claude-design,design-system}.js`, `app.css` e templates (revisão UI/UX)
- `website_downloader/library.py`, `operations_log.py` e hooks de fase dos jobs (falso ocupado/estado real)
- `tests/smoke_ui_clarity.py` e cinco smokes existentes; `.cache/verification-006/ui-feedback-gate*.json`, `ui-focus-validation3.json`, `live-ui-review/result.json`, `ui-local-restart.json`
- `contract-amendment-proposal.md` e `.patch` (aplicada com aprovação; só C4/trava006 alterados)

## Cuidados para Retomada

- A Fundação mantém `parallelism=1` na dataclass e no formulário até T045; o padrão 3 só entra depois do motor paralelo funcionar.
- Detector estático Impeccable não resolve `url_for()` no CSS de Jinja; aviso de hierarquia calculado sem CSS não é prova do render. Conferir screenshots reais dos smokes.

- Jobs de geração seguram leitura também em `ds-g-<site_id>` até `on_finish`, além da captura: exclusão é recusada desde o enfileiramento, antes de o worker tomar o mutex do publisher.

- A geração precisa ocultar o resultado anterior antes de aguardar o save de settings: caso contrário um observador pode ler o relatório anterior como se fosse o novo. Corrigido inline na US3.

- Histórico de T040:340/341 verdes antes das lanes, somente C4 vermelho esperado. Esse checkpoint foi superado por R-015 (emenda aprovada/aplicada), benchmark final e355/355 no gate integrado; não usar o resultado antigo como prova atual.

- Gate final automatizado completo e travas001–006 íntegras. Não repetir o Claude pago nem todo o benchmark para retomar apenas a revisão interativa. `manual-review/stop` encerra exclusivamente o servidor descartável próprio; removê-lo antes de reiniciar o helper documentado na verification. A instância de teste foi encerrada e não representa o acervo real.
