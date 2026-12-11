# Etapas de criação e verificação

Leia ao planejar ou retomar a implementação. Execute apenas a etapa autorizada;
consulte os detalhes da etapa atual sem carregar novamente todas as fontes.

## Etapa 0 — Análise e plano

Antes de escrever HTML, apresente:

1. Inventário de todas as referências e capturas correspondentes, caminhos,
   evidências de associação e limitações.
2. Matriz comparativa com padrões de tipografia, cores, grid, espaçamento,
   navegação, hero, componentes, superfícies, bordas, sombras, imagens, ícones,
   responsividade e motion. Registre a contribuição ou o descarte de cada fonte.
3. Direção visual final, referência principal ou hierarquia proposta e resolução
   dos conflitos entre as linguagens.
4. Tokens principais, distinguindo extraídos, adaptados e novos. Justifique a
   paleta e sua aplicação com base nas referências e no contexto de uso,
   respeitando as preferências visuais informadas pelo usuário, quando houver.
5. Arquitetura do catálogo, destino da saída e recursos a reutilizar.
6. Plano em pequenas partes com critérios de verificação.

Inclua a tese visual, a composição protagonista, os papéis tipográficos, a
estratégia de imagem/grafismo e o repertório de famílias/variações previsto.
Organize a cobertura por família, variantes, estados e contextos: cada item
pertinente precisa de amostra prevista ou descarte justificado. Apresente um
esquema visual da abertura e de um trecho representativo do catálogo, incluindo
a organização estreita, sem antecipar a implementação HTML das próximas etapas.
Justifique-os pelas referências e pelo contexto. Se houver exemplo de saída,
analise o que dá qualidade à sua apresentação e o que não será transferido.
Use [direcao-e-qualidade.md](direcao-e-qualidade.md) para essa síntese; não fixe
fontes, cores ou efeitos por hábito. Planeje exemplos e documentação para que
as peças sejam vistas e comparadas sem depender de completar uma jornada.

Escreva apenas a documentação de análise e progresso nesta etapa. Solicite
aprovação antes da Etapa 1, salvo autorização explícita de execução contínua.

## Etapa 1 — Fundação

Crie a estrutura HTML semântica, `head`, fontes, reset, variáveis CSS, tokens
globais, background base, navegação e seções vazias. Prepare a base responsiva e
o tratamento de `prefers-reduced-motion`, sem implementar todos os componentes.

Confira a abertura da página, navegação por âncoras e carregamento dos recursos
disponíveis. Prepare também as relações de container, grid e espaçamento que
serão mostradas no catálogo, não só usadas internamente no CSS. Peça aprovação
para a próxima etapa quando aplicável.

## Etapa 2 — Hero

Implemente apenas a primeira dobra como demonstração da linguagem proposta:
hierarquia tipográfica forte, botões, composição de cards ou elementos
flutuantes, gradientes, luz e superfícies coerentes com a direção aprovada.
Inclua background animado e microinterações sutis quando fizerem sentido. A
presença de um efeito não substitui direção de arte: conecte tipografia,
composição e imagem/grafismo à proposta da Etapa 0.

Confira legibilidade, composição desktop/mobile, foco e redução de movimento.
Compare a abertura renderizada com as referências e o exemplo de saída, se
informado, em tamanhos equivalentes. Use a avaliação visual de
[direcao-e-qualidade.md](direcao-e-qualidade.md) nas dimensões aplicáveis: uma
abertura genérica ou sem o impacto proposto permanece um achado mesmo sem erros
de console. Entregue evidência visual e pontos em aberto antes da aprovação.
Não substitua a inspeção visual por uma descrição do código. Peça aprovação
para a próxima etapa quando aplicável.

## Etapa 3 — Tipografia e cores

Implemente as duas seções com demonstrações reais e tokens documentados.

Para tipografia, inclua:

- Famílias principal, fallback e monospace se usada.
- Estratégia de carregamento local ou CDN, conforme o projeto, e pesos
  disponíveis; prefira as fontes locais selecionadas quando adequadas.
- Escala de `h1` a `h6`, `body-lg`, `body`, `body-sm`, captions, labels e helper
  text. Para cada papel, documente família, peso numérico, tamanho,
  `line-height`, `letter-spacing` e `text-transform`.

Para cores, inclua:

- HEX, RGB, HSL, opacidades e participação em gradientes.
- Papéis `primary`, `secondary`, `accent`, `neutral`, `feedback` e `decorative`.
- Aplicações em texto, fundo, borda, hover, active e disabled.
- Pares de primeiro plano/fundo, intenção AA/AAA e resultados de contraste
  efetivamente medidos. Não afirme conformidade por aparência; verifique os
  pares usados e considere o fundo efetivo em transparências e gradientes.

Mostre primeiro a escala tipográfica e os grupos de amostras cromáticas para
comparação visual. Valores completos e medições ficam junto das famílias ou em
detalhes consultáveis, sem transformar cada cor em uma longa ficha textual.
Confira se exemplos e documentação usam os mesmos tokens. Peça aprovação para
a próxima etapa quando aplicável.

## Etapa 4 — Componentes

Implemente as famílias definidas na matriz aprovada. Considere buttons, inputs,
cards, navbars, sections, modals, badges e tooltips, além de outros tipos
pertinentes às fontes e ao uso. Justifique ausências em vez de forçar componentes
sem função. Divida em subpartes quando necessário para manter alterações pequenas.

Comece pela biblioteca de amostras comparáveis: variantes, tamanhos e estados
relevantes para o repertório aprovado. Depois demonstre sua aplicação em cenas
do produto. Reutilize as mesmas peças, sem deixar a biblioteca escondida atrás
das cenas ou concentrar toda a etapa em construir um protótipo de aplicativo.
Não há quantidade fixa de variantes; cubra as diferenças que o sistema precisa
expressar e torne-as visíveis. Explique ausências relevantes em vez de inventar
componentes ou capacidades.

Para cada componente, mostre o visual, tokens, regras de uso, responsividade,
motion e estados aplicáveis: default, hover, active, focus e disabled. Indique
quando um estado não se aplica; evite simular interatividade em elementos que
não a possuem.

Use a identidade do sistema novo em vez de exemplos genéricos. Confira teclado,
foco visível, rótulos de formulário, abertura/fechamento do modal, retorno de
foco e acesso ao conteúdo do tooltip por foco. Estados apenas ilustrados devem
ser identificados; não os apresente como comportamento implementado.

Peça aprovação para a próxima etapa quando aplicável.

## Etapa 5 — Ícones e motion

Documente e demonstre:

- Linguagem de ícones, tamanhos, stroke/fill, cores e regras de uso.
- Tokens de duração e easing, animações globais e de background e
  microinterações dos componentes.
- Comportamento de `prefers-reduced-motion`, com redução ou remoção das
  animações sem perda de conteúdo ou navegação.

Mantenha coerência de linguagem e origem dos ícones. Identifique como novos os
comportamentos propostos sem evidência nas referências. Confira a preferência
de movimento reduzido e evite motion que prejudique leitura ou desempenho.
Peça aprovação para a próxima etapa quando aplicável.

## Etapa 6 — Integração e refinamento final

Revise o conjunto e corrija:

1. Consistência visual, hierarquia, tokens, CSS duplicado e redundâncias.
2. Responsividade desktop/mobile, overflow e legibilidade.
3. Acessibilidade, teclado, foco e componentes interativos.
4. Carregamento de fontes, imagens e ícones, com caminhos relativos à saída.
5. Presença de todas as seções e correspondência com a matriz aprovada.
6. Recursos faltantes, erros de console e requisições externas acidentais.

Além desses itens técnicos, avalie as dimensões de
[direcao-e-qualidade.md](direcao-e-qualidade.md). Confronte a abertura, os
fundamentos, o repertório de componentes e a aplicação de layout com as
referências e com o exemplo de saída quando fornecido. Registre qualidade
visual, verificação técnica e aceite humano separadamente. Se houver problema
de direção, falta de variantes ou documentação dominando as amostras, explicite
e trate o problema; preencher seções e passar testes não basta para concluir a
qualidade visual. A integração deve demonstrar o sistema, sem ampliar o catálogo
para um produto completo.

Use navegador para a verificação visual e funcional quando disponível; se não
for possível, faça as verificações locais disponíveis e registre a limitação.
Não declare teste de teclado, contraste ou navegador sem executá-lo.

Conclua com links para o catálogo e o registro de progresso, verificações
realizadas e limitações remanescentes. Não considere a saída final antes desta
etapa. A aprovação humana é distinta das verificações técnicas executadas.

## Critérios comuns às etapas

- Priorize um catálogo visual de produto real, com exemplos e documentação
  coerentes entre si. Use HTML, CSS e JavaScript organizados e evite bibliotecas
  pesadas sem necessidade.
- Mantenha a paleta e a direção visual aprovadas em todas as etapas. Use
  variações, gradientes, transparências, sombras e luz quando forem coerentes
  com essa direção, sem introduzir uma preferência visual fixa da skill.
- Preserve clareza, semântica e desempenho ao refinar fundos e animações.
- Aplique correções sobre os trechos existentes em vez de gerar novamente o
  arquivo inteiro. Registre as decisões e a próxima parte no progresso.
