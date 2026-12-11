# NeoStudy — revisão da direção visual

07/12/2026 · Revisão 0-R1 aprovada · Etapas 1–6 aplicadas e verificadas.

**Recomendação: manter a fundação técnica, substituir o roxo dominante por ciano sobre azul-noite e organizar os exemplos do sistema em criar, descobrir e aprender.** A direção vem das referências e do contexto do produto, sem preferência cromática herdada da skill.

Esta revisão reabriu as decisões visuais da Etapa 0 e foi aprovada pelo usuário com “aprovo”. O [catálogo final](design_system.html) aplica a direção à fundação, ao hero, aos componentes e à composição integrada. O [registro de referências e progresso](referencias-e-progresso.md) contém as verificações por etapa e preserva o histórico. A verificação técnica final foi concluída; a avaliação visual do usuário é distinta dessa verificação.

## 1. Contexto que orienta a revisão

Informação fornecida pelo usuário: o NeoStudy é um sistema agêntico que cria cursos e pretende oferecer uma experiência inspirada nos grandes streamings.

Isso estabelece dois objetivos de design: tornar a criação de um curso compreensível e oferecer descoberta/continuidade de aprendizado. Não estabelece preferência pessoal por roxo, ciano ou tema escuro. Também não confirma recursos específicos de produto, integrações, formatos de aula, prazos de geração ou capacidade de publicar cursos.

Os exemplos abaixo são propostas de demonstração para o catálogo. Não constituem implementação do produto, levantamento funcional completo ou prova de funcionamento de agentes.

## 2. Estado encontrado na revisão 0-R1 e achados

O arquivo `design_system.html` foi reinspecionado no navegador a 1440×1000 e 390×844. Foram conferidos também o CSS, a estrutura e o registro da Etapa 1.

| Prioridade | Achado | Evidência e consequência | Tratamento |
| --- | --- | --- | --- |
| Alta | A justificativa inicial do roxo dependia do antigo padrão da skill | A versão 1 escolheu `--ns-primary: #7933FF`; a skill foi corrigida para não definir preferências. A presença desse roxo na DataCamp não exige promovê-lo a cor dominante | Reavaliar a paleta por papel, contexto e contraste; retirar o padrão antigo da justificativa vigente |
| Alta | A síntese descrevia principalmente uma biblioteca de conteúdo | O plano dava protagonismo a hero cinematográfico, cards e trilhos, enquanto a criação por agentes não tinha demonstração própria | Incluir criação a partir de objetivo, prévia de estrutura e estados compreensíveis nas futuras demonstrações |
| Média | O escuro estava previsto para todas as situações | A arquitetura da versão 1 não diferenciava descoberta de leitura prolongada | Manter biblioteca escura como proposta e acrescentar superfície de leitura clara ao repertório, sem exigir tema claro global |
| Média | Os componentes previstos eram genéricos | Buttons, inputs e cards estavam listados, mas sem uma matriz de uso para criação, curso em preparação e continuidade | Definir contextos e estados antes da Etapa 4; acompanhar estados por texto e ação possível |
| Média | O catálogo poderia ser confundido com a interface final do produto | Os exemplos educacionais ainda não existem e o único título inicial é “Design system” | Manter navegação técnica do catálogo; mostrar as jornadas dentro de exemplos identificados, sem convertê-lo em um produto funcional |

O HTML tem sete regiões e seis recipientes de demonstração vazios. Isso é **escopo planejado da Etapa 1**, não defeito de uma entrega final. A fundação mantém fontes Roboto 400/500/700 carregadas, destinos de âncoras válidos e recursos apenas locais. A ausência de overflow foi reconfirmada no viewport mobile atual. Os testes de teclado e das demais larguras da Etapa 1 permanecem evidência histórica; não foram repetidos integralmente nesta revisão sem alterações de código.

## 3. Referências e limites reconfirmados

As quatro referências continuam selecionadas. Os SHA256 dos quatro catálogos são os mesmos registrados na Etapa 0; nenhuma fonte foi substituída.

| Referência | Fonte confrontada novamente | Uso e limite |
| --- | --- | --- |
| Prime Video | `design-system/original/prime-video/{design-system.html,index.html}`; origem canônica `/tv`; CSS de links contendo `#4CD2FF` | Catálogo e site legado aceitos anteriormente. O ciano aparece como declaração CSS em ambos; isso não comprova que ele seja a cor oficial principal nem que estivesse visível em todo estado |
| Netflix | `design-system/original/netflix/{design-system.html,index.html}`; origem canônica `/browse/genre/83`; vermelho `#E50914` declarado | Reaproveitar hierarquia e ritmo; manter as limitações de imagens/estados do legado. Não usar o portal `media.netflix.com` como substituto |
| FIAP | Relatório, tokens e componentes da captura `791e2677-00a0-4f3f-8596-9522f690c1cc`; imagens desktop/mobile e estado desktop `s0002` | Associação por ID continua válida, com captura parcial. Composição e luz variam entre quadros; não assumir vídeo/motion funcional pela imagem |
| DataCamp | Relatório, hero `e793138b709a72d0b5cd2cb1`, card `d5a067f506532c40cda6ecde` e captura `0ad8b484-fa08-4cd3-9cdd-ccdfa534c7b8` | Associação por ID confirmada; cobertura efetiva apenas mobile. Organização por objetivo e prioridade dos CTAs têm evidência; criação por agentes é proposta nova |

As imagens de consulta FIAP/DataCamp foram reabertas e confrontadas com seus arquivos de origem já registrados. As inspeções visuais dos sites legados da primeira análise continuam válidas para as mesmas fontes, cujos hashes foram reconfirmados; não foram refeitas todas as navegações dos sites nesta revisão.

## 4. Hierarquia de influência revisada

1. **DataCamp — clareza do aprendizado:** orientar a organização por objetivo, resultado e próximos passos. A criação agêntica é uma extensão nova, sem atribuí-la à referência.
2. **Prime Video — biblioteca e navegação:** orientar capas, organização de coleções, contexto do conteúdo e ações visíveis.
3. **Netflix — continuidade e ritmo:** orientar destaque do conteúdo, títulos diretos, hierarquia de ações e economia de elementos. “Continuar aprendendo” é uma adaptação proposta para o domínio educacional.
4. **FIAP — expressão tecnológica:** orientar composição assimétrica, linhas e contraste de escala. Sua intensidade promocional será contida durante tarefas e leitura.

Não há contribuição cromática obrigatória de cada marca. Vermelho Netflix, magenta FIAP e roxo DataCamp podem ser descartados da paleta funcional, preservando contribuições estruturais dessas referências.

## 5. Matriz de síntese revisada

As referências e contextos da seção 3 e do inventário original fundamentam as observações. A última coluna registra a síntese aprovada; a fundação foi aplicada em 1-R1 e as demonstrações serão construídas nas próximas etapas.

| Padrão | Prime Video | Netflix | FIAP | DataCamp | Síntese proposta |
| --- | --- | --- | --- | --- | --- |
| Tipografia | Títulos densos e metadados compactos | Títulos fortes e texto de apoio curto | Geometria e contraste de escala; Roboto local disponível | Corpo legível e objetivos em destaque | Manter Roboto 400/500/700; display expressivo só em abertura/capas, títulos menores no trabalho e leitura 18 px/1,7 |
| Cores | Preto azulado e ciano declarado | Preto/carvão e vermelho declarado | Preto, magenta e cinzas frios | Navy, verde e painel branco observados no mobile | Azul-noite e ciano para ações; verde semântico para progresso; neutros para estrutura. Retirar roxo como dominante |
| Grid | Trilhos e composição ampla | Destaque de conteúdo e coleções | Hero assimétrico | Empilhamento mobile por objetivo | Preservar grid técnico 12/6/1; usar trilho para retomada e grid legível para comparação |
| Espaçamento | Margens fluidas e grupos de cards | Ritmo entre coleções | Respiro editorial amplo | Agrupamento de título, benefício e CTA | Manter escala de 4 px; diferenciar respiro de vitrine e densidade do editor; evitar grandes vazios entre controles relacionados |
| Navegação | Categorias e utilitários separados | Entrada com ação clara | Navegação desktop/mobile distinta | Menu compacto e ações hierarquizadas | Preservar âncoras técnicas do catálogo; demonstrar Descobrir, Meu aprendizado e Criar curso como exemplos de produto, sem criar rotas reais |
| Hero | Imersão e contexto de conteúdo | Mensagem e CTA principal diretos | Assimetria e direção visual | Objetivo e próxima ação claros | Após revisão 2-R1: conversa com Neo → percurso aberto; entrada livre e ação “Enviar”. Demos identificadas e com comportamento local explícito |
| Componentes | Cards, badges e controles | Cards de conteúdo e ações | Campos e CTAs outline | Cards por objetivo e formulários claros | Aplicar os componentes a objetivo de estudo, plano revisável, curso em preparação, retomada e aula. Os estados agênticos são novos |
| Superfícies | Painéis escuros por profundidade | Camadas de carvão | Contraste com mídia | Navy com áreas claras de formulário | Biblioteca escura; espaço de criação com hierarquia opaca; superfície clara opcional para leitura, com tokens próprios |
| Bordas | Diferenciação de controles e mídia | Cards e controles arredondados | Contornos precisos | Raios funcionais variados | Manter 8/12/20 px por papel; borda de controle distinta de separador decorativo |
| Sombras | Elevação de conteúdo | Profundidade discreta | Linhas/luz expressivas | Separação de painel e fundo | Sombra apenas onde comunica sobreposição; sem brilho permanente em formulário ou texto |
| Imagens | Capas contextualizam descoberta | Pôsteres tornam coleções reconhecíveis | Mídia abstrata e composição tecnológica | Visuais ligados a objetivos | Miniaturas novas baseadas em assunto e percurso; não transportar pôsteres/logos das marcas. Futuras fotos/ilustrações devem ter origem registrada |
| Ícones | Play, adicionar, navegação | Ações compactas | Setas e linhas finas | Busca, categorias e formulário | Família única; play só quando houver mídia, ícones de leitura/prática conforme o exemplo; sem prometer que toda aula seja vídeo |
| Responsividade | Declarações legadas com lacunas | Reflow legado incompleto | Desktop/mobile capturados | Mobile comprovado | Conteúdo principal e próxima ação disponíveis a 360 px; criação empilhada; nenhuma ação essencial apenas no hover |
| Motion | Transições e zoom declarados | Mudanças de fundo e controles | Quadros e transições declaradas | Estados limitados na captura | Movimento vinculado à ação ou atualização de estado; sem progresso percentual fictício, autoplay de aulas ou animação longa na leitura |

## 6. Paleta revisada por papel

**Direção aprovada:** catálogo de aprendizado em azul-noite, com ação ciano e identidade por conteúdo/percursos. O escuro é recomendado pela contribuição conjunta dos streamings e da DataCamp, não por ser obrigatório na skill ou por o produto usar agentes.

| Token | Versão 1 | Direção aprovada R1 | Origem e aplicação |
| --- | --- | --- | --- |
| `--ns-bg` | `#09090F` | `#080D16` | Novo, adaptado dos fundos frios Prime/DataCamp; biblioteca |
| `--ns-surface` | `#14131D` | `#111B29` | Novo; conteúdo e campos |
| `--ns-surface-raised` | `#1E1B2B` | `#192637` | Novo; overlays e painéis elevados |
| `--ns-primary` | `#7933FF` | `#4CD2FF` | Valor declarado no catálogo e CSS da página Prime; papel principal novo no NeoStudy |
| `--ns-primary-hover` | `#6825E5` | `#72DEFF` | Novo; hover |
| `--ns-primary-active` | inexistente | `#24BDEB` | Novo; active |
| `--ns-on-primary` | inexistente | `#080D16` | Novo; texto/ícone escuro sobre botão ciano |
| `--ns-secondary` | `#67E8F9` | `#192637` | Novo papel: superfície de ação secundária, sem segunda cor de marca |
| `--ns-on-secondary` | inexistente | `#F4F7FA` | Novo; texto/ícone sobre ação secundária |
| `--ns-accent` | `#C4B5FD` | `#4CD2FF` | Links/foco no contexto escuro; o papel não exige nova cor concorrente |
| `--ns-text` | `#F6F5FA` | `#F4F7FA` | Novo; texto principal |
| `--ns-text-muted` | `#B8B5C7` | `#B0BDCC` | Novo; texto secundário |
| `--ns-border` | `#2C2B3A` | `#29394D` | Novo; separador decorativo |
| `--ns-control-border` | `#777187` | `#61748C` | Novo; contorno de controles, não fundo de botão com texto branco |
| `--ns-success` | `#37F1A3` | `#03EF62` | Verde DataCamp observado; progresso concluído, acompanhado de texto/ícone |
| `--ns-warning` | `#FFD62C` | manter | Valor do catálogo Prime; atenção |
| `--ns-danger` | `#FF667D` | manter | Proposta semântica existente; erro |
| `--ns-reading-bg` | inexistente | `#F5F3ED` | Novo; demonstração de leitura clara |
| `--ns-reading-text` | inexistente | `#232A34` | Novo; texto no contexto claro |
| `--ns-reading-link` | inexistente | `#00647D` | Novo; link legível no contexto claro, acompanhado de sublinhado |

`--ns-gradient-primary` e `--ns-primary-deep` foram removidos na 1-R1. `::selection` usa ciano com texto escuro, por tokens próprios. A ação principal terá preenchimento sólido e `on-primary` escuro; o botão completo será demonstrado nas próximas etapas. A direção não exige segunda cor de marca.

### Contraste preliminar medido nesta revisão

Razões calculadas para cores sólidas opacas, pela luminância relativa sRGB. As medições sustentam estes pares; não certificam componentes ou fundos compostos ainda não implementados.

| Primeiro plano / fundo | Razão | Uso previsto |
| --- | --- | --- |
| `#F4F7FA / #080D16` | 18,09:1 | texto principal escuro |
| `#B0BDCC / #111B29` | 9,07:1 | texto secundário |
| `#080D16 / #4CD2FF` | 11,09:1 | CTA primary |
| `#080D16 / #72DEFF` | 12,61:1 | CTA hover |
| `#080D16 / #24BDEB` | 8,85:1 | CTA active |
| `#4CD2FF / #111B29` | 9,87:1 | link/foco sobre superfície escura |
| `#61748C / #111B29` | 3,62:1 | borda de controle, não texto normal |
| `#232A34 / #F5F3ED` | 13,03:1 | texto de leitura |
| `#00647D / #F5F3ED` | 6,07:1 | link no contexto claro |
| `#080D16 / #03EF62` | 12,53:1 | badge de conclusão |

O par `#F4F7FA / #61748C` atingiu apenas 4,45:1 e foi excluído do uso como texto normal. Disabled, erro, transparências, indicador de foco contra todos os vizinhos e superfície elevada serão verificados nas etapas de aplicação.

## 7. Aplicação ao produto nos exemplos do catálogo

| Momento | Demonstração proposta | Componentes e estados necessários |
| --- | --- | --- |
| Criar | Objetivo de estudo → prévia da estrutura → revisão pelo usuário | Campo com label/helper, CTA, esqueleto de módulos, editar objetivo, cancelar; preparar, revisar, pronto e erro recuperável. Sem duração estimada ou percentual inventado |
| Descobrir/retomar | Curso em destaque, coleção por objetivo e continuar de onde parou | Card com título, resultado, nível/duração quando disponíveis, progresso textual; nova criação e retomada com prioridades distintas |
| Aprender | Conteúdo da aula, prática e próximo passo | Coluna de leitura até 68 caracteres, navegação de módulos e conclusão; mídia conforme disponível, sem pressupor vídeo em todos os cursos |

Comportamentos novos devem ser identificados como propostas. A interface deve resumir o que está sendo preparado e o que o usuário pode fazer, sem expor detalhes de orquestração que não ajudem uma decisão. Ação de cancelar, revisar ou tentar novamente só será apresentada como funcional se a demonstração local realmente a implementar.

O hero da Etapa 2 demonstra o primeiro momento. As Etapas 4 e 6 integram os três contextos usando os mesmos tokens e componentes. O menu principal do catálogo continua navegando para Tipografia, Cores e Componentes; menus de produto aparecem apenas nos exemplos.

## 8. O que preservar e o que alterar

**Preservar:** fontes locais verificadas, reset, estrutura semântica, skip link, menu compacto, foco/âncoras, reduced-motion, utilitário de grid, escala de espaçamento e organização incremental.

**Aplicado à fundação 1-R1:** paleta e seus papéis, fundos por tokens, foco/seleção/wordmark, remoção do gradiente violeta de ação, acréscimo de `on-primary` e primitivas do contexto de leitura. O hero demonstra conversa e criação de percurso desde a revisão 2-R1.

**Ajustar a tipografia por contexto:** a proposta inicial de display de até 64 px/40 px foi ampliada na revisão 2-R1 para até 80 px no desktop e 44–56 px no mobile, respondendo ao pedido do usuário por mais impacto no hero. Títulos das seções técnicas em 32 px/28 px; títulos de cards em 20–24 px; leitura em 18 px/1,7. São medidas novas propostas, com fonte local preservada; quebras da abertura verificadas no conteúdo atual.

## 9. Plano e aprovação

1. **0-R1 — revisão atual:** inventário/associações preservados, direção e matriz revistas, contraste preliminar calculado e proposta documentada.
2. **1-R1 — aplicar à fundação:** alterar apenas tokens e usos afetados; verificar abertura local, fontes, navegação/foco, contraste efetivo e desktop/mobile. Não reescrever o HTML completo.
3. **Etapa 2 — hero:** composição objetivo → estrutura de curso; demonstração local identificada; inspeção desktop/mobile e reduced-motion.
4. **Etapas 3–6:** manter a sequência aprovada, acrescentando espécimes dos contextos de criação, biblioteca e leitura e os estados definidos acima.

**Estado:** direção aprovada pelo usuário com “aprovo”; fundação 1-R1, hero 2-R1 e Etapas 3–6 implementados e verificados, com autorizações próprias. Quinze papéis tipográficos, 25 tokens sólidos e 23 pares de contraste documentados. Componentes em biblioteca, conversa e aula; oito ícones SVG compartilhados; seis durações, easing e reprodução manual de luz/percurso. O hero abre a revisão e a aula do mesmo percurso, inclusive após pedir mais prática. A composição final retoma o módulo atual com progresso marcado pelo usuário. A verificação final reúne 106 cenários locais no mesmo SHA. Os exemplos permanecem locais, sem geração real, persistência ou publicação. Nenhuma etapa de implementação do catálogo permanece pendente; a entrega está disponível para avaliação humana.

O fluxo de [design-system-compose](../../../.agents/skills/design-system-compose/SKILL.md) exige: “pare ao fim da Etapa 0 e das Etapas 1 a 5 para aprovação da próxima”. A proposta foi entregue antes da aplicação; as etapas receberam autorizações próprias. A solicitação do usuário para avançar à “Etapa 6 — Integração e revisão final” autorizou a entrega final, sem autorizar publicação ou integração com provedores.

Integridade histórica: SHA256 do HTML antes da 1-R1: `b69280809314b486b89a6345b8327976a99702c14be9be69415da1fbb08585e0`. SHA256 após a aplicação: `3500bd2caf2a3a9ba059afbe32766c4c027080e29e4bbf08c59874ae5a8d3ab3`.

SHA256 após a Etapa 2: `763fc8558242379f7a60c66379ec0d3c197aefbe67f6c93bae309a262ae7da95`.

SHA256 após a revisão 2-R1: `82476244bc4c557d5b637be8c8047447495876a94dd6bd87f6d5c1dd65746a7a`. Detalhes e verificações na seção 14 de [referências e progresso](referencias-e-progresso.md).

SHA256 após a Etapa 3: `4cd6abdd206bd208af9f45c536e7823320f9c51278d7e4422d32acfe69d2046f`. Verificações e limitações na seção 15 de [referências e progresso](referencias-e-progresso.md).

SHA256 após a Etapa 4: `dd3ffe9b841d82c202c9bd2ff67f51c4daecc0eb1012d9cef604e92cec765464`. Verificações e limitações na seção 16 de [referências e progresso](referencias-e-progresso.md).

SHA256 após a Etapa 5: `5639ebf3a0cd0cd6eb31f70c1928d7aa4dcf624e7595e8a6328a8c4a4295b7ba`. Verificações e limitações na seção 17 de [referências e progresso](referencias-e-progresso.md).

SHA256 final após a Etapa 6 (168.753 bytes): `1c1e16a492337e86bd5799b4fc19042b36d707d5dbf67646d4748449b8b7c290`. Integração, 106 verificações locais, evidências visuais e limitações na seção 18 de [referências e progresso](referencias-e-progresso.md). O fluxo conversa → revisão → aula preserva o refinamento de prática; a retomada reflete apenas atividade explícita da sessão. A saída final é o catálogo HTML demonstrativo, sem execução de agentes ou publicação.
