# Extrator — desempenho, concorrência e movimento

Data: 07/12/2026 · America/Sao_Paulo. Investigação e especificação; nenhuma
otimização do motor foi implementada nesta entrega.

## Pedido e decisões

O usuário pediu maior velocidade, duas extrações ao mesmo tempo em duas páginas
e melhor preservação de animações avançadas. Escolheu reproduzir offline quando
possível e guardar evidências do que não puder ser reproduzido. Forneceu:

- [Aura AI](https://aura-ai-landing-94.aura.build/).
- [Verdant](https://verdant-saas-21.aura.build/).

Escopo registrado em [spec003](../.sdd/specs/003-captura-paralela-e-motion/spec.md).
As decisões anteriores de referência visual continuam válidas fora do novo
escopo de movimento. Não se promete clonar serviços e scripts arbitrários.

## Concorrência: o que já funciona

`app.py` cria uma thread para cada chamada a `/start-download`; os resultados e
as filas de logs são identificados por sessão. O Flask local é iniciado com
atendimento concorrente. A interface guarda um trabalho por aba e desabilita o
formulário dessa aba, não o formulário de todas as abas.

Isso foi exercitado antes de propor implementação:

1. Duas solicitações API, adaptador Chromium e pipeline reais em sites sintéticos
   locais: ambas observadas em processamento, IDs e destinos distintos, 7,016 s
   de duração total da rodada. As páginas continham CSS animado e canvas dinâmico;
   a validação ficou parcial, coerente com diferenças visuais.
2. Duas abas Chromium reais da interface, cada uma iniciando sua própria extração:
   ambas ocupadas ao mesmo tempo, duas sessões, logs isolados e caminhos separados.
   A fixture dessa rodada tinha latência controlada de 400 ms para tornar a
   sobreposição observável. As duas capturas simples terminaram completas.

Evidências: [API e movimento básico](../.cache/extrator-diagnostico/result.json),
[duas abas](../.cache/extrator-diagnostico/ui-result.json), scripts `probe.py` e
`ui_probe.py`, imagens `ui-tab-1.png`/`ui-tab-2.png` na mesma pasta. Foram usados
servidores efêmeros e saídas somente em `.cache/extrator-diagnostico/`; servidores
e browsers foram encerrados. A instância e o acervo reais não foram reiniciados.

Essa prova não mede melhora de velocidade, capacidade sob carga ou todos os
sites. O ponto novo é tornar a concorrência limitada, observável e robusta, além
de expor na interface como abrir outra extração. Hoje não há limite global
explícito de trabalhos ativos; simplesmente adicionar mais threads pode piorar
CPU/memória e o tempo das capturas.

## Custo evitável encontrado no código

- `BrowserCaptureAdapter.capture()` inicia um novo ciclo assíncrono e `_capture()`
  abre Chromium para cada URL/modo. A exploração interna de estados reutiliza o
  contexto daquela página, mas a próxima página/modo abre outro navegador.
- Cada estado adicional navega novamente à URL para restaurar o estado inicial,
  aguarda prontidão antes e depois da ação, e passa por coleta de documentos que
  também espera prontidão. Isso evita contaminação entre estados, mas repete
  trabalho. A otimização deve preservar a restauração e o orçamento.
- Prontidão faz até 30 consultas com intervalo de 150 ms; exige estabilidade de
  texto/estrutura, fontes e imagens. A hipótese de demora deve ser medida por
  etapa, sem substituir sinais por uma espera fixa menor.
- Cada estado inclui DOM, serialização visual, screenshot e estilos de até 2.000
  elementos por frame, além da validação offline posterior. Reduzir esse escopo
  silenciosamente não é melhoria de desempenho equivalente.

Não foi atribuído percentual prometido de redução. O planejamento deve fixar um
benchmark equivalente e comparar mediana, condições e integridade antes/depois.
Captura temporal nova terá custo próprio, separado da redução de overhead.

## Por que movimento se perde

`offline.py` remove scripts e handlers do site. `browser_scripts.SERIALIZE`
substitui canvas por imagem, quando viável. A validação offline usa JavaScript
desabilitado. Isso é coerente com a captura visual da feature001 e protege a
separação entre referência e aplicativo, mas não reproduz automaticamente efeitos
iniciados por código, entrada em viewport ou desenho contínuo.

A fixture controlada confirmou que o CSS com `@keyframes` permanece, enquanto o
script com `requestAnimationFrame` desaparece e o canvas vira imagem. Guardar CSS
é diferente de guardar os gatilhos, a sequência temporal e a animação efetiva.

### Observações nos exemplos públicos

As duas URLs responderam HTTP 200. Primeiro mostraram um loader; uma amostra
precoce enxergava apenas esse spinner. Depois do carregamento, o conteúdo real
apareceu em `iframe srcdoc`, com texto, estilos, scripts e rolagem independentes.
No documento externo, o texto observado era essencialmente “Made in Aura” e o
viewport tinha 900 px de altura; isso não descrevia a página interna completa.

- **Aura AI:** documento interno com cerca de 11.076 px de altura no viewport
  desktop observado. Foram registrados `CSSAnimation`, `CSSTransition` e objetos
  `Animation` criados em runtime, incluindo translações de faixas em loop e rotação.
  Scripts do frame usam `IntersectionObserver`, `requestAnimationFrame` e APIs de
  animação. Os registros foram limitados a 50 objetos por amostra, sem pretensão
  de inventariar todos os efeitos. Não foi observado canvas ou vídeo no recorte.
- **Verdant:** documento interno com cerca de 3.362 px de altura. Não havia objetos
  de animação ativos nos instantes inicial/rolado amostrados, nem canvas/vídeo.
  Presença de um runtime de animação no HTML não comprova que um efeito esteja
  sendo executado. Não se atribuiu a ele o mesmo comportamento do Aura AI.

HTML recebido, HTML renderizado por documento, screenshots e observações foram
salvos em [examples](../.cache/extrator-diagnostico/examples/). A coleta foi de
diagnóstico, sem publicar uma nova captura em `sites/` nem acionar formulários.
Uma consulta textual inicial ao Verdant falhou; o acesso pelo Chromium funcionou.
O helper foi corrigido durante a coleta para esperar conteúdo e inspecionar
frames; uma tentativa intermediária tinha regex inválida e não foi tratada como
falha do site. Os JSONs finais correspondem ao helper corrigido.

Há capturas anteriores em `sites/aura.build_templates_ai_agents_saas_16-both`
e `sites/aura.build_templates_verdant_saas_21-both`, mas suas origens são páginas
de catálogo `www.aura.build/templates/...`, não as URLs de preview fornecidas.
Não foram tratadas como prova de captura direta desses dois links nem substituídas.

## Evolução especificada

1. **Concorrência controlada:** duas capturas sobrepostas, capacidade explícita,
   espera visível acima da capacidade, orçamento de coleta contado fora da fila,
   isolamento, liberação após falha e acesso claro por abas.
2. **Velocidade sem perda de escopo:** reduzir recriação e trabalho redundante,
   instrumentar etapas e comprovar ganho em capturas equivalentes.
3. **Movimento:** observar no documento/frame correto, registrar entrada/gatilho,
   preservar efeitos suportados localmente e guardar evidência temporal dos
   restantes. Separar declaração, observação, reprodução validada e imagem/vídeo.
4. **Validação e exportação:** conferir o resultado sem rede, respeitar menos
   movimento e limites, manter contexto/proveniência e incluir os novos artefatos
   no relatório e ZIP sem quebrar capturas anteriores.

A spec e o [plano técnico](../.sdd/specs/003-captura-paralela-e-motion/plan.md)
estão concluídos, com [29 tarefas](../.sdd/specs/003-captura-paralela-e-motion/tasks.md)
e cinco contratos novos travados. Os contratos estão vermelhos pelos motivos
esperados: faltam scheduler/sessão/bundle, persistência motion e validação dos
limites. Foram criadas apenas assinaturas provisórias não integradas ao worker e
campos opcionais de dados; isso não implementa as melhorias. Os testes anteriores
da área de opções, API, orçamento e ArtifactStore passaram após essas assinaturas;
as travas001/002 foram preservadas.

Setup foi concluído (3/29 tarefas). O benchmark fixo executou aquecimento e três
rodadas medidas: 38,453 / 37,547 / 37,453 s, com mediana **37,547 s**, sempre com
duas páginas, quatro contextos desktop/mobile e doze estados capturados. As
capturas são parciais por limite de estados, com validação offline aprovada.
[Baseline](../.cache/capture-motion/benchmark/baseline.json). Há ainda inventário,
hashes críticos e cópias de 31 arquivos de código em `.cache/capture-motion/`.

Implementação e benchmark comparativo posterior continuam pendentes; nenhuma
redução de tempo foi alegada. A próxima fase é Foundational; o modo contínuo ou
revisão por fase está aguardando escolha do usuário. As provas acima demonstram
o estado atual e os casos observados, não a entrega das melhorias.
