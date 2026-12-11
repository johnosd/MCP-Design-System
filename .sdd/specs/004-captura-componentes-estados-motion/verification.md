# Verificação — captura de componentes, estados e motion

Observação e execução: 10/12/2026, America/Sao_Paulo. Feature004, modo contínuo. Evidência de Chromium real e HTTP local; nenhuma captura pública, publicação externa ou alteração do servidor5001 do usuário foi necessária. Aceite humano pendente.

## Resultado entregue

O motor restaura leituras conhecidas, reidentifica frames/alvos sem depender da ordem, preserva identidades/variantes e relaciona ações, propriedades, estrutura e movimento. A extensão opcional `analysis/components.v1.json` tem versão/hash, mantendo o relatório legado. Há descoberta diversa, coleta conservadora com invalidação, reaproveitamento contextual de recursos e operações locais/novas observações explícitas.

O gerador consome o pacote salvo e produz exemplos animados autorais com controles e referências estáticas, sem scripts do site. SVG strokeDashoffset e pseudo-elementos simples são suportados; timeline contínua, composição incompatível, script/canvas/mídia mantêm evidência e limites. A geração continua manual. Reprocessamento e complementação produzem UUID/proveniência próprios, preservando a fonte e compartilhando as duas vagas web.

## Execução e qualidade são resultados diferentes

O último E2E integrado aprovado está em [result.json](../../../.cache/capture-components/smoke/run-20261210T181428-e1bae06b/result.json), com oito verificações ponta a ponta e hashes da fonte preservados. IDs:

- Captura: `b71d5e94-aa1c-4832-9e16-2c43c86a13c5`.
- Geração: `4d8539a2-18a2-4d8e-be0b-0f2cf46439b9`.
- Reprocessamento: `7fd372d4-f1d8-474c-94ff-21df46a1b5de`.
- Complementação: `efc5e764-2b26-4763-83fb-f58dcc8988e7`.

A captura controlada tem14 contextos,40 instâncias,5 ações capturadas,2 gaps endereçáveis e12 PNGs temporais: seis por modo, respeitando o orçamento por página/modo. O desktop capturou três estados extras; mobile capturou dois e classificou hover como não aplicável. A validação regional tem10 comparações aprovadas e5 pendentes/divergentes.

A geração produziu3.371 tokens,14 exemplos estáticos e8 exemplos de motion com comparação temporal aprovada nos casos nativos controlados. A qualidade global permanece **partial**: há limitações herdadas da captura, cortes do limite de componentes e diferenças estáticas (6 exemplos estáticos aprovados e8 parciais). A necessidade de aceite humano permanece em `acceptance`; a implementação final remove o aviso técnico de verificação temporal pendente quando todos os exemplos passam nessa verificação. Esses resultados não significam fidelidade integral nem aceite automático.

## Testes e regressões

| Comando | Resultado e evidência |
| --- | --- |
| `npm.cmd test` | 178 testes verdes em289,457s; [log](../../../.cache/capture-components/tests-delivery.log). Inclui os20 contratos travados001–004 e a regressão de persistência dos denominadores de cobertura. |
| `$env:PYTHONPATH='tests'; uv run --locked python -m unittest test_component_evidence_contract test_capture_motion_contract test_advanced_motion -v` | 13 verdes após a última correção de menos movimento; [log](../../../.cache/capture-components/polish-contracts-verified.log). |
| `uv run --locked python -m unittest test_ds_motion -v` (com `PYTHONPATH=tests`) | HTTP real com sandbox de pai/filhos, integridade, controles, leitura paralela, publicação e portabilidade aprovados. Nova regressão está incluída na suíte178. |
| `npm.cmd run test:download` | Aprovado: CLI/UI reais, ambos modos, frames/estados, estilos/recursos, ZIP, parcial/erro e reinício do servidor de teste; [log](../../../.cache/capture-components/polish-smoke-download.log). |
| `uv run --locked python tests/smoke_design_system.py` | Todos os checks002 aprovados: geração manual, polling/SSE, CSS/fontes/pseudo, portabilidade, substituição/recuperação e lock entre processos; [log](../../../.cache/capture-components/polish-smoke-ds-final.log). |
| `uv run --locked python tests/smoke_capture_motion.py` | Aprovado com runtime final: duas vagas/terceiro em fila, falha isolada, sobreposição real, ZIP, relatório persistente, replay/teclado/mobile; [log](../../../.cache/capture-components/polish-smoke-motion-verified.log). |
| `uv run --locked python tests/smoke_component_capture.py` | Aprovado com runtime final: UI captura→geração API→controles→exportação HTTP→UI reprocess/complement→CLI real; [log](../../../.cache/capture-components/polish-smoke-component-verified.log). |
| `$env:PYTHONPATH='tests'; uv run --locked python -m unittest test_capture_complete_contract test_design_system_contract test_capture_motion_contract test_component_evidence_contract -v` | 20/20 contratos verdes na conferência final; [log](../../../.cache/capture-components/contracts-delivery.log). |

Build, lint e typecheck não são scripts deste projeto; não aplicáveis. Ambiente registrado em [setup.json](../../../.cache/capture-components/setup.json): Python3.12.12, Playwright1.57.0, Flask3.1.2, Pillow13.0.0, tinycss21.5.1; Chromium da instalação existente. Nenhuma dependência nova.

As primeiras rodadas encontraram e corrigiram falhas do escopo: foco antes da janela causal; cache de corpo sem verificar novamente o digest; checkpoint posterior ausente da publicação; contenção entre leituras de iframes; sandbox ancestral bloqueando o runtime; transição de sessão da UI; e loop reduzido voltando ao primeiro frame. Logs vermelhos foram preservados. Não há falha conhecida sendo classificada como sucesso instável.

A [geração final independente](../../../.cache/capture-components/generation-verified/result.json) reabriu o pacote salvo sem nova coleta, preservou a fonte e confirmou oito exemplos com validação temporal aprovada, referências estáticas com propriedades observadas e remoção do aviso técnico já resolvido. Qualidade global parcial e aceite humano pendente foram preservados. Manifesto dos42 arquivos de produção finais: [source-manifest-delivery.json](../../../.cache/capture-components/source-manifest-delivery.json).

## Contratos e preservação

Os comandos abaixo foram executados com SHA256 íntegro,5/5 casos por feature, sem regravar nenhuma trava:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 001-website-downloader-captura-completa
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 002-design-system-extracao-deterministica
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 003-captura-paralela-e-motion
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 004-captura-componentes-estados-motion
```

A [auditoria por hash](../../../.cache/capture-components/preservation-audit.json) compara47 arquivos registrados antes da execução:24 inalterados e23 fontes de produção alteradas dentro do escopo; zero mudança inesperada. Inclui specs001–004, quatro locks, cinco arquivos de contrato/helper, constitution e dependências. A spec004 permanece com SHA256 `de08c11686480734cb6557b3c6642324291cad22b8f2dd6bab5048fbc8390387`.

Os testes verificam por conteúdo a preservação das fontes, arquivos alheios e saída anterior em erro/interrupção. Os E2Es usam diretórios próprios; o smoke legado limpa somente capturas com identidade exclusiva da execução, após conferir a fronteira. O acervo do usuário não foi alvo de limpeza nem reprocessamento. Não há snapshot criptográfico prévio de todo o acervo; a prova por hash é a dos arquivos listados e fontes dos testes, somada às fronteiras de ownership aplicadas.

## Desempenho

Baseline preservada: [baseline.json](../../../.cache/capture-components/benchmark/004-baseline-20261210T133434/baseline.json), SHA256 `07aa57fc74f89c5f42e7cefda72ae018935da467360cc1475a226698bab3709b`. Fixture `1f08ac7144b241a14997c686fb0110ee2aad5497c9a97ddd529652a3b07a2e9a`. Warmup31,219s; medições32,312/30,016/30,906s; mediana30,906s, amplitude2,296s. Escopo:2 páginas,4 modos,12 estados,12 recursos e12 documentos; motion off.

Comparações preservadas, sem escolher ou apagar rodadas desfavoráveis:

| Rodada | Mediana | Amplitude | Leitura |
| --- | --- | --- | --- |
| Phase7, [after](../../../.cache/capture-components/benchmark/after-20261210T173512-d79c1e8d/after.json) | 29,703s | 1,624s | 3,89% menor; diferença pequena, sem afirmar significância. |
| Polish, [after](../../../.cache/capture-components/benchmark/after-20261210T180639-45e7a027/after.json) | 28,344s | 4,937s | 8,29% menor, com outras verificações de navegador em parte da execução; exige repetição controlada. |
| Repetição sem outros jobs de Chromium desta execução, [after](../../../.cache/capture-components/benchmark/after-20261210T181648-13e7f881/after.json) | 26,813s | 0,609s | 13,24% menor que30,906s; warmup26,140s e medições26,672/26,813/27,281s; mesma cobertura. |
| Código final após persistência dos denominadores, [after](../../../.cache/capture-components/benchmark/after-20261210T182755-26ca43a7/after.json) | 28,234s | 5,079s | 8,65% menor; warmup28,734s e medições32,938/27,859/28,234s; mesma cobertura. |

Todas as rodadas concluídas mantêm a mesma cobertura2/4/12/12/12. O runner tem run-id exclusivo, verifica o hash da fixture e preserva a baseline. A evidência de componentes já está ativa no cenário equivalente; custo de motion no corpus novo é medido separadamente. Tempos inclusivos não são somados como exclusivos. Trata-se de benchmark local, sem percentual universal para sites públicos.

A última rodada é a referência da entrega: **28,234s versus30,906s, redução observada de8,65%**. A amplitude inclui uma execução mais lenta que a baseline; não se afirma significância estatística nem ganho em toda execução. As quatro medianas ficaram abaixo da baseline, com cobertura equivalente. A repetição anterior teve menor dispersão, mas seu melhor percentual não substitui o resultado final.

### Custo incremental dos detalhes temporais

O [corpus novo](../../../.cache/capture-components/benchmark/details-20261210T181947-7f855c6f/details.json) registra os hashes antes/depois dos arquivos de fixture. Foi uma execução exploratória por configuração, não uma comparação estatística nem substituição da baseline. Desktop, três estados extras, janela1,2s, seis PNGs e90s de orçamento, com validação local nas duas configurações. Instâncias, famílias e contextos permanecem equivalentes entre off/auto em cada cenário.

| Cenário | Motion off | Motion auto | Custo observado | Dados adicionais |
| --- | --- | --- | --- | --- |
| Shell/payload/frame | 14,359s | 15,860s | +1,501s e224.857 bytes | 4 efeitos,151 amostras,6 PNGs;8 contextos/20 instâncias/14 famílias. |
| Clique250ms/pseudo/SVG | 13,031s | 14,297s | +1,266s e288.567 bytes | 5 efeitos,129 amostras,6 PNGs;4 contextos/16 instâncias/13 famílias. |
| Frame longo/reveal/canvas | 14,453s | 15,437s | +0,984s e329.270 bytes | 7 efeitos,205 amostras,6 PNGs;6 contextos/13 instâncias/11 famílias. |

Não há recuperação do algoritmo de canvas nem promessa de capturar todas as fases com seis imagens. As sequências e lacunas permanecem no JSON; os custos não foram subtraídos do benchmark estático para produzir um ganho artificial. Os dados do runner anterior ao ajuste final de persistência de denominadores podem ter `coverage=null`; os relatórios de cada execução mantêm os estados e seus status, e a versão final também persiste o agregado e a divisão por página/modo no artefato004, cobertos por regressão própria.

O [experimento de concorrência](../../../.cache/capture-components/benchmark/concurrency-20261210T175345-56e6e977/experiment.json) usa warmup+3 medições e fingerprints equivalentes. Medianas da aquisição:1 job largura1/2 =1,047/1,015s;2 jobs largura1/2 =1,781/1,500s. Exclui restauração, motion, persistência e validação integrais; não comprova ganho integrado. Produção mantém um contexto ativo por captura e duas vagas web compartilhadas. CPU/heap medidos são apenas Python; não foi medido RSS/CPU de Chromium nem I/O de disco por processo.

## Revisão visual e limites de prova

Origem e captura foram inspecionadas em desktop e iPhone13 emulado, incluindo iframe, cards, botão, pseudo e SVG. Estrutura/tipografia se mantêm comparáveis; diferenças de fase no SVG/pseudo são variação temporal identificada. PNGs estão no diretório do E2E aprovado.

Os exemplos exportados foram inspecionados por iframe trazido ao viewport em [visual-20261210-verified](../../../.cache/capture-components/visual-20261210-verified/result.json). Controles legíveis, foco visível, quebra de linha no mobile e traço SVG visível com menos movimento. A referência estática usa propriedades observadas quando disponíveis e informa a natureza no relatório; seu instante não é rebatizado como checkpoint de outra fase. Capturas de uma seção inteira com iframes fora do viewport podem mostrar áreas não compostas pelo Chromium; não foram usadas como prova de conteúdo ausente, e os recortes individuais foram conferidos.

Não há prova de leitor de tela, dispositivo físico, comportamento universal de bibliotecas de animação ou fidelidade completa em sites públicos. Fases/regiões ausentes, correspondências ambíguas, cortes e reconstruções incompatíveis continuam consultáveis. Abrir pacote movido por HTTP local é o modo documentado.

## Critérios de sucesso e evidências

| Critérios | Evidência principal | Limite explícito |
| --- | --- | --- |
| SC-001–002 | `test_capture_restoration`, C1/C2; payload/frame reordenado e zero chamadas de negócio | Ambiguidade vira pendência. |
| SC-003–004 | `test_component_evidence`, C2/C3/C4, pacote do E2E | Família é inferência, não identidade de marca. |
| SC-005–006 | `test_capture_components`, `test_capture_motion`, `test_advanced_motion` | Sequência única/igual não prova movimento; fase não observada não é validada. |
| SC-007–009 | Rodízio de famílias/gatilhos, hover condicional/shadow, estrutura/grid e viewport por documento | Modos não capturados e hover mobile ficam separados. |
| SC-010–011 | HTTP real, controles/teclado, sandbox/hash, pacote movido, reduced-motion e PNGs revisados | Scripts da origem não são recuperados. |
| SC-012–013 | Benchmark equivalente, variantes/Vary/no-store, digest e invalidação de ancestral/CSS/fontes/viewport | Ganho local e custo novo separados. |
| SC-014–015 | `test_component_validation`, referências regionais e comparação temporal própria | Geometria não é redimensionada;10 regiões passaram e5 ficaram pendentes no corpus integrado. |
| SC-016 | Dois runtimes com pseudo/SVG nativos; defs preservados, timeline/canvas classificados | Não generaliza suporte a timelines/composição/script. |
| SC-017–018 | Operações UI/API/CLI e teste da fila2+1, falha/liberação e fonte imutável | Complementação é nova observação explícita; CLI separado não tem admissão distribuída. |
| SC-019–020 | Locks, hashes, regressões, recuperação e E2Es locais | Qualidade parcial e aceite humano permanecem visíveis. |

## Situação da entrega

Implementação concluída:66/66 tarefas e12 fases. Testes, contratos, smokes, medições e revisão visual locais registrados; nenhuma pendência de implementação conhecida. Qualidade parcial de capturas limitadas continua sendo resultado válido e explícito. O aceite visual/final pertence ao usuário. A convergência formal pode ser solicitada com `sdd-converge 004-captura-componentes-estados-motion` após este checkpoint.
