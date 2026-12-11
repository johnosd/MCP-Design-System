# Tasks: Captura paralela e movimento

## Path Conventions

Código em `website_downloader/`; unittest e scripts Chromium em `tests/`; evidências
em `.cache/capture-motion/`. Especificação/plano/contratos nesta pasta. Acervo,
HTML NeoStudy/NeoReader, contratos e locks001/002 não são alvos de edição.
Testes novos travados em `tests/test_capture_motion_contract.py`; não reescrever.

## Phase 1 - Setup e baseline

### Goal

Fixar medição equivalente antes de otimizar o motor.

### Contrato da fase

Sem contrato novo verde nesta fase. Conferir lock003 e registrar cinco casos
vermelhos pelos motivos do plan, mantendo as travas001/002.

### Implementation

- [X] T001 Criar `tests/benchmark_capture.py` com fixture local de duas páginas,
  ambos os modos, dois estados e três rodadas medidas, separando aquecimento e
  motion off/auto; salvar baseline antes da mudança de browser. (SC-002)
- [X] T002 Registrar versões, hashes de fontes/contratos e arquivos críticos do
  acervo em `.cache/capture-motion/baseline.json`; conferir scripts e orçamentos.

### Tests

- [X] T003 Executar benchmark baseline e testes atuais da área, salvando logs em
  `.cache/capture-motion/`; não interpretar contratos003 vermelhos como regressão.

### Critério de Conclusão

Baseline repetível com escopo/cobertura fixos; travas íntegras e nenhuma alteração
de captura existente. Sem alegação de ganho antes do comparativo.

### Registro da Fase

Status: Concluída — Setup, 3/3 tasks.
Feito: fixture/benchmark fixos, uma rodada de aquecimento e três medidas;
mediana 37,547 s, cobertura igual em todas: 2 páginas, 4 modos, 12 estados,
12 recursos salvos e 12 documentos. Versões, 13 hashes críticos e cópias/hashes
de 31 arquivos de código preservados em .cache/capture-motion/.
Contrato: lock003 íntegro; cinco cenários ainda vermelhos pelos motivos esperados
do planejamento. Nenhum contrato foi editado.
Testes executados: benchmark_capture.py --variant baseline; opções2/API2/
orçamento3/ArtifactStore3 verdes após assinaturas; locks001/002/003 conferidos.
Pendências: implementação não iniciada; capturas do benchmark são parciais,
com limites/validação preservados nos relatórios, não declaradas perfeitas.
Modo de execução entre fases aguarda escolha do usuário; pausa padrão após Setup.

## Phase 2 - Foundational: opções, dados e observabilidade

### Goal

Definir limites finitos e diagnósticos comuns sem quebrar dados antigos.

### Contrato da fase

`test_us3_motion_limits_reject_nonfinite_and_boolean_values`, verde com:
`uv run --locked python -m unittest discover -s tests -p test_capture_motion_contract.py -k limits -v`.

### Implementation

- [X] T004 Validar opções novas em `website_downloader/capture.py` e expor flags
  em `website_downloader/__main__.py`; limites conforme plan. → contrato: limits
- [X] T005 Instrumentar etapas e limites efetivos em `capture.py`/`browser_capture.py`,
  mantendo relógio/orçamento e formato anterior; registrar `performance`.
- [X] T006 Definir a configuração/explicação de motion em
  `website_downloader/templates/index.html`, mantendo labels, foco e acesso mobile.

### Tests

- [X] T007 Adicionar testes complementares de opções/compatibilidade em
  `tests/test_capture_motion.py`, inclusive saldo curto e modo off.

### Critério de Conclusão

Contrato limits verde e lock003 íntegro; UI/CLI usam a mesma configuração e os
defaults anteriores de página/modo/tempo não são reduzidos.

### Registro da Fase

Status: Concluída.
Feito: opções finitas compartilhadas, flags CLI, configuração acessível e medições por etapa.
Contrato: limits 1/1 verde; trava003 íntegra.
Testes executados: contrato limits, complementares2, opções2, API2 e orçamento3, todos verdes; logs phase2 em .cache/capture-motion/.
Pendências: coleta/replay ainda pertencem à Phase5; nenhuma nova alegação de suporte.

## Phase 3 - US1: duas capturas e fila controlada

### Goal

Conter sobrecarga mantendo duas capturas independentes em execução.

### Contrato da fase

`test_us1_two_slots_queue_and_release_after_failure`:
`uv run --locked python -m unittest discover -s tests -p test_capture_motion_contract.py -k us1 -v`.

### Implementation

- [X] T008 Implementar `CaptureScheduler` em `website_downloader/capture_jobs.py`,
  callback/contadores e liberação em finally. → contrato: us1_two_slots
- [X] T009 Integrar scheduler e fases/tempos em `website_downloader/app.py`,
  começando coleta após vaga, preservando statuses/SSE/isolamento. → contrato: us1_two_slots
- [X] T010 Exibir espera/execução/capacidade e nova extração por aba em
  `website_downloader/templates/index.html`, sem desligar a segunda aba.

### Tests

- [X] T011 Escrever `tests/test_capture_scheduler.py` para terceira captura,
  callbacks com falha, orçamento fora da fila e uma falha sem encerrar outra.

### Critério de Conclusão

Contrato us1 verde, lock íntegro, testes da API existentes preservados; duas vagas
reais e espera observável sem resultado sobrescrito ou vaga vazada.

### Registro da Fase

Status: Concluída.
Feito: scheduler com duas vagas, espera sem consumir coleta, fases/tempos isolados e atalho para nova aba.
Contrato: us1 1/1 verde; trava003 íntegra.
Testes executados: scheduler3, progresso3 e API2 verdes; callback com falha e fila verificados. Logs phase3 em .cache/capture-motion/.
Pendências: um log de espera foi restringido a espera real após detectar regressão de ordem no teste legado de progresso; corrigido sem editar o teste.

## Phase 4 - US2: ciclo de browser e redução de overhead

### Goal

Reutilizar recursos caros dentro da mesma captura e comprovar ganho equivalente.

### Contrato da fase

`test_us2_capture_owned_browser_is_reused_and_closed_once`:
`uv run --locked python -m unittest discover -s tests -p test_capture_motion_contract.py -k us2 -v`.

### Implementation

- [X] T012 Implementar `BrowserSession` em `website_downloader/browser_session.py`
  com inicialização única/cancelamento/fechamento. → contrato: us2_capture_owned
- [X] T013 Integrar Runner/sessão ao `browser_capture.py`: contexto por URL/modo,
  fechamento em uso direto/context manager, sem cruzar threads. → contrato: us2_capture_owned
- [X] T014 Reduzir prontidão/coleta redundantes somente onde a restauração e a
  descoberta de frames continuarem verificadas; manter limites em `browser_capture.py`.

### Tests

- [X] T015 Acrescentar testes Chromium de vida de contexto/frames tardios e
  encerramento em `tests/test_capture_motion.py`; comparar benchmark à baseline.

### Critério de Conclusão

Contrato us2 verde, restauração/recursos/orçamentos preservados e mediana off
menor no benchmark equivalente. Sem ganho mensurado, registrar pendência SC-002.

### Registro da Fase

Status: Concluída.
Feito: um browser por captura, contextos isolados por URL/modo, fechamento idempotente e prontidão redundante removida.
Contrato: us2 verde; nenhuma alteração de contrato.
Testes executados: ownership2, opções2, browser4 e contrato us2 verdes. Benchmark off: mediana 30,250 s versus 37,547 s (19,43% menor), três medidas após aquecimento, cobertura idêntica 2 páginas/4 modos/12 estados/12 recursos/12 documentos.
Pendências: ganho demonstrado na fixture local; não é promessa de velocidade em sites públicos. Movimento permanece Phase5.

## Phase 5 - US3: observar, preservar e rever movimento

### Goal

Reproduzir classes suportadas offline e guardar sequência contextual dos demais.

### Contrato da fase

`test_us3_motion_is_classified_and_json_safe_without_original_code` e
`test_us3_motion_artifacts_keep_context_and_original_bytes`:
`uv run --locked python -m unittest discover -s tests -p test_capture_motion_contract.py -k us3 -v`.
Inclui o contrato limits já verde. Seguir `logic/capture-and-motion.md`.

### Implementation

- [X] T016 Instrumentar observações antecipadas, alvos e histórico limitado em
  `browser_scripts.py`, preservando scripts/DOM originais. → contrato: motion_is_classified
- [X] T017 Coletar por frame/srcdoc, entrada, scroll/hover/foco e sequência temporal
  com limites em `browser_capture.py`; não confundir shell com conteúdo útil.
- [X] T018 Implementar normalização/lista permitida em `motion.py`, classificando
  candidatos/evidência e JSON estrito. → contrato: motion_is_classified
- [X] T019 Persistir manifesto/PNGs/contexto em `capture.py`/`motion.py`, sem alterar
  originais; atualizar issues/pending. → contrato: motion_artifacts_keep_context
- [X] T020 Gerar preview/runtime autoral local em `motion.py` e ligá-lo à cópia
  derivada após `offline.py`, com play/pause/replay/menos movimento; sem scripts originais.
- [X] T021 Validar replay em contexto separado e rede bloqueada em `validation.py`,
  diferenciando candidato, reprodução, sequência e lacuna por efeito.
- [X] T022 Expor resumo e artefatos novos em `templates/index.html`/`app.py` e ZIP,
  mantendo attachment e isolamento de HTML na origem da ferramenta.

### Tests

- [X] T023 Cobrir CSS finito, WAAPI em loop, iframe tardio, scroll próprio e
  canvas/RAF em `tests/test_capture_motion.py`, incluindo conteúdo visível com menos movimento.
- [X] T024 Cobrir JSON/paths/limites de bytes e falha parcial de artefatos no mesmo
  arquivo; manter provas de aquisição, reprodução e fallback separadas.

### Critério de Conclusão

Três contratos us3 verdes e lock íntegro; casos Chromium mostram mudança offline
real ou sequência válida com contexto. Nenhuma imagem estática vira replay
comprovado. Original e código da origem continuam preservados/separados.

### Registro da Fase

Status: Concluída.
Feito: instrumentação antecipada, histórico limitado, associação por frame/estado/gatilho, normalização estrita, sequência limitada, replay autoral e preview controlável; original preservado.
Contrato: cinco contratos003 verdes; lock íntegro.
Testes executados: complementares8 verdes (incluindo Chromium, canvas com imagens distintas, CSS curto, loop WAAPI, srcdoc tardio, scroll interno, rede bloqueada, menos movimento e falha de disco); suíte125 verde. Smoke de três abas, falha isolada, ZIP e replay aprovado.
Pendências: equivalência universal não é declarada. Canvas/script/timelines incompatíveis permanecem evidência; validação distingue candidatos, verificados e lacunas. Prova pública e benchmark final seguem na Phase6.

## Phase 6 - Polish e entrega

### Goal

Conferir integração completa, exportação e prova do resultado no escopo declarado.

### Contrato da fase

Cinco contratos003 verdes; locks001/002/003 íntegros pelos comandos do plan.

### Implementation

- [X] T025 Criar `tests/smoke_capture_motion.py` para duas abas, terceira em fila,
  falha isolada, replay sem rede, sequência temporal e ZIP com paths relativos.
- [X] T026 Executar benchmark final e regressões/contratos/smokes dos fluxos antigos
  e novo, registrando limites e resultados em `.cache/capture-motion/`.
- [X] T027 Conferir as duas URLs Aura em captura limitada desktop quando acessíveis,
  preservando o acervo; registrar efeitos realmente observados e não testados.
- [X] T028 Revisar UI desktop/mobile/teclado e movimento reduzido com evidência
  visual, sem ampliar para redesenho da ferramenta.
- [X] T029 Atualizar `README.md`, `verification.md` desta feature e backlog; conferir
  hashes/recursos/proveniência, relatório após sessão e ZIP portátil.

### Tests

Nenhuma nova definição de aceite aqui. Executar os gates e o quickstart; teste
que falha isoladamente ou em suíte permanece pendência, sem afrouxar contratos.

### Critério de Conclusão

Cinco contratos verdes, três locks íntegros, suíte e smokes aplicáveis verdes,
ganho medido equivalente, replay/fallback demonstrados e limitações explícitas.
Aceite humano continua distinto desses gates.

### Registro da Fase

Status: Concluída.
Feito: E2E de três abas, falha isolada, fila, ZIP e consulta persistente; revisão desktop/mobile/teclado e movimento reduzido; provas públicas separadas e documentação publicada localmente.
Contrato: cinco contratos003 verdes na suíte; locks001/002/003 íntegros por SHA256. Nenhum contrato foi regravado.
Testes executados: suíte final127/127 em181,795s; complementares10; smokes de download legado, geração e três abas aprovados. Benchmark equivalente off:30,531s vs37,547s (-18,69%); auto estático:30,391s, mesma cobertura, sem alegar que auto seja mais rápido. Treze hashes críticos intactos e31 arquivos de código estáveis durante a validação final.
Pendências: aceite humano. Provas públicas permanecem parciais por recursos/estados/limites; Aura36 efeitos declarativos verificados em derivação local,33 evidências,5 não verificados; Verdant sem animação do conteúdo comprovada na janela. Sem replay universal, deploy ou reinício do servidor do usuário.

## Checklist de Release

- [X] Setup/baseline e preservação conferidos.
- [X] Opções/dados/observabilidade concluídos.
- [X] US1 concorrência e espera concluídas.
- [X] US2 ganho equivalente mensurado e ciclo de browser concluídos.
- [X] US3 movimento/contexto/replay/fallback concluídos.
- [X] Polish, logs e documentação atualizados.
- [X] Contratos verdes e locks001/002/003 íntegros.
- [X] Suíte, E2E local e benchmark executados sem lacunas ocultas.
- [X] Prova pública separada de fixture/aceite; acervo anterior preservado.

## Rastreabilidade

FR-001..005 e SC-001/003: T008–011/T025. FR-006..008 e SC-002/005:
T001–007/T012–015/T017/T026. FR-009..016 e SC-004/005: T016–024.
FR-017..021 e SC-006: T004–007/T017–029. Todos os cenários P1 têm contrato e
prova Chromium complementar; desempenho usa benchmark, sem threshold temporal
frágil em unitário.
