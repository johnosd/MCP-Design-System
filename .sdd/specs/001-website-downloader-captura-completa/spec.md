# Feature Specification: Captura completa e fiel de sites para extração de design systems

**Feature Branch:** `001-website-downloader-captura-completa`  
**Created:** 2026-12-06  
**Status:** Especificada — implementação e aceite final pendentes  
**Source:** `.planning/backlog.md`, itens WD-01 a WD-10  
**Acceptance Owner:** Usuário solicitante

## Context

O Website Downloader já está incorporado ao MCP Design System e oferece interface web local, terminal e API, com armazenamento persistente em `sites/`. A captura atual é centrada em um estado de uma página e aplica transformações para permitir visualização offline.

A revisão do motor identificou oportunidades de ampliar conteúdo renderizado, estados e informações visuais, além de riscos de perda de fidelidade: tokens CSS gerados independentemente por arquivo podem colidir; a extração de iframes pode usar conteúdo de `srcdoc` sem suas alterações posteriores e deixar de executar a rolagem dentro do frame. São constatações de revisão de código a reproduzir na implementação, sem tratar essa revisão como prova de cobertura em sites reais.

Esta é uma única feature que abrange os dez itens do backlog. O resultado esperado é uma referência visual fiel, composta por documentos, estados, screenshots, recursos e estilos rastreáveis. A fidelidade deve ser demonstrável e suas limitações devem ficar visíveis. Não há promessa de recriar integralmente o funcionamento do site.

## Scope

### Included

- Preservação dos documentos e recursos originais recebidos e de um DOM renderizado de referência, com uma versão separada para visualização offline.
- Separação da extração de tokens e estilos, evitando alterar os originais ou introduzir colisões entre folhas de estilo.
- Captura de conteúdo dinâmico, iframes relevantes, estados de interface e recursos modernos, com limites e evidências das limitações.
- HTML e screenshot por estado, além dos estilos efetivamente aplicados e sua relação com elementos, páginas e modos de captura.
- Escolha de desktop, mobile ou ambos; desktop permanece o padrão.
- Uma página por padrão; inclusão de páginas internas somente quando solicitada.
- Limites iniciais ajustáveis: cinco páginas no total, profundidade um e dez minutos de coleta por execução, compartilhados entre os modos selecionados.
- Validação offline, relatório persistente, diagnóstico de lacunas e preservação de capturas parciais úteis.
- Fluxo existente de interface web, terminal e API; resultados em `sites/`, sem sobrescrever capturas anteriores; exportação ZIP preservada.
- Evidências técnicas para revisão e aceite final pelo usuário.

### Out of Scope

- Exigir que menus, abas, accordions ou outros comportamentos continuem interativos na cópia offline: seus estados serão salvos separadamente.
- Recriar backend, autenticação, pagamentos, pesquisa remota ou outros serviços do site.
- Automatizar login, contornar bloqueios de acesso ou explorar páginas acessíveis apenas mediante autenticação como requisito desta feature.
- Enviar formulários, concluir compras ou executar ações que alterem dados do site durante a descoberta de estados.
- Descoberta ou coleta ilimitada de páginas, domínios ou combinações de estados.
- Gerar automaticamente o design system final ou redesenhar a interface dos sites capturados.
- Aceite automático por nota visual, percentual global de cobertura ou quantidade fixa de sites públicos.

## Clarifications

### Session 2026-12-06

- Q: Ao abrir o resultado salvo, o que se espera conseguir fazer? → A: Referência visual fiel, com cada estado salvo separadamente em HTML e screenshot, além dos estilos extraídos.
- Q: Como deve funcionar a escolha de desktop e mobile? → A: Escolher desktop, mobile ou ambos, mantendo desktop como padrão.
- Q: Como usar a captura de páginas internas? → A: Baixar a página informada por padrão; oferecer opção de incluir páginas internas com limites visíveis.
- Q: Qual limite inicial para páginas internas? → A: Até cinco páginas, profundidade um e dez minutos no total, priorizando capturas rápidas; os limites poderão ser ajustados antes de iniciar.
- Q: Como entregar resultados com recursos, frames ou estados ausentes? → A: Salvar o que foi obtido, marcar como parcial e mostrar as faltas e seus motivos; erro quando não houver conteúdo útil.
- Q: Qual validação é exigida para demonstrar que a extração melhorou? → A: “Eu mesmo dou aceite.” O aceite final pertence ao usuário; verificações técnicas são evidências para sua avaliação. Não foi aprovada uma amostra obrigatória de cinco páginas públicas.

A varredura de clarificação cobriu escopo funcional, dados, interação, requisitos não funcionais, integração, casos extremos, terminologia e sinais de conclusão. Dados e integração foram delimitados pelo backlog e pelos fluxos existentes; não exigiram perguntas adicionais. Os padrões operacionais não decididos diretamente são explicitados em Assumptions e podem ser revistos durante o planejamento sem alterar as respostas acima.

## User Scenarios & Testing

### User Story 1 - Preservar uma referência visual confiável (Priority: P1)

Como usuário que reúne referências para design systems, quero guardar os originais e uma cópia offline sem alterações visuais indevidas, para analisar a referência sem perder a fonte.

**Independent Test:** Capturar uma página controlada com duas folhas CSS que reutilizam valores de cor e nomes de tokens. Conferir os originais, a cópia offline, sua aparência e o relatório sem depender de descoberta de estados ou de páginas internas.

**Acceptance Scenarios:**

1. Dada uma página pública acessível, quando a captura termina, então os documentos e recursos originais permanecem separados da versão adaptada, com origem identificável.
2. Dadas duas folhas CSS com valores distintos, quando estilos e tokens são extraídos, então a aparência não muda por colisão de nomes e os arquivos originais mantêm os mesmos conteúdos.
3. Dada uma captura anterior, quando a mesma URL é capturada novamente, então ambos os resultados continuam disponíveis sem sobrescrita.
4. Dada uma transformação necessária à versão offline, então o relatório identifica o que foi alterado e por quê.

### User Story 2 - Obter conteúdo renderizado que hoje pode ficar de fora (Priority: P1)

Como usuário, quero capturar conteúdo carregado depois e dentro de frames relevantes, para obter mais conteúdo útil da página informada.

**Independent Test:** Capturar páginas controladas com texto inserido depois do carregamento, fontes e imagens tardias, rolagem em container, iframe com srcdoc modificado por execução e frames aninhados. A comparação usa o conteúdo renderizado esperado de cada caso.

**Acceptance Scenarios:**

1. Dado um iframe relevante, quando ele contém alterações feitas durante a execução, então o documento salvo inclui o estado renderizado, com a origem correta de seus recursos.
2. Dada uma página com rolagem própria dentro de um container ou frame, então a descoberta de conteúdo percorre esse contexto sem depender apenas da altura da página principal.
3. Dado conteúdo que não estabiliza dentro dos limites, então a coleta é encerrada, os resultados úteis são preservados e o motivo é registrado como limitação.
4. Dado um frame inacessível ou recurso bloqueado, então sua ausência é informada sem invalidar silenciosamente o restante do resultado.

### User Story 3 - Consultar estados e estilos para extrair um design system (Priority: P2)

Como usuário, quero consultar menus, abas e outros estados visuais com seus estilos, para reutilizar referências que não aparecem na tela inicial.

**Independent Test:** Capturar uma página controlada com menu, abas, accordion, dropdown e estados de hover e foco; consultar os documentos, screenshots e estilos de cada estado sem depender de múltiplas páginas.

**Acceptance Scenarios:**

1. Dado um controle visual reconhecido, quando seu estado é explorado, então há um registro identificável com a interação realizada, HTML renderizado e screenshot.
2. Dadas várias interações, então o estado inicial é preservado e o resultado de cada exploração não é confundido com a soma involuntária das anteriores.
3. Dado o modo ambos, então desktop e mobile possuem resultados identificados e não se sobrescrevem.
4. Dado um elemento com pseudo-elementos e efeitos de texto, então os estilos observados incluem as propriedades aplicáveis e a associação ao elemento e estado.
5. Dado um controle que exige envio de dados ou uma ação de negócio, então ele não é acionado automaticamente e a restrição é indicada quando relevante à cobertura.

### User Story 4 - Preservar componentes visuais modernos com limites claros (Priority: P2)

Como usuário, quero obter o conteúdo e a aparência de componentes modernos quando acessíveis, para reduzir lacunas sem confundir uma imagem com uma estrutura editável.

**Independent Test:** Capturar páginas controladas com dependências CSS, estilos inseridos durante a execução, fontes, imagens responsivas, Shadow DOM aberto e canvas; verificar artefatos e indicações de limitação.

**Acceptance Scenarios:**

1. Dado um recurso utilizado no estado capturado, então a dependência é salva e referenciada localmente ou aparece como ausente com motivo.
2. Dado conteúdo em Shadow DOM acessível, então sua estrutura e estilos são preservados na medida tecnicamente suportada, com limitações identificadas.
3. Dado um canvas cuja estrutura não pode ser serializada como HTML editável, então sua representação visual é identificada como tal, mantendo origem e contexto.
4. Dado conteúdo não acessível ou não suportado, então a aplicação não declara que sua estrutura foi extraída integralmente.

### User Story 5 - Avaliar a qualidade e dar o aceite da captura (Priority: P2)

Como usuário, quero examinar diferenças, faltas e evidências, para decidir se a captura serve ao meu objetivo e dar o aceite final.

**Independent Test:** Reabrir uma captura controlada com acesso externo bloqueado, incluindo um caso completo e outro com recurso ausente; consultar o relatório e as comparações, sem depender de exploração de páginas internas.

**Acceptance Scenarios:**

1. Dada uma captura salva, quando a validação offline é executada, então dependências remotas remanescentes, erros observados e diferenças visuais ficam registrados.
2. Dado o fim do processamento com conteúdo útil e lacunas, então o resultado é parcial, preservado em sites e acompanhado dos motivos.
3. Dado um resultado sem conteúdo útil da origem, então a execução termina em erro e não publica uma captura apresentada como utilizável.
4. Dado um resultado tecnicamente validado, então ele pode ser apresentado para revisão, mas o sistema não declara que foi aceito pelo usuário.
5. Dado um relatório salvo, então a avaliação posterior não depende de a sessão temporária da interface continuar em memória.

### User Story 6 - Ampliar uma captura para páginas internas (Priority: P3)

Como usuário, quero incluir páginas internas quando necessário, para reunir componentes adicionais sem perder o controle do tempo e da abrangência.

**Independent Test:** Usar um pequeno site controlado com links internos, páginas repetidas, uma página a dois níveis da inicial e um link externo; executar captura simples e captura expandida, verificando limites e navegação.

**Acceptance Scenarios:**

1. Dada a configuração padrão, então apenas a URL informada é visitada como página da captura.
2. Dada a opção de páginas internas, então a configuração inicial permite até cinco páginas distintas contando a inicial, a um nível de links e com dez minutos de coleta total.
3. Dado o modo ambos, então a quantidade de páginas é contada por URL de página e não duplicada por viewport, enquanto o tempo total é compartilhado.
4. Dado um link para outra página efetivamente capturada, então a cópia offline permite navegar para ela; os destinos não capturados permanecem identificáveis e não são indiscriminadamente substituídos por #.
5. Dado o alcance de um limite, então novas páginas ou estados não são iniciados, o que já é útil é preservado e as pendências são registradas.

### Edge Cases

- URL inválida, redirecionamento, erro HTTP ou página de bloqueio apresentada como documento aparentemente válido.
- Página sem conteúdo útil da origem, página ainda carregando e recurso que falha depois da captura inicial.
- URLs duplicadas por fragmentos ou parâmetros e combinações que produzam calendários, paginação ou navegação sem fim.
- Frame principal ambíguo, vários frames relevantes, srcdoc, frames aninhados e recursos relativos a bases diferentes.
- Rolagem em container, carregamento infinito e conteúdo virtualizado que deixa de existir no DOM ao sair da área visível.
- Menus que exigem hover, controles sem rótulos, controles não reconhecidos e ações cuja exploração é descartada.
- Fontes que não carregam, estilos criados durante a execução, fontes externas e dependências CSS em cadeia.
- Shadow DOM fechado, canvas não exportável, conteúdo de vídeo e diferenças entre estrutura editável e representação visual.
- Animações contínuas, carrosséis e conteúdo variável que impeçam comparação determinística.
- Um modo de captura completo e outro parcial ou com falha na mesma execução.
- Falha de espaço em disco, interrupção no meio da coleta e duas execuções da mesma URL.
- Resultado cujo HTML existe, mas faltam recursos necessários ou ele reproduz apenas uma tela de erro.

## Requirements

### Functional Requirements

- **FR-001:** O sistema DEVE manter os pontos de entrada existentes de interface web, terminal e API, preservando a captura padrão de uma URL em desktop quando não houver novas opções.
- **FR-002:** O usuário DEVE poder escolher desktop, mobile ou ambos e consultar as configurações relevantes antes de iniciar; cada modo DEVE ter resultados e proveniência distinguíveis.
- **FR-003:** O sistema DEVE persistir os resultados em sites, criar destinos sem sobrescrever capturas existentes e manter a exportação ZIP sem apagar os arquivos persistentes.
- **FR-004:** O sistema DEVE guardar os documentos e recursos originais efetivamente obtidos, com sua origem, separados das versões adaptadas e da análise.
- **FR-005:** O sistema DEVE preservar um DOM renderizado de referência antes das transformações destinadas à cópia offline e identificar o contexto e o momento dessa referência.
- **FR-006:** A geração de tokens e a extração de estilos NÃO DEVEM alterar os originais nem introduzir colisões que mudem a aparência entre arquivos.
- **FR-007:** Toda transformação aplicada à cópia offline DEVE ser rastreável à sua finalidade e aos artefatos afetados.
- **FR-008:** A seleção e captura de frames DEVE preservar o conteúdo renderizado relevante e sua relação com a página, incluindo srcdoc e frames aninhados acessíveis, sem escolher arbitrariamente o primeiro frame encontrado.
- **FR-009:** A resolução dos recursos DEVE considerar a origem e a base do documento ou frame que os utiliza.
- **FR-010:** A prontidão da captura DEVE considerar sinais observáveis de conteúdo, imagens e fontes; pausas fixas isoladas NÃO DEVEM ser o único critério de conclusão.
- **FR-011:** A descoberta por rolagem DEVE abranger a página e os containers/frames relevantes, respeitar os limites de coleta e informar conteúdo não alcançado ou que não pôde ser preservado, inclusive por virtualização.
- **FR-012:** O sistema DEVE descobrir e explorar estados visuais de menus, abas, accordions, dropdowns, hover e foco quando aplicáveis e reconhecíveis, distinguindo estados capturados, não aplicáveis, ignorados e com falha.
- **FR-013:** O sistema DEVE preservar o estado inicial e permitir associar cada estado adicional à ação que o originou, sem acumular alterações não intencionais entre explorações.
- **FR-014:** Cada estado efetivamente capturado DEVE possuir HTML renderizado e screenshot rastreáveis à página, modo e interação; representações visuais de componentes sem HTML editável DEVEM ser identificadas.
- **FR-015:** A exploração automática NÃO DEVE enviar formulários ou executar ações que modifiquem dados, concluam operações de negócio ou exijam login. O objetivo da exploração é observar estados visuais.
- **FR-016:** A extração DEVE registrar os estilos efetivamente aplicados de tipografia, cores, espaçamentos, bordas, sombras e dimensões, incluindo pseudo-elementos quando presentes, com associação ao elemento e estado.
- **FR-017:** Os resultados DEVEM distinguir valores observados de agrupamentos ou tokens inferidos e preservar a proveniência necessária à conferência.
- **FR-018:** O sistema DEVE tratar dependências CSS e recursos utilizados nos estados capturados, incluindo estilos inseridos durante a execução, fontes e imagens responsivas; cada ausência detectada DEVE ser relatada.
- **FR-019:** O sistema DEVE tentar preservar conteúdo acessível de Shadow DOM e produzir representação visual de canvas quando viável, sem declarar extração estrutural de conteúdos preservados apenas como imagem.
- **FR-020:** A captura DEVE ser reaberta para validação com acesso externo bloqueado, identificando solicitações remotas remanescentes, recursos locais ausentes e erros observados.
- **FR-021:** A comparação visual DEVE usar o mesmo modo, viewport e estado da referência, produzir evidências consultáveis e indicar elementos variáveis ou não comparáveis.
- **FR-022:** O resultado DEVE distinguir processamento em andamento, captura útil sem lacunas detectadas nas verificações previstas, captura parcial e erro; o fim do processamento NÃO DEVE significar aceite ou fidelidade universal comprovada.
- **FR-023:** Resultados úteis com lacunas DEVEM ser preservados e identificados como parciais, inclusive quando a coleta termina por limite; erro DEVE ser usado quando não há conteúdo útil capturado.
- **FR-024:** Um documento que apenas reproduza erro, bloqueio ou falha de navegação NÃO DEVE ser apresentado como captura útil completa da origem.
- **FR-025:** A inclusão de páginas internas DEVE ser opcional, restrita por padrão à mesma origem HTTP/HTTPS da página inicial final e sujeita a limites de páginas, profundidade e tempo visíveis e ajustáveis antes da coleta.
- **FR-026:** Os limites iniciais DEVEM ser cinco páginas distintas incluindo a inicial, profundidade um e dez minutos de coleta por execução. Desktop e mobile da mesma URL contam como uma página e compartilham o orçamento de tempo.
- **FR-027:** Atingido um limite, a coleta NÃO DEVE iniciar novos trabalhos ou continuar buscando conteúdo; a finalização DEVE se limitar a preservar os resultados e o diagnóstico. As pendências conhecidas DEVEM aparecer no relatório.
- **FR-028:** A descoberta DEVE deduplicar URLs e evitar ciclos; a política aplicada a parâmetros e fragmentos DEVE ser explícita, sem eliminar estados ou páginas distintos silenciosamente.
- **FR-029:** Links entre páginas baixadas DEVEM funcionar na cópia offline; links não capturados DEVEM manter o destino original identificável e NÃO DEVEM ser todos convertidos para uma âncora vazia.
- **FR-030:** Cada execução DEVE produzir diagnóstico persistente em capture-report.json com identificação, URLs solicitadas e finais, modos e configurações, páginas/frames/estados, recursos encontrados/salvos/ausentes, falhas, transformações, limites e resultados da validação. Havendo conteúdo útil, o relatório DEVE acompanhar a captura; sem conteúdo útil, o diagnóstico DEVE ser consultável sem publicar uma captura apresentada como utilizável.
- **FR-031:** A interface e o terminal DEVEM apresentar caminho salvo, conclusão ou parcialidade, motivos principais e acesso às evidências persistentes; a API DEVE disponibilizar resultado equivalente sem comprometer o fluxo existente.
- **FR-032:** Os artefatos e relatórios DEVEM continuar consultáveis após expiração da sessão temporária ou reinício da aplicação.
- **FR-033:** O sistema DEVE reunir evidências técnicas para revisão; a decisão final de aceite DEVE permanecer com o usuário e NÃO DEVE ser inferida de uma pontuação ou da ausência de erro de execução.

### Key Entities

- **Capture:** execução identificada, URL inicial/final, configuração, orçamento, modos, resultado de processamento, qualidade observada e caminho persistente.
- **Captured Page:** documento associado à sua URL, profundidade, modos, originais, cópia offline e relação com as demais páginas.
- **Frame:** contexto de conteúdo vinculado à página ou a outro frame, com origem, base e condição de acesso.
- **Visual State:** estado inicial ou derivado de uma interação identificada, com contexto, HTML, screenshot e estilos associados.
- **Resource:** recurso encontrado ou utilizado, origem, dependências, arquivo local quando salvo e resultado de obtenção.
- **Style Observation:** propriedades observadas de um elemento/pseudo-elemento em um contexto e estado, separadas de tokens inferidos.
- **Capture Report:** diagnóstico persistente das realizações, faltas, transformações, limites e verificações da execução, usado como evidência para o aceite humano.

## Success Criteria

### Measurable Outcomes

- **SC-001:** Os dez itens WD-01 a WD-10 possuem correspondência explícita com requisitos, cenários e evidências da entrega; nenhum item é considerado implementado apenas pela existência desta spec.
- **SC-002:** Nas verificações controladas de preservação e tokens, 100% dos originais guardados mantêm seu conteúdo e não há alteração visual causada por colisão entre as folhas de estilo.
- **SC-003:** Os casos controlados de conteúdo tardio, srcdoc renderizado, frames aninhados e rolagem em container preservam os elementos e recursos esperados ou registram uma falha identificável; falha explícita não conta como sucesso de captura do caso.
- **SC-004:** Cada classe de estado visual prevista possui ao menos um caso controlado; todos os estados declarados capturados possuem HTML e screenshot associados, e todos os estilos extraídos possuem proveniência.
- **SC-005:** Os casos de estilos dinâmicos, dependências CSS, imagens responsivas, Shadow DOM acessível e canvas demonstram preservação do resultado esperado e identificação correta de limitações estruturais.
- **SC-006:** Na verificação controlada do modo ambos, existem resultados separados de desktop e mobile, sem sobrescrita ou duplicação indevida da contagem de páginas.
- **SC-007:** Os testes de coleta padrão não visitam páginas internas; os testes de coleta expandida respeitam cinco páginas, profundidade um e o orçamento de dez minutos, incluindo a interrupção documentada em cada limite.
- **SC-008:** Toda captura declarada validada possui registro de reabertura com rede externa bloqueada e comparação visual contextualizada; toda ausência ou falha detectada aparece no diagnóstico e influencia a classificação conforme sua relevância.
- **SC-009:** Os cenários de resultado parcial útil e ausência de conteúdo útil produzem classificações distintas, sem perda das capturas anteriores e sem publicar página de erro como captura completa.
- **SC-010:** Ao reiniciar a aplicação ou expirar a sessão, 100% dos artefatos persistidos de uma captura de teste continuam acessíveis em disco e seus relatórios permanecem legíveis.
- **SC-011:** O usuário consegue revisar os arquivos, screenshots, estilos e relatório e manifestar seu aceite. Enquanto isso não ocorrer, a entrega não é registrada como aceita, mesmo que os testes técnicos passem.

### Backlog Traceability

| Backlog item | User stories | Requirements | Outcomes |
| --- | --- | --- | --- |
| WD-01 | US1 | FR-003 a FR-005, FR-032 | SC-002, SC-010 |
| WD-02 | US1 | FR-006 e FR-007 | SC-002 |
| WD-03 | US2 | FR-008 e FR-009 | SC-003 |
| WD-04 | US2 | FR-010 e FR-011, FR-026 e FR-027 | SC-003, SC-007 |
| WD-05 | US3 | FR-002, FR-012 a FR-015 | SC-004, SC-006 |
| WD-06 | US3 | FR-016 e FR-017 | SC-004 |
| WD-07 | US4 | FR-018 e FR-019 | SC-005 |
| WD-08 | US5 | FR-020 a FR-024 | SC-008, SC-009, SC-011 |
| WD-09 | US6 | FR-025 a FR-029 | SC-007 |
| WD-10 | US1 a US6 | FR-007, FR-022 a FR-024, FR-030 a FR-033 | SC-001, SC-008 a SC-011 |

## Assumptions

- O usuário-alvo é quem utiliza o acervo local do MCP Design System para consultar e extrair referências visuais.
- Os testes controlados são verificações técnicas normais da implementação. A resposta sobre aceite humano não os dispensa nem autoriza coleta externa nesta etapa de especificação.
- Não há amostra obrigatória de cinco páginas públicas nem limiar universal de similaridade aprovado. O usuário poderá escolher páginas para sua avaliação; as evidências em sites reais devem ficar separadas das verificações controladas.
- O início da execução deve mostrar o orçamento efetivo. Para manter previsibilidade, dez minutos também é o orçamento inicial de uma execução de página única; os modos selecionados compartilham esse limite.
- A profundidade inicial é zero para a URL de entrada e um para as páginas diretamente ligadas a ela. O limite de cinco páginas inclui a inicial.
- Mesma origem significa mesmo esquema, host e porta da URL inicial após redirecionamento. Uma ampliação de escopo de domínio ou origem não está implicitamente autorizada por ativar páginas internas.
- A descoberta automática cobre as classes de controles reconhecíveis especificadas, sem prometer todas as combinações possíveis. O planejamento deve tornar os limites operacionais de exploração explícitos, mantendo o orçamento aprovado e relatando truncamentos.
- Hover só é exigido em modos em que exista; estados não aplicáveis devem ser identificados sem serem contados como capturados.
- Conteúdo útil significa referência renderizada da origem ou de parte dela que possa ser inspecionada; um arquivo vazio, uma tela de bloqueio ou uma página de erro isolada não atende esse conceito.
- Completa significa ausência de lacunas detectadas dentro do escopo e das verificações declarados; não significa que todo conteúdo possível do site foi descoberto ou que o usuário deu aceite.
- Limitações de acesso ou serialização devem ser verificadas e descritas por caso; a existência genérica de limitações técnicas não dispensa implementar os itens do backlog nem validar os casos controlados suportados.
- O registro de aceite pode usar o mecanismo de rastreabilidade existente do projeto; esta spec não exige criar uma nova interface de aprovação.

## Dependencies

- A integração atual do Website Downloader, a persistência em sites e os pontos de entrada existentes são a base desta feature.
- A constitution do projeto ainda não existe no momento da especificação. Sua ausência foi informada e não impede o sdd-specify; o sdd-plan exige sua existência.
- O planejamento definirá estrutura detalhada de artefatos, esquemas, mecanismos de captura, políticas de URLs e comparações sem substituir as decisões funcionais registradas aqui.
- Nenhuma implementação, execução de coleta externa ou aceite é realizado por este documento.

## References

- [Backlog de origem](../../../.planning/backlog.md).
- [Motor atual](../../../website_downloader/downloader.py).
- [Serviço de persistência](../../../website_downloader/service.py).
- [Fluxos existentes](../../../README.md).
- [Skill sdd-specify](../../../.agents/skills/sdd-specify/SKILL.md).
