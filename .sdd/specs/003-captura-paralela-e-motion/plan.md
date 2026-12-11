# Implementation Plan: Captura paralela e movimento

## Summary

Evoluir o capturador existente em três entregas: concorrência web limitada e
observável; reaproveitamento do navegador dentro de uma captura; movimento por
frame com reprodução local delimitada e sequência temporal como fallback.
Preservar o pipeline compartilhado, artefatos anteriores e contratos001/002.

## Technical Context

- Python 3.12, Flask, Playwright async/Chromium, BS4, tinycss2 e Pillow existentes.
- Armazenamento local; publicação exclusiva em `sites/`, staging e relatórios em
  `.cache/website-downloader`. Sem Git/branch neste diretório; usar hashes/evidências.
- API atual cria threads por job; UI possui uma sessão por aba. Duas abas já
  funcionaram no ensaio real; a mudança é limite/espera/descoberta/robustez.
- Adaptador chama `asyncio.run` e abre browser por URL/modo; exploração restaura
  página por navegação. Usar um loop e browser pertencentes ao adaptador de uma
  captura, com contexto novo por página/modo. Não compartilhar cookies/DOM entre jobs.
- Os exemplos Aura montam conteúdo em `iframe srcdoc`; o shell externo não é o
  alvo suficiente para prontidão, movimento ou scroll. Há evidência real de CSS e
  Web Animations no Aura AI. Não foi observada animação ativa no Verdant amostrado.
- Testes: unittest, wrappers de contratos SHA256, E2E Chromium local. Sem gate de
  lint/tsc/build existente. Não adicionar serviço ou biblioteca de renderização.

## Decisões Invariantes

1. Capacidade padrão da instância web: dois jobs em execução. Solicitações extras
   aceitas aguardam; fila não gasta o orçamento de aquisição. Não prometer ordem
   FIFO ou coordenação entre processos/CLIs independentes nesta entrega.
2. Manter os estados HTTP `processing|complete|error`. Adicionar fase do job e
   tempos de espera/execução, sem reclassificar parcial como erro ou aceite.
3. Um browser/loop por captura, nunca um browser global com sessões misturadas.
   Cada página/modo recebe contexto isolado. Fechar contextos e browser após falha.
4. Originais e DOM de referência não recebem reconstrução de motion. Alterações
   ficam na cópia derivada e são registradas.
5. Não transportar scripts da origem para fazê-los funcionar offline. A reprodução
   usa runtime local autoral, dados normalizados e propriedades permitidas.
6. Escopo de reprodução: keyframes e tempos observáveis em CSS/Web Animations,
   entrada e estados de scroll/hover/foco reconhecidos. Timelines não equivalentes,
   canvas/3D e código arbitrário recebem sequência temporal com classificação.
7. Padrão `motion_mode=auto`, janela máxima de 3 s, até 6 frames e 16 MiB por
   página/modo; limites efetivos são reduzidos ao saldo disponível. `off` preserva
   caminho sem trabalho temporal. Permitir ajuste finito antes da captura.
8. Validação de configuração: modo auto/off; duração finita positiva até 30 s;
   frames inteiros 2..60; bytes inteiros 1 KiB..256 MiB, sem booleanos numéricos.
   Limite total de tempo antigo continua soberano; não rejeitar timeout curto
   porque a janela padrão é maior, apenas limitar a janela efetiva.
9. Evidência temporal inicial: sequência de PNGs com tempo/gatilho/frame, não
   gravar indiscriminadamente vídeo de toda navegação/exploração. Não declarar
   replay ou editabilidade porque a sequência existe.
10. Metadados adicionais são opcionais e compatíveis com schema1. Iterações
    infinitas viram string `infinite`; JSON público não contém Infinity/NaN.

## Constitution Check

| Princípio | Pré-Design | Pós-Design | Evidência |
| --- | --- | --- | --- |
| I Escopo e decisões explícitos | Passa | Passa | Spec com respostas do usuário; classes de replay e limites delimitados |
| II Preservação | Passa | Passa | Originais intactos; diretórios exclusivos; contratos001 e003C4 |
| III Separação de responsabilidades | Passa | Passa | Scheduler, sessão, observação, persistência e validação separados |
| IV Qualidade verificável | Passa | Passa | Cinco contratos vermelhos, benchmarks/E2E e prova pública separados |
| V Simplicidade e reutilização | Passa | Passa | Stack/pipeline existentes; sem serviço novo ou dependência obrigatória |

## Project Structure

```text
website_downloader/
  app.py                       # admissão, progresso e capacidade
  capture_jobs.py               # novo; limite de execução por instância
  browser_session.py            # novo; vida do browser pertencente ao job
  browser_capture.py           # loop reutilizável, contextos e observação
  browser_scripts.py           # instrumentação de frame/efeitos e serialização
  motion.py                    # novo; normalização e geração de artefatos próprios
  capture.py                   # opções, tipos, persistência e métricas
  offline.py                   # scripts originais removidos; runtime próprio depois
  validation.py                # referência estática e motion em isolamento
  __main__.py                  # flags de motion e diagnóstico
  templates/index.html         # configuração, segunda aba, espera e evidências
tests/
  test_capture_motion_contract.py # cinco casos novos travados
  test_capture_motion.py         # adicionais a implementar
  test_capture_scheduler.py      # adicionais a implementar
  smoke_capture_motion.py        # E2E novo a implementar
  benchmark_capture.py           # benchmark novo a implementar
.sdd/specs/003-captura-paralela-e-motion/
  spec.md, plan.md, tasks.md, research.md, data-model.md
  contracts/capture-api.md, logic/capture-and-motion.md, quickstart.md, handoff.md
```

## Complexity Tracking

Sem violação da constitution. Runtime próprio é necessário para efeitos que
dependiam de scripts removidos. Copiar os scripts originais foi rejeitado por
reintroduzir serviços/ações e não resolver a validação offline. A sequência
temporal limita o escopo e custo de efeitos que não viram replay confiável.

## Estratégia de Testes

### Contratos novos — cinco de cinco, já escritos e travados

`tests/test_capture_motion_contract.py`, comando:

```powershell
uv run --locked python -m unittest discover -s tests -p test_capture_motion_contract.py -v
.planning/scripts/powershell/check-contract-tests.ps1 -Slug 003-captura-paralela-e-motion
```

| Caso | Origem | Vermelho esperado confirmado | Fase |
| --- | --- | --- | --- |
| test_us1_two_slots_queue_and_release_after_failure | US1; FR002–004 | Two capture operations must enter; scheduler ainda stub | 3 |
| test_us2_capture_owned_browser_is_reused_and_closed_once | US2; FR004/007 | NotImplementedError reusable browser session | 4 |
| test_us3_motion_is_classified_and_json_safe_without_original_code | US3; FR009–014 | NotImplementedError motion normalization | 5 |
| test_us3_motion_artifacts_keep_context_and_original_bytes | US3; FR013/015/020 | KeyError motion no relatório | 5 |
| test_us3_motion_limits_reject_nonfinite_and_boolean_values | US3; FR017 | ValueError not raised | 2 |

Log: `.cache/extrator-diagnostico/contract-red.log`. Subtests de valores inválidos
geram várias mensagens, mas o runner/trava contam cinco métodos. Nenhuma falha é
por import/sintaxe. Stubs não estão conectados ao worker. Opções/tipos novos
constituem assinatura provisória; validação e comportamento são tasks.

Após stubs, os testes existentes de opções, API, orçamento e ArtifactStore
passaram. Logs `.cache/extrator-diagnostico/*.baseline.log`. Travas001/002 íntegras.
Não alterar contratos, helpers existentes ou locks para acomodar a implementação.

### Complementares e gates

- Unitários: scheduler com falha, callbacks, vagas e limites; normalização e
  propriedades recusadas; persistência de PNGs; configurações curtas/inválidas.
- Integração Chromium: entradas finitas, loop Web Animations, iframe srcdoc tardio,
  scroll interno, canvas/RAF, comparação de reprodução e menos movimento.
- E2E: duas abas reais, terceira aguardando, falha liberando vaga, logs/resultados,
  consulta/download de evidências e ZIP. Reabertura de cópia sem rede em servidor
  isolado, nunca execução do HTML capturado na origem da interface.
- Benchmark: fixture fixa com duas páginas, ambos os modos e dois estados; três
  rodadas por variante antes/depois, mesma máquina/escopo. Primeira roda aquece
  separadamente; registrar mediana, tempos e cobertura. `motion_mode=off` compara
  overhead equivalente; `auto` mede separadamente o custo adicional de movimento.
  Salvar baseline antes de alterar ciclo de browser; não redefinir a fixture no fim.
- Dois sites públicos: coleta limitada a uma página desktop por URL, sem expansão
  de links, e evidências em pasta nova. Repetir somente se necessário, respeitando
  indisponibilidade/mudança; não usar como gate de suporte universal.

```powershell
uv run --locked python -m unittest discover -s tests -v
uv run --locked python tests/smoke_download.py
uv run --locked python tests/smoke_capture_motion.py
uv run --locked python tests/benchmark_capture.py
.planning/scripts/powershell/check-contract-tests.ps1 -Slug 001-website-downloader-captura-completa
.planning/scripts/powershell/check-contract-tests.ps1 -Slug 002-design-system-extracao-deterministica
.planning/scripts/powershell/check-contract-tests.ps1 -Slug 003-captura-paralela-e-motion
```

Os scripts foram implementados e seus resultados estão em verification.md. A baseline foi preservada. Ausência de ganho em uma futura medição equivalente deve ser registrada como pendência real.

## Estado Atual

| Área | Estado |
| --- | --- |
| Execução | Contínua, autorizada pelo usuário com “siga em modo continuo” |
| Progresso | 29/29 tarefas; Phase 6 concluída |
| Próximo | Implementação concluída; avaliação visual e aceite humano pendentes |

## Riscos e Decisões

- R-001: Concurrency limitada não implica acelerar cada site; medir overhead e
  contenda sem multiplicar browsers por URL/modo desnecessariamente.
- R-002: Loop Playwright não pode atravessar threads/event loops; Runner e browser
  são propriedade do adaptador, que deve fechar também em uso direto dos testes.
- R-003: Amostrar apenas depois da estabilidade perde entradas; instrumentar antes
  da navegação e tratar frames criados durante a hidratação.
- R-004: Recriação de efeito não prova equivalência; candidatos só ganham marca de
  reprodução validada após observação offline. Incompatíveis ficam evidência apenas.
- R-005: Scripts de replay e JSON devem ter conteúdo controlado, sem eval, código
  recebido, chamadas de negócio ou dependências externas.
- R-006: Animações causam diferenças temporais no pixel diff. Não mascarar perdas
  estáticas nem declarar complete/aceite só porque motion foi observado.

## Execution Notes

### Phase 1 — iniciada em 07/12/2026

- Gate execute e lock003 passaram; locks001/002 conferidos no planejamento.
- `tests/benchmark_capture.py --variant baseline` concluído: aquecimento 39,032 s;
  medidas 38,453 / 37,547 / 37,453 s; mediana 37,547 s. Fixture fixa, motion off,
  2 páginas/4 contextos de modo/12 estados capturados/12 recursos/12 documentos em
  todas as rodadas. Não há ganho mensurado ainda.
- As capturas da baseline são parciais por state_limit, como previsto pelo limite
  de dois estados extras; validação offline passou. Não foram rotuladas completas.
- T002: `.cache/capture-motion/baseline.json` guarda versões, 13 hashes críticos
  e inventário de diretórios; 31 arquivos de código foram copiados e identificados
  em source-before. Não afirma hash de todos os assets do acervo.
- Testes anteriores executados após assinaturas: opções2, API2, orçamento3 e
  ArtifactStore3, todos verdes. Logs `.cache/extrator-diagnostico/*.baseline.log`.
- Contratos003 continuam cinco cenários vermelhos esperados, sem import/sintaxe;
  nenhum comportamento novo do motor foi integrado ainda.

| Data | Fase/Story | Resumo | Pendência Principal |
| --- | --- | --- | --- |
| 2026-12-07 | Phase 2 | Limites e diagnóstico implementados; 10 verificações direcionadas verdes | Phase3 — concorrência controlada |
| 2026-12-07 | Phase 3 | Duas vagas e isolamento; contrato e 8 testes de regressão verdes | Phase4 — browser reutilizável e benchmark |
| 2026-12-07 | Phase 4 | Browser único e contextos isolados; ganho local equivalente de 19,43% | Phase 5 — observação, replay e evidências temporais |
| 2026-12-07 | Phase 5 | Replay por dados, gatilhos/interpolação verificados e fallback temporal; cinco contratos verdes | Phase 6 — benchmark final, sites públicos e documentação |
| 2026-12-07 | Phase 6 | 127 testes, três smokes, três locks, ganho equivalente e prova pública parcial documentados | Implementação concluída; avaliação visual e aceite humano pendentes |

PRÓXIMO: Implementação concluída; avaliação visual e aceite humano pendentes

## Arquivos Principais

`tests/benchmark_capture.py`, `tests/test_capture_motion_contract.py`,
`website_downloader/capture.py`, módulos capture_jobs/browser_session/motion implementados.

## Cuidados para Retomada

Benchmark encerrado; resultado em `.cache/capture-motion/benchmark/baseline.json`.
Preservar a medição inicial; não usar o tempo da
sondagem de duas capturas como substituto. Se a sessão for interrompida, verificar
o processo por command line antes de encerrar qualquer PID. Modo contínuo autorizado pelo usuário em 07/12/2026; não repetir a pergunta entre fases.
