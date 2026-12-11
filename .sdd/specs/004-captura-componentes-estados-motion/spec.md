# Feature Specification: Captura orientada a componentes, estados e movimento para design systems

**Feature Branch:** `004-captura-componentes-estados-motion`  
**Created:** 2026-12-10  
**Status:** Especificada — planejamento, implementação e aceite final pendentes  
**Source:** `.docs/roadmap-2026-12-10.md`, oportunidades O01–O10  
**Acceptance Owner:** Usuário solicitante  
**Workspace:** `J:\MCP Design System`; sem repositório Git na especificação; o identificador acima é o slug da feature, não uma branch criada.

## Context

O usuário quer ampliar os detalhes e a velocidade da captura de sites, tendo como objetivo final gerar design systems com elementos, botões, estrutura, estados e animações reutilizáveis. Após receber o diagnóstico de 10/12/2026, solicitou usar `sdd-specify` para atuar no maior número possível de itens. Esta feature abrange as dez oportunidades em entregas graduais, sem limitar o trabalho às correções de uma referência específica.

A captura existente preserva originais, documentos renderizados, estados, estilos, recursos e dados de movimento. O diagnóstico demonstrou, em cenário controlado, falha de restauração de frame carregado por requisição, descoberta incompleta de hover, prioridade inadequada de candidatos e classificação de animação de clique como foco. Também apontou que o gerador ainda aproveita principalmente estados estáticos e declarações CSS de movimento, sem associar integralmente os dados observados aos componentes.

O ganho buscado combina três resultados: recuperar evidência útil hoje perdida, reduzir trabalho repetido com cobertura equivalente e entregar essa evidência ao gerador. A velocidade não pode melhorar apenas porque estados foram ignorados ou falharam mais cedo. As provas e métricas anteriores são ponto de partida, não validação desta feature.

## Scope

### Included

- Restauração de páginas, frames e alvos necessários à exploração segura de estados, incluindo conteúdo dependente de carregamento tardio.
- Identificação rastreável de instâncias, famílias de componentes, contextos e relações entre disparadores, estados, alvos animados, estrutura e dependências.
- Descoberta e seleção de estados por diversidade e informação obtida, abrangendo controles, cards, wrappers relevantes, regras condicionais e componentes abertos acessíveis.
- Observação temporal ligada às interações e à rolagem, com início, fases intermediárias e repouso quando observáveis; classificação explícita do que não foi obtido.
- Aproveitamento dos dados de movimento pelo gerador: exemplos animados com controles, estados estáticos lado a lado e evidências identificadas para efeitos incompatíveis, conforme escolha do usuário.
- Estrutura, composição, estilos e diferenças responsivas relacionados aos componentes, sem inventar o design system oficial da referência.
- Redução de recursos, processamento, gravações, coleta de estilos e esperas redundantes, com medição equivalente antes/depois.
- Validação por componente, região, frame, estado e fase temporal, preservando a distinção entre fidelidade estática e temporal.
- Movimento nativo mais rico, SVG/pseudo-elementos e dados de timelines; movimento arbitrário por script/canvas/mídia com evidência contextual quando não houver reprodução suportada.
- Reprocessamento local e complementação solicitada de lacunas com proveniência; controle do trabalho concorrente e medição de eventual paralelismo interno, sem ampliar a capacidade externa existente por padrão.
- UI, API, CLI, relatórios, exportação e consulta persistente coerentes nos pontos em que cada operação já é oferecida; a geração continua independente da captura.
- Compatibilidade de leitura com capturas antigas, preservação dos acervos e de um único design system ativo por identidade de site.

### Out of Scope

- Reconstruir backend, autenticação, pagamentos, formulários operacionais ou a lógica arbitrária do aplicativo original.
- Executar scripts capturados indiscriminadamente, contornar bloqueios, acessar conteúdo restrito ou exigir serviços pagos/credenciais/LLM.
- Inventar variantes, estados, layouts, nomes de marca ou movimentos não sustentados pelas evidências.
- Garantir captura integral de todo site, replay editável de todo efeito, recuperação de timelines internas de bibliotecas ou código-fonte original.
- Buscar todas as combinações possíveis de estados, ampliar crawl/viewports/tempo automaticamente ou coletar novos dados externos durante a geração.
- Reprocessar ou substituir em massa o acervo existente sem solicitação; alterar originais, reconstruir automaticamente capturas antigas ou misturar sessões como se fossem uma observação única.
- Introduzir serviço compartilhado/distribuído, mudar fundamentalmente a arquitetura, multiplicar jobs externos ou prometer prazo/percentual universal de desempenho.
- Produzir uma biblioteca específica de framework, redesenhar/fundir referências ou alterar o fluxo independente de composição de design systems.
- Planejar a implementação, editar código do produto ou executar novas coletas como parte desta etapa de especificação.

## Clarifications

### Session 2026-12-10

- Q: Qual abrangência deve ter a próxima especificação? → A: Pedido do usuário: “use sdd-specify atuar no maior numero possivel de items”. O escopo reúne O01–O10 do relatório em uma feature com entregas graduais; as limitações técnicas de cada categoria continuam explícitas.
- Q: No design system gerado, como apresentar as animações capturadas? → A: Escolha explícita: “Exemplos animados com controles e estados estáticos ao lado; efeitos incompatíveis ficam como evidência identificada (Recomendado).”
- Continuidade das decisões001/002/003: geração manual e independente, consumo local, preservação dos originais, limites explícitos, duas capturas externas simultâneas por instância, resultados parciais úteis e aceite final do usuário.
- Esta feature amplia especificamente a apresentação e o aproveitamento de motion da feature002: os estados estáticos permanecem e passam a ser acompanhados por demonstrações delimitadas de movimentos suportados. Isso não autoriza recriar a lógica original do site ou acessar seus serviços. As specs anteriores permanecem como histórico; esta evolução é descrita aqui, sem reescrevê-las.

### Ambiguity Review

| Categoria | Resolução |
| --- | --- |
| Escopo funcional | Dez oportunidades incluídas; máximo aproveitamento dentro de classes verificáveis, sem cobertura universal implícita. |
| Domínio e dados | Instância, família, contexto, ação, estado, movimento, estrutura, evidência e lacuna definidos nesta spec; formatos técnicos cabem ao planejamento. |
| Interação e UX | Questão nova sobre exemplos animados respondida; pontos de entrada, geração manual e destinos reaproveitam decisões existentes. |
| Não funcional | Ganho por escopo equivalente, orçamento explícito, controles por teclado e preservação de dados; sem percentual inventado. |
| Integração | Captura, gerador, relatórios e exports conectados; composição de referências permanece separada. |
| Casos extremos | Ambiguidade, carregamento tardio, estados falhos, limites, legado, concorrência e sessões diferentes tratados abaixo. |
| Restrições e terminologia | Constitution vigente; reprodução, reconstrução aproximada e evidência visual distinguidas. |
| Sinais de conclusão | Stories independentes, FRs e SCs rastreados às dez oportunidades; prova técnica separada de aceite humano. |

As categorias sem pergunta adicional foram resolvidas pela conversa, constitution, specs existentes e diagnóstico. Não houve nova decisão sobre stack, biblioteca ou mecanismo técnico.

## User Scenarios & Testing

### User Story 1 - Capturar estados após uma restauração confiável (Priority: P1)

Como usuário do acervo, quero que a exploração encontre novamente os documentos e controles carregados pela página, para obter menus, abas e painéis sem desperdiçar o orçamento em tentativas sem resultado.

**Independent Test:** capturar uma página controlada com shell, dados de leitura tardios e frame contendo menu; comparar estado inicial e aberto. Esta entrega é útil mesmo sem catálogo novo ou otimizações posteriores.

**Acceptance Scenarios:**

1. **Given** conteúdo de um frame criado após receber dados, **When** a exploração restaura a referência e abre um menu, **Then** o frame e o alvo são reencontrados e o estado útil é preservado.
2. **Given** frames ou irmãos de DOM em ordem diferente após recarga, **When** há evidência suficiente para identificar o alvo, **Then** a ação alcança o componente correto; ambiguidade resulta em lacuna, não ação no primeiro elemento semelhante.
3. **Given** hidratação necessária e controles com ações mutantes, **When** a página é restaurada e explorada, **Then** os dados necessários de leitura podem ser recuperados sob a política declarada e nenhuma ação de negócio é enviada.
4. **Given** falha estrutural repetida sem informação nova, **When** tentativas equivalentes atingem seu limite declarado, **Then** os itens restantes ficam pendentes com causa comum e a execução preserva o resultado útil.

### User Story 2 - Consultar o mesmo componente entre estados e contextos (Priority: P1)

Como responsável por gerar design systems, quero relacionar estrutura, estilos, estados e dependências de cada componente, para reutilizar uma família sem perder suas diferenças nem atribuir dados ao elemento errado.

**Independent Test:** consumir uma captura controlada contendo botões sem ID, IDs duplicados, clones visuais e variantes responsivas. Verificar associações e proveniência sem depender da implementação da restauração da US1.

**Acceptance Scenarios:**

1. **Given** um botão sem ID observado em normal, hover e foco, **When** suas evidências são organizadas, **Then** cada estado aponta para a instância correspondente e a família é apresentada separadamente.
2. **Given** dois componentes parecidos ou IDs duplicados, **When** a correspondência não é única, **Then** a associação é identificada como incerta e não funde suas ações ou efeitos por suposição.
3. **Given** dados de páginas, frames e modos diferentes, **When** o catálogo agrupa variantes, **Then** as condições e evidências de cada uma continuam acessíveis.

### User Story 3 - Preservar o movimento ligado à ação correta (Priority: P1)

Como usuário que estuda uma referência, quero saber qual interação movimenta qual componente e como ele muda, para reconstruir o efeito posteriormente.

**Independent Test:** capturar cenários de clique que anima outro alvo, hover/foco, transição curta, loop e reveal reversível; inspecionar os dados e a revisão de movimento sem exigir geração do catálogo.

**Acceptance Scenarios:**

1. **Given** um botão que anima um painel, **When** o clique é explorado, **Then** o clique e seu disparador são preservados, o painel é o alvo animado e o efeito não é reclassificado como foco apenas porque o botão recebeu foco.
2. **Given** transição curta ou retardada, **When** a sequência é observada, **Then** as fases efetivamente obtidas e seus instantes são identificados; uma sequência só de repouso não comprova a transição.
3. **Given** entrada e saída de viewport ou rolagem interna, **When** o efeito muda de direção/progresso, **Then** contexto, direção e semântica observada permanecem distinguíveis, sem inventar relação causal.
4. **Given** vários frames e efeitos repetidos, **When** o orçamento é distribuído, **Then** efeitos posteriores de famílias diferentes têm oportunidade de observação e os cortes ficam visíveis.

### User Story 4 - Gerar um catálogo com exemplos animados e estáticos (Priority: P1)

Como usuário do gerador, quero ver a estrutura e os estados de um componente junto de sua animação suportada, com controles, para comparar e reutilizar a referência com suas evidências.

**Independent Test:** gerar a partir de um pacote local controlado com animação reproduzível, efeito somente visual e estados estáticos. O teste não precisa adquirir uma página externa.

**Acceptance Scenarios:**

1. **Given** movimento suportado associado a um componente, **When** o catálogo é gerado, **Then** há exemplo animado com reproduzir/pausar/reiniciar, estados estáticos ao lado e dados de origem consultáveis.
2. **Given** efeito incompatível com reprodução, **When** a seção é apresentada, **Then** aparecem as evidências disponíveis e o motivo, sem animação inventada ou rótulo de reprodução comprovada.
3. **Given** o diretório gerado transferido para outro local, **When** catálogo e exemplos são abertos no modo de uso documentado com rede externa bloqueada, **Then** controles, recursos e evidências disponíveis funcionam localmente.
4. **Given** preferência por menos movimento ou navegação por teclado, **When** a documentação é utilizada, **Then** controles são alcançáveis e o conteúdo permanece legível sem reprodução obrigatória.

### User Story 5 - Obter mais diversidade de componentes, estados e layouts (Priority: P2)

Como usuário que captura referências, quero priorizar famílias e comportamentos diferentes e entender a estrutura responsiva, para não gastar o orçamento com repetição e receber apenas fragmentos visuais isolados.

**Independent Test:** usar uma página controlada com links repetidos antes de menu, card com hover, regras condicionais aninhadas, componente aberto acessível, hero e grid responsivo. Avaliar seleção e dados estruturais.

**Acceptance Scenarios:**

1. **Given** vários controles equivalentes antes de um menu ou aba diferente, **When** há orçamento limitado, **Then** a seleção reserva diversidade segundo política declarada e não depende exclusivamente da ordem de DOM.
2. **Given** hover em card/wrapper e regra condicional aninhada aplicável, **When** o efeito é descoberto, **Then** o candidato relevante é identificado e pode ser observado dentro do orçamento.
3. **Given** grid, hero e navegação que mudam entre modos, **When** são capturados, **Then** relações estruturais e diferenças observadas são ligadas aos componentes sem tratar viewport não observado como comprovado.

### User Story 6 - Reduzir custo repetido mantendo a informação (Priority: P2)

Como usuário da ferramenta local, quero menor tempo gasto com recursos, esperas e análise repetidos, mantendo a mesma cobertura e as versões corretas.

**Independent Test:** comparar baseline e versão candidata em referências controladas imutáveis, com escopo equivalente, recursos repetidos, respostas variantes e mudanças que invalidem reaproveitamento.

**Acceptance Scenarios:**

1. **Given** corpos e análises equivalentes entre estados, **When** o trabalho pode ser reaproveitado, **Then** o sistema evita repetição mensurável mantendo todos os contextos de uso.
2. **Given** mesma URL com conteúdo diferente ou estilos alterados por ancestral, **When** há tentativa de reutilização, **Then** as versões e efeitos sobre descendentes são preservados, com nova coleta quando necessário.
3. **Given** página já pronta e outra com fonte/payload tardio, **When** a prontidão é avaliada, **Then** a primeira evita espera redundante e a segunda aguarda o sinal necessário ou registra o limite.
4. **Given** benchmark equivalente, **When** o resultado é comparado, **Then** ganho absoluto, variação, configuração e cobertura aparecem separados do custo adicional dos novos detalhes.

### User Story 7 - Verificar regiões, frames e fases temporais (Priority: P2)

Como usuário que depende da fidelidade da referência, quero detectar defeitos abaixo da primeira dobra e diferenças na animação, para não aprovar um componente porque apenas sua imagem inicial parece correta.

**Independent Test:** validar um pacote controlado com erro abaixo da dobra de frame interno, fonte divergente e efeito que interpola corretamente mas tem tempo ou estado final incorreto.

**Acceptance Scenarios:**

1. **Given** região ausente no meio/fim de frame rolável, **When** o escopo dessa região é validado, **Then** a falta é detectada ou a validação declara que não a observou; não aprova a extensão inteira com base no documento externo.
2. **Given** reprodução com duração, trajetória ou repouso divergente, **When** suas fases são comparadas com a evidência de origem, **Then** a divergência é registrada mesmo que exista interpolação local.
3. **Given** comparação estática estabilizada e sequência temporal, **When** os resultados são exibidos, **Then** permanecem provas distintas e não escondem problemas de fontes/recursos.

### User Story 8 - Examinar efeitos avançados com limites explícitos (Priority: P3)

Como usuário de referências animadas, quero conservar dados de efeitos nativos mais ricos e evidências de movimento por script ou mídia, sabendo o que é editável, reproduzível ou apenas visual.

**Independent Test:** referências locais com SVG, pseudo-elemento animado, timeline de scroll, mutação por script e canvas; avaliar os resultados por categoria.

**Acceptance Scenarios:**

1. **Given** SVG/pseudo-elemento com efeito simples suportado, **When** é observado e exportado, **Then** alvo, propriedades e fases são preservados e a reprodução correspondente é verificada.
2. **Given** timeline contínua ou composição não suportada, **When** há observação útil, **Then** sua natureza e lacunas são preservadas sem convertê-la silenciosamente em efeito de carregamento.
3. **Given** movimento por script/canvas sem equivalente declarativo comprovado, **When** é registrado, **Then** evidência temporal contextual fica disponível; imagem única ou idêntica não é anunciada como movimento demonstrado.

### User Story 9 - Reaproveitar capturas e completar lacunas de forma controlada (Priority: P3)

Como usuário do acervo, quero reprocessar o material local e solicitar complementação quando necessário, sem perder a captura anterior nem misturar observações de momentos diferentes.

**Independent Test:** reprocessar uma captura parcial local, solicitar complementação controlada e executar dois trabalhos com espera/falha isoladas, verificando proveniência e publicação.

**Acceptance Scenarios:**

1. **Given** captura local suficiente, **When** peço nova transformação/análise/geração, **Then** são reutilizados os arquivos disponíveis sem nova visita externa e a entrada não é alterada.
2. **Given** lacuna que exige nova observação externa, **When** solicito complementação com escopo e limites explícitos, **Then** a observação recebe identidade própria e relação com a captura anterior; mudança de conteúdo não é ocultada.
3. **Given** dois jobs e possível trabalho interno concorrente, **When** são executados, **Then** isolamento, limites, orçamento e liberação em falhas permanecem demonstráveis; uma otimização não multiplica implicitamente a capacidade externa.

### Edge Cases

- Shell útil antes de receber o frame; frame substituído, aninhado, com URL igual ou ordem alterada; alvo removido entre descoberta e ação.
- Identificadores duplicados, clones visuais, seletores que deixam de corresponder, associação ambígua entre recargas e componentes que mudam estruturalmente entre modos.
- Botão que abre painel distinto; hover em pai afeta filho; foco vindo de clique versus teclado; seleção expandida/checked/disabled sem ação segura disponível.
- Efeito que termina antes da screenshot, atraso maior que a janela, sequência idêntica, loop, transição reversa, efeitos concorrentes e orçamento esgotado por registros repetidos.
- Movimento de scroll dependente de container, geometria e viewport; timeline contínua distinta de disparo pontual; posição gravada que não corresponde no destino.
- Regras condicionais acessíveis/inacessíveis, componente aberto/fechado, ícones dependentes de definições externas e pseudo-elemento sem conteúdo visível.
- Recurso idêntico em vários estados versus mesma URL retornando bytes diferentes; fonte tardia/corrompida; mudança de CSS global ou ancestral que invalida estilo incremental.
- Frame com rolagem interna maior que a altura externa, conteúdo virtualizado e região não alcançada; comparação estática sem alinhamento temporal.
- Captura antiga sem identidade/estados/motion; pacote parcial com um único componente útil; nenhum conteúdo útil; schema não suportado com diagnóstico explícito.
- Timeout durante aquisição, validação ou complementação; falha/interrupção de publicação; trabalho em fila; nova sessão com conteúdo diferente; retomada que não pode reaproveitar identidade.
- Preferência por menos movimento, pausa/reinício, controles por teclado e recursos locais ausentes depois de mover o diretório exportado.

## Requirements

### Functional Requirements

#### Restoration and Capture Boundaries

- **FR-001:** O sistema DEVE restaurar os documentos e alvos necessários antes de aplicar uma ação exploratória, incluindo conteúdo acessível dependente de dados de leitura e frames tardios, dentro do orçamento declarado.
- **FR-002:** O sistema DEVE distinguir necessidades de restauração de requisições decorrentes de ação de negócio; NÃO DEVE enviar formulários, mutações ou navegações fora do escopo para explorar estados.
- **FR-003:** A restauração DEVE reidentificar frame e alvo com evidência verificável; índice anterior, posição de irmão ou ID isolado NÃO DEVEM comprovar correspondência ambígua.
- **FR-004:** Falha de restauração DEVE registrar etapa, contexto, causa conhecida e estados afetados, preservando a captura inicial útil e as evidências disponíveis.
- **FR-005:** Repetições da mesma falha sem informação nova DEVEM ter limite declarado; interromper tentativas DEVE manter pendências explícitas e NÃO DEVE ser contado como captura bem-sucedida.
- **FR-006:** O sistema DEVE preservar originais e acervos existentes, produzir derivados identificados e aplicar soluções gerais, sem regra condicionada ao domínio/template de um site específico.
- **FR-007:** Modos, páginas, origem, profundidade, tempo e limites de estados/motion DEVEM permanecer explícitos e compartilhados conforme o escopo vigente; novos detalhes NÃO DEVEM ampliá-los silenciosamente.
- **FR-008:** UI, API, CLI e consulta persistente DEVEM refletir a configuração efetiva, avanço real, pendências e qualidade nos fluxos correspondentes, mantendo compatibilidade com as operações existentes.

#### Identity and Evidence

- **FR-009:** Cada observação DEVE identificar captura/sessão, página, documento/frame, modo, viewport, estado e instante disponíveis, além da fonte local verificável.
- **FR-010:** O modelo DEVE distinguir instância de elemento, família de componentes e variante; semelhança visual NÃO DEVE ser apresentada como identidade comprovada.
- **FR-011:** A associação de instâncias entre estados/recargas DEVE ter evidência e condição de confiança; ausência ou ambiguidade DEVE permanecer consultável.
- **FR-012:** O sistema DEVE relacionar estrutura, estilos, dependências, ações, estados e movimentos ao componente correspondente quando a associação for verificável.
- **FR-013:** Quando disparador e alvo forem distintos, ambos e sua relação observada DEVEM ser preservados; movimento NÃO DEVE ser vinculado automaticamente à interação no próprio alvo.
- **FR-014:** Valores originais, declarações, observações na origem, medições locais e inferências DEVEM ter naturezas distintas e rastreáveis; agrupamento NÃO DEVE apagar contexto ou variantes.
- **FR-015:** Os artefatos de evidência DEVEM ter versão de formato e permitir consumo independente pelo gerador; entradas antigas DEVEM continuar legíveis com lacunas explícitas, sem fabricar identificações retroativas.
- **FR-016:** O modelo DEVE registrar itens descobertos, selecionados, observados, não aplicáveis, falhos e pendentes por limite, com denominadores próprios, sem converter ausência de descoberta em cobertura completa.

#### State Discovery and Selection

- **FR-017:** A descoberta DEVE incluir estados seguros de menus, abas, accordions, dropdowns e controles reconhecíveis, além de hover relevante em cards/wrappers acessíveis.
- **FR-018:** Regras condicionais aninhadas e componentes abertos acessíveis DEVEM ser considerados na descoberta, com condição aplicável e limitação de acesso identificadas.
- **FR-019:** A seleção DEVE priorizar diversidade de famílias, ações e diferenças observáveis sob política determinística/declarada; NÃO DEVE depender exclusivamente dos primeiros candidatos do DOM.
- **FR-020:** Candidatos equivalentes DEVEM poder compartilhar prioridade/análise sem apagar instâncias ou variantes distintas; a cobertura selecionada e o que ficou de fora DEVEM ser explicados.
- **FR-021:** Estados normal, hover, foco/foco de teclado, pressionado, expandido/recolhido, selecionado/checked e disabled DEVEM ser diferenciados quando efetivamente observados e aplicáveis; NÃO DEVEM ser forçados ou inventados.
- **FR-022:** Estados de erro, loading e validação só DEVEM ser documentados quando já presentes na evidência ou disponíveis em interação segura delimitada; ações de negócio permanecem fora da descoberta.
- **FR-023:** Cada estado capturado DEVE registrar a ação, disparador, contexto de partida, diferenças observadas e resultado, mantendo referência ao estado inicial.
- **FR-024:** Perfis sem hover e estados não alcançados DEVEM ser identificados sem serem contados como capturados; número máximo de estados permanece configurável no fluxo existente.

#### Motion Observation and Classification

- **FR-025:** A observação temporal DEVE ser associada à interação/rolagem que a motivou, abrangendo antes, durante e depois quando acessíveis, em vez de depender somente de sequência após o retorno ao topo.
- **FR-026:** Gatilhos conhecidos de clique, hover, foco e scroll DEVEM manter seu tipo e disparador; causa desconhecida DEVE ser explicitada, sem conversão automática para carregamento.
- **FR-027:** O sistema DEVE preservar instantes, keyframes ou amostras disponíveis, propriedades, timing relevante, alvo, contexto e relação com o estado, sem descartar silenciosamente semântica temporal não suportada.
- **FR-028:** Sequências DEVEM identificar região/componente, frame/container, coordenadas de contexto disponíveis e fases observadas; a falta de início, meio ou repouso DEVE ser registrada.
- **FR-029:** A distribuição de orçamento DEVE considerar diversidade de frames, componentes e gatilhos, limitar repetição de efeitos equivalentes e tornar truncamentos observáveis.
- **FR-030:** Uma imagem única, sequência idêntica ou imagens obtidas só depois do efeito NÃO DEVEM comprovar movimento; resultados DEVEM distinguir mudança temporal observada de insuficiência de evidência.
- **FR-031:** Scroll DEVE distinguir direção, container, condição geométrica observada e disparo pontual versus progresso contínuo; posição absoluta isolada NÃO DEVE ser apresentada como semântica responsiva comprovada.
- **FR-032:** As classes mínimas de replay DEVEM manter animações/transições nativas simples de opacidade e transformação, incluindo disparador separado do alvo, reversão suportada e loop, com verificação por categoria.
- **FR-033:** A ampliação DEVE incluir casos simples verificáveis de SVG e pseudo-elementos animados, preservando seus alvos e propriedades visuais; casos mínimos e limites de compatibilidade DEVEM ser fixados no planejamento antes da implementação.
- **FR-034:** Timelines especiais, composições e movimentos por script, canvas ou mídia DEVEM preservar natureza, amostras/evidências úteis e motivo de incompatibilidade, sem promessa de recuperação universal.
- **FR-035:** O sistema DEVE separar declaração, observação, candidato a replay, reprodução validada, reconstrução aproximada, não verificado e evidência visual, tanto no relatório quanto no catálogo.
- **FR-036:** Qualquer reconstrução aproximada DEVE declarar a aproximação, sua evidência e a diferença avaliada; NÃO DEVE ser apresentada como código original recuperado ou equivalência integral.

#### Structure and Responsive Behavior

- **FR-037:** A captura DEVE preservar relações estruturais entre componentes/seções e seus limites geométricos observados, permitindo distinguir exemplo isolável de fragmento que exige contexto maior.
- **FR-038:** Os dados DEVEM descrever composição relevante de layout, incluindo organização flex/grid, alinhamento, espaçamento, dimensões/limites, overflow, posicionamento e empilhamento quando aplicados e acessíveis.
- **FR-039:** Estilo base, variante, estado, pseudo-elemento e condição responsiva DEVEM permanecer distinguíveis nos dados, mesmo quando a representação visual necessitar de propriedades congeladas.
- **FR-040:** Diferenças de estrutura/visibilidade/ordem entre modos observados DEVEM manter contexto e proveniência; condição CSS declarada e comportamento observado DEVEM ser separados.
- **FR-041:** Viewports adicionais próximos de condições responsivas só DEVEM ser adquiridos mediante escopo/limite explícito; a ausência desses viewports NÃO DEVE gerar afirmação de comportamento comprovado.
- **FR-042:** Fontes/pesos, imagens, ícones/SVG e dependências usadas pelo componente DEVEM ser relacionadas às evidências locais disponíveis; falta/substituição/representação visual DEVE ficar explícita.
- **FR-043:** Hero, seções e layouts DEVEM ser candidatos encontrados na referência, com regras e confiança identificadas, sem introdução de composições ou papéis de marca por suposição.

#### Generated Design System

- **FR-044:** O gerador DEVE consumir as relações e os dados observados de estados/movimento disponíveis no pacote local, sem restringir motion às declarações de estilo quando houver evidência mais rica.
- **FR-045:** Componentes com movimento suportado DEVEM ter exemplos animados com reproduzir, pausar e reiniciar, acompanhados dos estados estáticos encontrados e dos dados de origem.
- **FR-046:** Efeitos incompatíveis DEVEM apresentar evidência disponível e motivo; demonstração genérica de curva/duração DEVE ser identificada como ilustração, separada do efeito real da referência.
- **FR-047:** Os controles da documentação DEVEM funcionar por teclado; modo/preferência de menos movimento DEVE manter texto, estados e conteúdo acessíveis, sem exigir reprodução automática para compreensão.
- **FR-048:** Demonstrações DEVEM usar somente comportamento delimitado e dados locais, sem executar scripts originais, enviar formulários, navegar à origem ou depender de serviços externos.
- **FR-049:** Geração DEVE continuar manual/independente, sem nova coleta; tokens, exemplos, evidências e dependências DEVEM ser exportáveis e portáteis no modo de abertura documentado.
- **FR-050:** A identidade visual comprovada e a correspondência de valores/identificadores dos exports DEVEM ser mantidas; exemplos reutilizáveis DEVEM explicitar contexto, dependências, limitações e natureza estática/animada/visual.
- **FR-051:** O único design system ativo por identidade de site DEVE continuar sendo substituído apenas por nova saída útil pronta; erro/interrupção DEVE preservar a anterior, capturas e arquivos alheios.

#### Performance and Reuse

- **FR-052:** O sistema DEVE reduzir trabalho repetido de obtenção/processamento/gravação de recursos equivalentes, mantendo versões de conteúdo, aliases e todos os contextos de uso necessários.
- **FR-053:** Reaproveitamento NÃO DEVE se basear apenas em URL; variantes de resposta, sessão/contexto e transformações que dependem da base ou dos caminhos DEVEM permanecer corretas.
- **FR-054:** Diagnósticos repetidos DEVEM ser agregáveis com contagem e contextos, preservando a identificação das ocorrências sem inflar listas indistinguíveis.
- **FR-055:** Espera de prontidão DEVE identificar o sinal pendente e evitar espera redundante quando conteúdo/documentos/recursos necessários já estiverem estáveis, sem substituir a prova de prontidão por pausa menor arbitrária.
- **FR-056:** Coleta incremental de estrutura/estilos DEVE reaproveitar uma base verificável e registrar diferenças; alterações globais, de ancestral ou de regras que afetem descendentes DEVEM invalidar o reaproveitamento pertinente.
- **FR-057:** Quando a coleta incremental não puder garantir equivalência, o sistema DEVE ampliar a coleta ou declarar a lacuna, sem reutilizar valores potencialmente incorretos como observados.
- **FR-058:** Tempos e contadores DEVEM distinguir etapas inclusivas/exclusivas, espera em fila, execução, restaurações, recursos/bytes, análises, estados úteis e descartes por limite/falha.
- **FR-059:** O ganho DEVE ser comparado a baseline preservada com insumos/configuração equivalentes, repetição e variação reportadas; custos dos novos detalhes DEVEM ser separados da redução de overhead existente.

#### Verification and Quality

- **FR-060:** A validação DEVE considerar regiões/componentes e conteúdo interno de frames/containers no escopo declarado, sem presumir cobertura integral pela screenshot do documento externo.
- **FR-061:** Comparações DEVEM usar contexto, viewport, estado e fase temporal equivalentes; conteúdo não alcançado DEVE ficar identificado como não validado.
- **FR-062:** Validação temporal DEVE verificar gatilho, alvo, propriedades, evolução temporal e repouso pertinentes contra a evidência disponível da origem; interpolação local isolada NÃO DEVE comprovar fidelidade temporal.
- **FR-063:** Evidência estática estabilizada e evidência temporal DEVEM permanecer separadas; estabilização NÃO DEVE ser anunciada como registro de animação nem ocultar dependências/fontes ausentes.
- **FR-064:** O resultado DEVE distinguir execução finalizada e qualidade completa/parcial/erro, com motivos por categoria e vínculos às evidências, preservando conteúdo útil parcial.
- **FR-065:** Validação e uso do pacote/gerador DEVEM funcionar com rede externa bloqueada e sem execução de código original; dados/referências locais DEVEM respeitar as fronteiras de leitura/publicação vigentes.
- **FR-066:** Testes controlados, provas públicas, limites de emulação e aceite humano DEVEM permanecer separados; resultados técnicos aprovados NÃO DEVEM marcar aceite final ou recuperação do design system oficial.

#### Reprocessing, Complementation and Capacity

- **FR-067:** O usuário DEVE poder solicitar reprocessamento das etapas locais possíveis com arquivos já preservados, identificando entrada, operação, configuração e novas saídas sem alterar a captura original.
- **FR-068:** Se uma lacuna exigir nova observação externa, o sistema DEVE indicar essa necessidade e só iniciá-la por solicitação explícita com escopo e orçamento; geração/reprocessamento local NÃO DEVEM dispará-la automaticamente.
- **FR-069:** Complementação externa DEVE ter identidade de observação própria, relação com a origem e itens reaproveitados/novos, distinguindo alterações de conteúdo entre sessões.
- **FR-070:** O sistema NÃO DEVE fundir automaticamente identidades/estados incompatíveis de sessões diferentes; ambiguidade e impossibilidade de reaproveitamento DEVEM ser informadas.
- **FR-071:** Capacidade externa vigente, fila sem consumo do prazo de coleta, isolamento dos jobs e liberação de recursos em falha DEVEM ser preservados, inclusive quando houver trabalho interno concorrente.
- **FR-072:** Eventual paralelismo interno DEVE respeitar orçamento/capacidade declarados e demonstrar custo/benefício sob um e dois jobs; NÃO DEVE ser apresentado como ganho sem medição equivalente. Sua adoção é decisão do planejamento, não obrigação de trocar a arquitetura.
- **FR-073:** Reprocessamento/complementação DEVEM expor progresso, resultado persistente, proveniência e pendências nos pontos de entrada aplicáveis, mantendo consulta e exportação das evidências úteis.

### Key Entities

- **Capture Observation:** aquisição identificada e datada, com origem, limites, contextos e relação opcional com captura anterior.
- **Context:** página, documento/frame, modo, viewport, estado, container e condições de observação disponíveis.
- **Element Instance:** nó observado com referências e evidências de correspondência, incluindo incerteza entre navegações.
- **Component Family / Variant:** agrupamento fundamentado de instâncias com variantes distinguíveis; não implica nomenclatura oficial.
- **Structural Description:** relações, seções, limites geométricos, composição e condições declaradas/observadas.
- **State / Action:** condição observada, contexto inicial, interação, disparador, resultado e diferença para a base.
- **Motion Evidence:** alvo, gatilho, keyframes/amostras, timing/timeline, sequência, classificação e verificação.
- **Resource Version / Dependency:** corpo preservado, versões, usos contextuais, transformação e dependências dos exemplos.
- **Evidence / Association:** fonte local verificável, natureza da informação, contexto e confiança de uma relação.
- **Coverage Gap / Validation:** item/escopo não obtido ou divergente, motivo, fase, evidência disponível e resultado da verificação.
- **Reprocessing / Complementation:** operação solicitada sobre material local ou observação nova, com entradas, escopo, saídas e proveniência.

## Success Criteria

### Measurable Outcomes

- **SC-001:** No cenário controlado de shell com dados tardios e frame/menu, os estados inicial e aberto são capturados e associados ao alvo correto, sem requisição de negócio enviada.
- **SC-002:** Mudança de ordem de frames/irmãos e IDs duplicados não produz ação/associação falsa nos casos controlados; ambiguidade não resolvida aparece como lacuna explícita.
- **SC-003:** Toda evidência de componente/estado/movimento exportada possui contexto e fonte verificáveis, ou associação incerta explicitamente classificada; não há associação inventada para completar o conjunto.
- **SC-004:** Um botão sem ID mantém suas evidências distinguíveis em normal/hover/foco/expandido, e botão disparador versus painel animado permanecem entidades relacionadas distintas.
- **SC-005:** Nos casos de clique, hover, foco, scroll interno e reversão, o gatilho observado/acionado é corretamente identificado; causa desconhecida não aparece como carregamento comprovado.
- **SC-006:** Em cenário com efeito curto, efeito retardado e loop, as fases observadas e lacunas são corretas; sequência única/idêntica ou somente em repouso não é aprovada como prova temporal.
- **SC-007:** No mesmo limite de seleção, a fixture com links equivalentes e famílias diferentes obtém mais diversidade útil que a baseline por ordem de DOM; os itens cobertos e omitidos são comparáveis.
- **SC-008:** Card com hover, regra condicional aninhada aplicável e componente aberto acessível são reconhecidos nos casos controlados; estados não aplicáveis e ações de negócio permanecem separados.
- **SC-009:** Hero/grid/navegação preservam relações de layout e diferenças dos modos observados, permitindo conferir um exemplo reutilizável com suas dependências; viewports não observados não são apresentados como validados.
- **SC-010:** Um catálogo gerado de pacote local apresenta exemplo animado suportado com três controles, estados estáticos lado a lado e fallback identificado; sua geração e uso documentado têm zero solicitações externas bem-sucedidas e zero scripts originais executados.
- **SC-011:** Controles da documentação são utilizáveis por teclado; menos movimento mantém conteúdo visível; o pacote transferido mantém recursos e referências locais no modo de abertura documentado.
- **SC-012:** Nos benchmarks equivalentes definidos antes de alterar o motor, a mediana de tempo é menor que a baseline, com configuração, variação e contagem de conteúdo/estados/recursos comparáveis e sem regressão de cobertura/fidelidade. O custo incremental de novos detalhes é apresentado separadamente.
- **SC-013:** Fixtures de corpos repetidos e respostas variantes demonstram menos operações redundantes e preservação de todas as versões/contextos esperados; mudanças globais/de ancestral não deixam dados incrementais incorretos.
- **SC-014:** Falta abaixo da dobra de frame interno e divergência de fonte são detectadas ou explicitamente não validadas; comparação só da casca externa não aprova o conteúdo interno completo.
- **SC-015:** Um efeito com interpolação local mas timing/repouso incorreto não recebe fidelidade temporal validada; provas estáticas e temporais continuam distinguíveis.
- **SC-016:** SVG e pseudo-elemento nos casos mínimos acordados no planejamento têm alvo e efeito verificados; timeline/script/canvas incompatíveis mantêm evidência e classificação corretas, sem generalização de suporte entre categorias.
- **SC-017:** Reprocessamento local não inicia aquisição externa, não modifica a entrada e registra novas saídas; complementação solicitada cria observação com origem e diferenças identificadas, sem misturar estados incompatíveis.
- **SC-018:** Sob um e dois jobs, capacidade, fila, orçamento e isolamento são preservados; falha libera recursos; eventual concorrência interna tem medição e não multiplica implicitamente a capacidade externa.
- **SC-019:** Capturas legadas/parciais continuam utilizáveis com limitações; falha/interrupção de geração preserva o design system ativo e todos os originais/arquivos alheios verificados por conteúdo.
- **SC-020:** A entrega apresenta testes da área, contratos travados quando aplicáveis e E2E real local de captura→geração→exportação/reabertura, com dados e limitações acessíveis; aceite final permanece pendente do usuário.

### Opportunity Traceability

| Oportunidade do relatório | Stories principais | Requisitos | Critérios |
| --- | --- | --- | --- |
| O01 — Restauração confiável | US1 | FR-001–008 | SC-001, SC-002, SC-019 |
| O02 — Identidade e ligação ao gerador | US2, US4 | FR-009–016, FR-044–051 | SC-003, SC-004, SC-010 |
| O03 — Gatilho e sequência por interação | US3 | FR-025–032, FR-035–036 | SC-005, SC-006 |
| O04 — Diversidade de descoberta/seleção | US5 | FR-017–024 | SC-007, SC-008 |
| O05 — Reutilização de recursos | US6 | FR-052–054, FR-058–059 | SC-012, SC-013 |
| O06 — Prontidão/coleta incremental | US6 | FR-055–059 | SC-012, SC-013 |
| O07 — Validação regional/temporal | US7 | FR-060–066 | SC-014, SC-015, SC-020 |
| O08 — Estrutura e responsividade | US2, US5 | FR-037–043 | SC-004, SC-009 |
| O09 — Movimento avançado e limites | US3, US8 | FR-027–036, FR-045–048 | SC-006, SC-010, SC-016 |
| O10 — Reprocessar/complementar/capacidade | US9 | FR-067–073 | SC-017, SC-018, SC-019 |

Cobrir O10 exige reprocessamento/complementação e capacidade preservada; a hipótese de paralelismo interno precisa de decisão e medição no planejamento. Cobrir O09 exige os casos mínimos novos e evidência dos incompatíveis, não replay universal de qualquer biblioteca ou mídia. As oportunidades não são consideradas entregues apenas por constarem da tabela.

## Assumptions

- Usuário-alvo: pessoa que mantém o acervo local de referências e gera/consulta design systems. Não há novo requisito de colaboração multiusuário ou hospedagem.
- Uma feature reúne os dez itens, com entregas graduais e verificáveis. A divisão técnica, dependências e tarefas pertencem ao `sdd-plan`; número maior de itens não justifica entrega sem prova.
- As escolhas funcionais anteriores permanecem: desktop padrão; mobile/both opcionais; expansão interna opcional; limites vigentes ajustáveis, incluindo páginas/profundidade/tempo/estados/motion; dois jobs externos por instância. Esta spec não define novos limites padrão.
- Mais rápido significa menor custo evitável em escopo equivalente. Mais detalhes pode ter custo próprio, que deve ser delimitado e medido sem promessa universal de percentual, FPS ou duração.
- Estados equivalentes podem evitar trabalho redundante, mas toda decisão de seleção/omissão deve continuar rastreável. Menor tempo por abandono de estados não atende o critério de desempenho.
- Reprocessamento usa apenas o que existe localmente; não recupera informação nunca observada. Complementação externa é operação explícita separada, com identidade e limites próprios.
- Não há autorização para migração/regeneração em massa do acervo nem nova coleta externa nesta especificação. Exemplos existentes são fontes de evidência preservadas.
- A geração permanece independente, determinística para mesmos insumos/configuração e sem LLM/rede externa. A apresentação animada é ampliação delimitada da documentação, não recriação do aplicativo da origem.
- Antes da implementação, o planejamento deve fixar cenários mínimos por categoria, orçamento/distribuição de observação, corpus de benchmark e critérios de comparação temporal. Não pode reduzir os resultados funcionais aqui definidos para acomodar o motor atual.
- Evidências públicas anteriores são históricas. A nova entrega exige provas próprias e soluções genéricas em fixtures locais; não há amostra pública obrigatória ou aceite automático por nota.

## Dependencies

- Constitution vigente1.1.0 e features001/002/003, seus contratos e acervos preservados.
- Diagnóstico e probe de10/12/2026 como evidências iniciais, sem equivaler a testes de aceite da feature004.
- A falha de restauração demonstrada pertence ao resultado da US1 e não exige outra feature/bug separado como gate de especificação. Se houver correção independente antes da execução004, sua evidência deve ser vinculada e verificada, sem duplicar trabalho.
- O planejamento deve definir formatos e compatibilidade de artefatos, política de correspondência entre observações, estratégias de restauração/reutilização e limites das demonstrações. Essas escolhas não estão fixadas por esta spec.
- Mudança fundamental de arquitetura, caso se prove necessária, deve ter decisão explícita no mecanismo de ADR. Paralelismo é estratégia possível, não motivo prévio para introduzir infraestrutura.
- Este documento não cria `plan.md`/`tasks.md`, não altera implementação, não concede aceite final e não muda o estado das features anteriores.

## References

- [Relatório de oportunidades — 10/12/2026](../../../.docs/roadmap-2026-12-10.md).
- [Evidências e hashes das provas locais](../../../.cache/analise-captura-2026-12-10/evidence.json).
- [Probe de restauração/descoberta/gatilhos](../../../.cache/analise-captura-2026-12-10/probe.py).
- [Testes selecionados da análise — evidência anterior à implementação004](../../../.cache/analise-captura-2026-12-10/tests.log).
- [Constitution](../../../.planning/memory/constitution.md).
- [Decisões de captura](../../../.planning/memory/website-downloader.md) e [movimento](../../../.planning/memory/capture-motion.md).
- [Decisões da extração do design system](../../../.planning/memory/design-system-extraction.md).
- [Spec001 — captura](../001-website-downloader-captura-completa/spec.md).
- [Spec002 — gerador](../002-design-system-extracao-deterministica/spec.md) e [verificação002](../002-design-system-extracao-deterministica/verification.md).
- [Spec003 — desempenho/movimento](../003-captura-paralela-e-motion/spec.md) e [verificação003](../003-captura-paralela-e-motion/verification.md).
- [README e fluxos atuais](../../../README.md).
- [Backlog](../../../.planning/backlog.md).
- [Skill sdd-specify utilizada](../../../.agents/skills/sdd-specify/SKILL.md).
