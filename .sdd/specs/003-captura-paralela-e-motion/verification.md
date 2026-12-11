# Verificação — captura paralela e movimento

Data: 07/12/2026 (America/Sao_Paulo). Workspace sem Git. Execução contínua autorizada pelo usuário. Aceite humano pendente.

## Escopo entregue

Scheduler com duas vagas por instância web, fila observável sem consumir o prazo de aquisição e liberação em falhas. Browser reaproveitado por captura, com contexto isolado em cada URL/modo. Opções finitas e desempenho por etapa no relatório.

Motion é instrumentado antes de navegar, incluindo `srcdoc` tardio. Histórico por frame/estado/alvo/gatilho, keyframes e tempos nativos; mutações de estilo e canvas/vídeo recebem evidência visual. A cópia offline usa somente runtime autoral e dados normalizados, com controles de reprodução, pausa, reinício e menos movimento. A validação de replay é separada da comparação estática com JS desativado: exige gatilho local e mudança real de propriedades. Não comprova equivalência integral do site original.

## Gates executados

- Cinco contratos003 verdes; contratos e locks001/002 preservados. Três locks conferidos por SHA256.
- Suíte final: **127 testes verdes em 181,795 s**. Complementares de motion: 10 verdes, incluindo preview tardio de seis segundos, sandbox, preload executável removido e scroll descendente/ascendente com estado final verificado. As execuções intermediárias de 125/126 também passaram; a contagem final inclui os novos cenários.
- E2E novo: três abas Chromium reais, pipeline real local; duas execuções sobrepostas, terceira em espera; falha HTTP isolada libera vaga, duas capturas da mesma URL têm destinos distintos. ZIP, isolamento attachment+sandbox e consulta persistente do relatório passaram.
- Replay local reaberto com rede externa bloqueada: CSS de entrada de 100 ms, Web Animations em loop e transição de scroll no frame interno verificados; canvas tem sequência com imagens distintas, sem ser rotulado replay.
- Preview com controles e menos movimento; UI em 1440 px e mobile emulado em 390 px, sem overflow horizontal. Teclado alcança o seletor e abre limites via summary/Enter; foco visível. Inspeção visual dos PNGs realizada. Não é prova de leitor de tela ou dispositivo físico.
- Treze hashes críticos conferidos: NeoStudy, quatro catálogos originais, dois relatórios Aura anteriores, specs/locks e contrato novo continuam iguais.

Evidências finais: `.cache/capture-motion/final-suite.log`, `final-gates.json`, `final-source-hashes.json`; logs intermediários: `full-tests.log`, `phase5-tests.log`, `smoke/result.json`, `smoke/execution.log`, `smoke/*.png`, `preservation.json` e `motion-fixture-report.json`.

## Desempenho

Baseline imutável: fixture SHA256 `1f08ac7144b241a14997c686fb0110ee2aad5497c9a97ddd529652a3b07a2e9a`, uma rodada de aquecimento e três medidas. Mediana motion off: **37,547 s**. Cobertura em todas: 2 páginas, 4 modos, 12 estados capturados, 12 recursos e 12 documentos. Parciais por limite de estados declarado; validação offline aprovada.

Comparação final motion off: **30,531 s**, redução de **18,69%**, com cobertura igual; medidas 30,531 / 30,375 / 30,609 s, após aquecimento de 29,875 s. Rodadas intermediárias mediram 30,250 e 30,078 s; a última medição após otimizar o ciclo/prontidão foi usada, sem escolher a rodada mais favorável. Correções posteriores de shell vazio e frames/replay foram verificadas nos testes; a fixture estática não aciona essas esperas ou efeitos.

Auto final na mesma fixture estática: **30,391 s** (medidas 31,390 / 30,391 / 30,250 s; aquecimento 31,188 s), cobertura igual. Isso não demonstra que auto seja mais rápido que off: a diferença está dentro da variação entre rodadas. Auto nessa fixture não registra efeitos ativos; portanto não mede o custo de gravar uma cena animada. Na fixture de movimento há sequência, outros contextos e validação de efeitos, com custo adicional limitado pelas opções.

Uma primeira medição auto de 36,078 s revelou espera principal redundante. Ela foi removida mantendo prontidão antes de enumerar frames, prontidão dos filhos e espera após rolagem. O resultado anterior está preservado em `benchmark/auto-before-readiness.json`. A restauração de URL raiz compara identidades canônicas, evitando recusar a barra final adicionada pelo navegador.

Arquivos: `benchmark/baseline.json`, `after.json`, `auto.json` e `comparison.json`. Esses números são de fixture local na mesma máquina e não representam promessa para sites públicos. Etapas inclusive contêm subetapas e não devem ser somadas.

## Sites públicos

As duas URLs foram acessadas em desktop, sem crawl, com limite de uma página/dois estados extras/150 segundos cada. Capturas novas em `.cache/capture-motion/public/captures/`; acervo legado preservado. Primeira tentativa encerrou cedo no shell vazio. A correção de hidratação foi comprovada em fixture com preview após seis segundos e nas duas URLs reais.

| URL | Aquisição | Resultado da revisão local |
| --- | --- | --- |
| `https://aura-ai-landing-94.aura.build/` | 48,875 s; principal + srcdoc; 74 observações | 36 efeitos com gatilho/interpolação verificados, 33 evidências sem replay e 5 não verificados. Inclui deslocamento e rotação nativos. |
| `https://verdant-saas-21.aura.build/` | 43,734 s; principal + srcdoc | Uma observação do carregador externo, sem alvo final para validar. Nenhuma animação do conteúdo comprovada nessa janela. |

A revisão foi reconstruída **dos bytes capturados**, em novas pastas `public/reviewed/`, sem repetir aquisição ou substituir as saídas anteriores. `public/reviewed-result.json` aponta os relatórios finais e a captura de aquisição. Cada derivação guarda `provenance/acquired-report.json`, `derived_from_capture_id` e verificação byte a byte de 88/68 arquivos originais. Sequências públicas tiveram imagens idênticas: registram `no_change_verified`, não prova de movimento. A prova temporal com imagens distintas é da fixture controlada de canvas.

Ambos continuam **parciais**: recursos/CSS ausentes, limites de estados e falhas de localização de dois controles do shell na restauração, além de scroll limitado no Aura. Isso não foi ocultado nem promovido a sucesso integral. Observações antigas sem direção de scroll ficaram como evidência, sem inventar seu gatilho; capturas novas registram subida/descida.

O preview público final também foi inspecionado visualmente: `public/aura-reviewed-preview.png`. `public/preview-check.json` confirma os frames locais controláveis e zero scripts originais nos documentos reabertos.

A reabertura revelou sandbox opaco herdado do iframe e preloads de scripts da origem. A cópia derivada agora permite controle apenas dos frames locais sanitizados, remove preloads executáveis e desativa frames/srcdoc e object/embed sem cópia sanitizada. Os scripts originais continuam removidos. A validação separa efeitos locais comprovados de outros recursos bloqueados: o resultado global continua parcial quando há faltas.

## Limitações

- CSS/WAAPI incompatível, efeitos com pseudo-elementos, composição aditiva, timelines especiais, vídeo, canvas/3D e mutações arbitrárias não ganham replay por suposição.
- Sequência por frame não equivale a vídeo integral nem garante cobertura de todos os elementos fora da viewport. Imagens idênticas ou amostra única não comprovam movimento. Limites e falhas mantêm o resultado parcial.
- Propriedades normalizadas são uma lista permitida. Transições locais mantêm o valor final sem reativar handlers/classes originais; o manifesto declara a política de replay. Efeitos históricos que disputam a mesma propriedade são acionados separadamente.  Não se executam scripts/handlers originais, eval ou código vindo do manifesto.
- Diferenças temporais não dispensam pixel diff nem mascaram recursos ausentes. Qualidade parcial e aceite pendente permanecem separados.
- Capacidade é local a uma instância web. Processos CLI separados não compartilham a fila. Cancelar a observação por fechar uma aba não cancela a captura.
- Não houve deploy nem reinício do servidor já aberto pelo usuário. Um processo anterior precisa ser reiniciado pelo usuário para carregar código novo.

## Rastreabilidade de aceite técnico

| Critério | Evidência |
| --- | --- |
| SC-001/003; FR001–005 | Contrato scheduler, testes de fila/orçamento e E2E com três abas/falha/destinos distintos. |
| SC-002; FR006–008 | Benchmark equivalente com baseline preservada; browser/contextos isolados; shell tardio de seis segundos e duas URLs reais. |
| SC-004/005; FR009–017 | Históricos por frame/estado, gatilhos/direção de scroll, CSS/WAAPI/transições, canvas com sequência distinta, limites e falha de artefato testados. |
| SC-006; FR018–021 | Controles offline, menos movimento, sandbox local, bloqueio de rede, classificação parcial, ZIP, persistência de relatório e aceite pendente. |

A prova pública não substitui a fixture: Aura preservou classes nativas específicas; Verdant não comprovou animação no conteúdo. Scripts arbitrários, 3D e timelines não suportadas permanecem fora do replay validado. Capturas anteriores sem direção de rolagem não ganham direção inferida.

## Fechamento

Feature implementada: 29/29 tarefas. Gates técnicos aprovados, documentação e README atualizados. Smokes legados de download/geração passaram; o E2E final da feature passou novamente após os ajustes de replay. Todos os cinco contratos novos pertencem à suíte final127. Três locks íntegros,13 hashes críticos preservados e31 arquivos de fonte estáveis no ciclo de validação final.

O resultado continua sujeito à avaliação e ao aceite humano. Não houve deploy, reinício de instância existente, dispositivo físico ou serviço pago. Se a instância local já estava aberta, reinicie-a para carregar o código atualizado.
