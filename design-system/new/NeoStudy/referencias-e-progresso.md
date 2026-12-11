# NeoStudy — referências e progresso

Data da análise: 07/12/2026 · America/Sao_Paulo. Raiz: `J:/MCP Design System`.

**Etapa atual: 6 — Integração e revisão final concluídas e verificadas. Catálogo entregue para avaliação do usuário.**
[Abrir o catálogo final](design_system.html). Hero com conversa, revisão e aula conectados, [tipografia](design_system.html#tipografia), [cores](design_system.html#cores), [componentes](design_system.html#componentes), [ícones](design_system.html#icones), [movimento](design_system.html#movimento) e [composição com retomada](design_system.html#composicao) na [direção visual aprovada](revisao-direcao-visual.md).

As seções 3–5 abaixo registram a direção histórica da versão 1. A direção vigente é a revisão 0-R1, aprovada pelo usuário com “aprovo” e aplicada em 1-R1; as verificações da fundação estão na seção 12, o hero nas seções 13–14, a Etapa 3 na seção 15, os componentes na seção 16, os ícones/movimento na seção 17 e a entrega final na seção 18. Os estados ao fim das entregas anteriores são históricos; o estado vigente está neste cabeçalho e no plano abaixo.

## 1. Escopo e decisões já confirmadas

- Seleção: `prime-video`, `netflix`, `fiap.com.br` e `datacamp.com`, todos em `design-system/original/`.
- Nome e destino escolhidos pelo usuário: **NeoStudy**, em `design-system/new/NeoStudy/`.
- O usuário aprovou usar os `index.html` que acompanham os catálogos legados de Prime Video e Netflix como fontes baixadas, com as limitações de associação e cobertura descritas abaixo.
- A direção, a hierarquia da seção 4, os tokens e o plano foram aprovados pelo usuário com “siga”, após a entrega da Etapa 0.
- Direção aprovada na versão 1: escura e cinematográfica, com roxo dominante e Roboto local; Prime Video como referência estrutural principal. Essa escolha foi reaberta na revisão 0-R1, após a remoção de preferências visuais fixas da skill.
- Contexto acrescentado pelo usuário: sistema agêntico que cria cursos com experiência inspirada nos grandes streamings. A revisão propõe exemplos de criação, descoberta/retomada e aprendizado; não presume aprovação de funcionalidades específicas.
- Aprovação da revisão: “aprovo”, autorizando aplicar à fundação a direção azul-noite/ciano, os papéis de cor e os ajustes de tipografia. Etapa 1-R1 executada.
- Autorização da Etapa 2: “pode seguir para etapa 2”, reiterada por “siga para etapa 2”. Hero implementado e verificado; sem autorização de execução contínua.
- Não há autorização de execução contínua. As Etapas 1 a 5 exigem aprovação da próxima etapa.
- O destino não existia na inspeção inicial. Nenhuma saída existente foi substituída.

## 2. Inventário, associação e qualidade das fontes

Os catálogos são extrações locais para estudo; não são tratados como documentação oficial das marcas. **Observado** significa encontrado em contexto capturado; **declarado** significa presente no CSS; **inferido** é uma leitura analítica; **novo/adaptado** identifica proposta do NeoStudy.

### Prime Video — fonte legada aceita

- **P1:** [catálogo](../../original/prime-video/design-system.html), 77.674 bytes; contém tipografia, cores, componentes, layout, motion e ícones. Possui `assets/`, sem `tokens.css`, `tokens.json`, `ds-components/` ou `generation-report.json`.
- **P2:** [site baixado junto ao catálogo](../../original/prime-video/index.html), 17.814.613 bytes. `canonical` e `og:url` apontam para `https://www.primevideo.com/tv`. O catálogo e esse HTML compartilham 27 referências de assets, entre 43 referências encontradas no catálogo, incluindo imagens e folhas CSS.
- Associação legada por página, origem e recursos compartilhados; **sem capture_id e sem prova da captura exata que originou o catálogo**. Uso explicitamente aceito pelo usuário.
- Candidatos em `sites/`, não adotados automaticamente: `primevideo.com_tv-both`, ID `23e858b9-02f5-4ab4-8dbe-a329db6d3df2`, e `primevideo.com_tv-both-2`, ID `68c28b5d-b08b-4bd2-936e-5ccbc724dd21`. Mesma origem não permite escolher entre eles por recência.
- Reabertura do site legado: estrutura e textos visíveis, mas várias imagens aparecem como placeholders; erros de recursos e hidratação. Isso limita a confirmação da composição fotográfica original.
- O catálogo foi visto em desktop e a 390 px; apresenta navegação cortada/overflow e sobreposição no topo em mobile. Essa reabertura **não prova uma captura mobile do site de origem**.

### Netflix — fonte legada aceita

- **N1:** [catálogo](../../original/netflix/design-system.html), 86.492 bytes; contém tipografia, superfícies, componentes, layout e motion. Possui `assets/`, sem relatório de geração ou arquivos de tokens separados.
- **N2:** [site baixado junto ao catálogo](../../original/netflix/index.html), 1.733.313 bytes. Título `TV Shows | Netflix Official Site`; `canonical` e `og:url`: `https://www.netflix.com/browse/genre/83`.
- O catálogo declara Netflix Sans e padrões de apresentação da página; ambos referenciam o logo local `Netflix_Logo_PMS_cf7f6b1dde8f.png`. Associação por origem/contexto e recursos é **limitada, sem identificador de geração**, aceita pelo usuário.
- `sites/media.netflix.com-both`, ID `a1611bc3-6db0-457b-9d0a-dbbff394032a`, tem origem `https://media.netflix.com/` e final `/en/`: é o portal de imprensa. **Não corresponde a N2 e não integra a síntese.**
- Na reabertura de N2, imagens do hero e dos cards estavam ausentes; tipografia, formulário, CTAs, trilhos e superfícies continuaram visíveis. N1 também mostrou fundo sem fotografia e navegação cortada em mobile.
- Desktop/mobile do site original e comportamento real de seus componentes não estão certificados por esses arquivos legados.

### FIAP — associação por identificador confirmada

- **F1:** [catálogo](../../original/fiap.com.br/design-system.html), `tokens.css`, `tokens.json`, `generation-report.json`, `ds-components/` e `ds-assets/` presentes.
- **F2:** [captura](../../../sites/fiap.com.br-both/capture.json). `source.source_id` do relatório = `capture_id`: **`791e2677-00a0-4f3f-8596-9522f690c1cc`**. `source.origin_url` e `url`: `https://www.fiap.com.br/`.
- **F3:** `sites/fiap.com.br-both/{originals/documents,rendered,pages,visual}/p0001/{desktop,mobile}/initial/d0001.html`, [screenshot desktop](../../../sites/fiap.com.br-both/screenshots/p0001/desktop/initial-source.png) e [mobile](../../../sites/fiap.com.br-both/screenshots/p0001/mobile/initial-source.png).
- **F4:** `sites/fiap.com.br-both/analysis/styles.json` traz observações; `analysis/tokens.json` traz agrupamentos inferidos, explicitamente distintos de CSS oficial. O catálogo contém 116 componentes e 62 contextos; essas quantidades não equivalem a cobertura integral.
- **F5:** componentes consultados: hero `d2cd0156f67f84d886938630`, card `636154b4bd58fb7794d9267a`, botão `85a19fa8e6937c50760c528f` e input `b490e43950fcaf335d315980`, em `ds-components/<id>/example.{html,css}` e no relatório.
- Captura e geração com status `partial`. A captura terminou por `time_limit`; validação offline da captura `not_run`. A validação de componentes da geração também registra diferenças visuais e dimensionais.
- Imagens inicial desktop/mobile e estado desktop `s0002` inspecionados. O screenshot inicial desktop mostra um quadro claro de vídeo; o estado posterior e a reabertura mostram feixes magenta sobre preto. A orientação visual considera ambos, sem assumir fundo escuro permanente no original.
- O mobile original capturado mostra composição promocional magenta; na reabertura offline o fundo do hero ficou preto/ausente. O screenshot capturado orienta essa comparação; o HTML reaberto não o substitui.
- Hover/focus desktop têm estados registrados; imagens estáticas não comprovam a transição ou o funcionamento completo dos menus.

### DataCamp — associação confirmada, cobertura efetiva mobile

- **D1:** [catálogo](../../original/datacamp.com/design-system.html), `tokens.css`, `tokens.json`, `generation-report.json`, `ds-components/` e `ds-assets/` presentes.
- **D2:** [captura](../../../sites/datacamp.com-both/capture.json). `source.source_id` = `capture_id`: **`0ad8b484-fa08-4cd3-9cdd-ccdfa534c7b8`**. Origem solicitada `https://www.datacamp.com/`; a URL final do relatório contém parâmetro de desafio Cloudflare no mesmo domínio. O identificador confirma a associação apesar dessa diferença de URL.
- **D3:** `sites/datacamp.com-both/{originals/documents,rendered,pages,visual}/p0001/mobile/initial/d0001.html`, [screenshot de origem](../../../sites/datacamp.com-both/screenshots/p0001/mobile/initial-source.png), screenshot offline e diff do mesmo contexto.
- **D4:** `analysis/styles.json` contém observações; `analysis/tokens.json` contém agrupamentos inferidos. O relatório de geração registra 85 componentes e 2 contextos, todos derivados da cobertura disponível.
- **D5:** hero `e793138b709a72d0b5cd2cb1`, card educacional `d5a067f506532c40cda6ecde` e botão `9a2285431b49af66cd09ce58`, em `ds-components/<id>/example.{html,css}` e no relatório.
- Embora a pasta e a solicitação digam `both`, o relatório contém **apenas modo mobile**. Captura/geração parciais; parada por `state_limit`; tentativas de focus registradas como falhas. Não há prova de desktop, menus abertos ou estados funcionais completos.
- O screenshot e a reabertura mobile mostram hero navy, CTA verde, alternativa branca e painel de cadastro claro; cards e CTAs organizam objetivos de aprendizado.
- Na reabertura `file://`, fontes externas ao documento e símbolos SVG tiveram restrições de origem; há diferenças entre a imagem capturada e a reabertura. A apresentação branca/azul do catálogo D1 e seu fundo ampliado são escolhas de apresentação da extração, não a paleta predominante do site D3.
- `sites/datacamp.com` é outra captura legada, sem o ID correspondente. Não foi adotada para suprir desktop.

## 3. Matriz comparativa e decisões aprovadas

As referências P/N/F/D remetem aos arquivos e contextos identificados acima. Valores declarados não são promovidos a observados sem evidência de uso. Os itens da última coluna foram aprovados na passagem para a Etapa 1.

| Padrão | Prime Video | Netflix | FIAP | DataCamp | Decisão e aplicação no NeoStudy |
| --- | --- | --- | --- | --- | --- |
| Tipografia | Ember, pesos 100/400/700/900; títulos fortes e metadados compactos em P1/P2 | Netflix Sans, títulos bold e corpo regular em N1/N2 | Gotham HTF e Roboto em F1/F4; expressividade geométrica | Studio Feixen Sans, corpo 16/24 e títulos 40 px no contexto mobile em D4/D5 | **Adaptar:** Roboto local 400/500/700; títulos amplos e corpo legível. Não combinar quatro famílias. |
| Cores | Base `#00050D`, superfícies frias e azul de ação em P1; fundo escuro visível em P2 | Preto/carvão, branco e ação vermelha em N1/N2 | Preto, `#0E0F10`, magenta `#ED145B` em F4/F5; mídia também clara em F3 | Navy `#05192D`, verde `#03EF62`; roxo `#7933FF` declarado e observado em D1/D4 | **Adaptar:** base preta com matiz violeta; **herdar valor** `#7933FF` para ação. Descartar azul/vermelho/magenta/verde como quatro marcas concorrentes. |
| Grid | Trilhos horizontais, hero largo e margens fluidas em P2; `4vw` documentado em P1 | Trilhos de pôsteres e hero dentro de contêiner em N2 | Hero assimétrico e painel lateral em F3/F5 | Empilhamento mobile e agrupamentos por objetivo em D3/D5 | **Adaptar:** grid 12/6/1 colunas por largura, hero 7+5 no desktop; trilhos opcionais acessíveis e grids normais no restante. Medidas novas. |
| Espaçamento | Escala 4–32 px documentada em P1 | Gaps curtos entre cards e respiro entre grupos em N1/N2 | Áreas amplas com gaps observados de 8/18/40 px em F4 | Gaps 12/16/24 e 48×16 px em D4 | **Adaptar:** escala única de 4 px; 24 px entre cards, 64–112 px entre seções. Sem média automática das fontes. |
| Navegação | Categorias, estado selecionado e utilitários separados em P2 | Marca e CTA de entrada simples no topo de N2 | Links desktop, menu compacto mobile em F3 | Marca, busca, idioma e menu compacto em D3 | **Herdar estrutura de P2; adaptar:** uma única barra NeoStudy; navegação do catálogo por âncoras e menu mobile acessível. Descartar duplicação das barras de catálogo e site. |
| Hero | Área imersiva, texto à esquerda, metadados, CTA e overlay em P1/P2 | Proposta curta, CTA principal e gradientes em N2 | Assimetria e luz direcional; grande tipografia em F3/F5 | Mensagem de aprendizado, hierarquia de CTAs e formulário em D3 | **Adaptar:** mensagem curta à esquerda; painel demonstrativo de aprendizado à direita, luz violeta direcional e transição escura para o conteúdo. Sem formulário de cadastro obrigatório no hero do catálogo. |
| Componentes | Cards, botões, badges e controles compactos em P1/P2 | Cards de conteúdo, input, CTA e botões circulares em N1/N2 | CTA outline, campos transparentes e grupos editoriais em F5 | CTAs por prioridade, cards por objetivo e accordions em D5 | **Adaptar:** cards de curso/trilha demonstrativos, progresso e metadados; implementar buttons, inputs, navbars, sections, modal, badges e tooltips. Modal/tooltip completos são propostas novas, não comportamentos comprovados das fontes. |
| Superfícies | Painéis escuros translúcidos em P1 | Camadas de carvão, bordas arredondadas e fundo difuso em N1/N2 | Preto e linhas contrastantes; painel sobre mídia em F3 | Navy com painéis claros em D3 | **Adaptar:** três níveis escuros opacos; translucidez reservada à navegação/decoração. Painel claro apenas em demonstração que o justifique, sem alternância arbitrária de tema. |
| Bordas e raios | Controles arredondados; pills variam por contexto em P1 | Pills de CTA e cards arredondados em N1/N2 | Raio observado 0 px e contornos magenta em F4/F5 | Raios observados 4/8/12/24 e pill em D4 | **Resolver conflito:** 8 px para controles, 12 px para cards, 20 px para painel hero, pill só em badges e filtros. Evitar extremos quadrado/pill em todo componente. |
| Sombras | Elevação no hover e sombra de card declaradas em P1 | Profundidade por fundos difusos e gradientes em N1 | Contorno/luz mais fortes que sombras em F3/F5 | Sombras declaradas em D1; painéis contrastantes em D3 | **Adaptar:** elevação escura para overlays; linhas para separação; brilho roxo decorativo contido no hero. Sem glow em todos os componentes. |
| Imagens | Fotografia/posters contextualizam conteúdo em P1; P2 tem lacunas offline | Pôsteres e hero previstos, com recursos ausentes em N2 | Mídia abstrata e vídeo com quadros distintos em F3 | Ilustrações e conteúdo por objetivo em D3/D5 | **Herdar o princípio, descartar assets de marca:** miniaturas abstratas novas em CSS/SVG e conteúdo demonstrativo, sem pôsteres de séries, logos ou campanhas das marcas. |
| Ícones | Play, adicionar, setas e controles de player em P1 | Chevrons e ações compactas em N1/N2 | Linhas finas, menu e setas em F3/F5 | Busca, menu, email e categorias em D3/D5 | **Adaptar:** família única de SVGs novos em linha, 20/24 px, stroke 1,75, sem misturar logos sociais e pictogramas de marcas. |
| Responsividade | Breakpoints declarados em P1; catálogo mostrou corte no topo | Reflow de N1 mostra navegação cortada e ações empilhadas | Fonte contém desktop e mobile; captura mobile difere da reabertura em F3 | Somente mobile comprovado em D2/D3 | **Novo:** testar 360/390/768/1024/1440 px; navegação compacta, hero empilhado e nenhum overflow global. Reflow local das referências não certifica os sites originais. |
| Motion | `scale(1.25)`, 300 ms e curva `cubic-bezier(.4,0,0,1)` declarados em P1 | Transições de fundo e controles declaradas em N1 | Transições 0,3 s no botão F5; estados estáticos e quadros de vídeo em F3 | CSS contém animações, mas estados de focus falharam em D2 | **Adaptar/novo:** durações 120/200/320 ms; cards sobem no máximo 3 px, sem zoom de 25%; luz lenta decorativa; reduced-motion remove movimento. Funcionamento a verificar na implementação. |

## 4. Direção visual e hierarquia de influência

**NeoStudy: uma biblioteca de aprendizado com presença cinematográfica, clareza editorial e energia tecnológica.** A interface será majoritariamente escura, com conteúdo e ações legíveis antes dos efeitos. O catálogo demonstrará uma identidade própria usando exemplos educacionais fictícios claramente identificados como demonstração.

Hierarquia aprovada, sem atribuir porcentagens artificiais:

1. **Prime Video — referência estrutural principal:** navegação, hero imersivo, trilhos e hierarquia de conteúdo.
2. **FIAP — composição e expressão:** assimetria, contraste de escalas, linhas e luz direcional, reinterpretadas em roxo.
3. **DataCamp — clareza educacional:** mensagens objetivas, CTAs por prioridade, cards por objetivo, metadados e organização mobile. Seu roxo existente oferece um ponto de partida cromático.
4. **Netflix — ritmo e redução:** títulos fortes, superfícies contidas e foco em uma ação por contexto. Sua cor vermelha e o formato de cadastro comercial não serão herdados.

Resolução dos conflitos:

- **Escuro × claro:** fundo escuro consistente; aproveitar da DataCamp a organização e a legibilidade, sem copiar o tema branco/azul do catálogo extraído.
- **Quatro cores de marca:** roxo como única cor dominante. Verde/amarelo/rosa terão papéis semânticos definidos, sem concorrer como CTAs principais.
- **Geometria rígida × arredondamento:** raios funcionais por papel; contornos finos preservam a precisão da FIAP, enquanto os cards mantêm acolhimento.
- **Imersão × documentação:** primeira dobra expressiva; demais seções com exemplos claros, tabela de tokens e anotações curtas. Evitar um hero de altura excessiva em mobile.
- **Cinema × educação:** trilhos representam conteúdo de aprendizado, com progresso, duração e nível demonstrativos; não se presume funcionalidade de um produto NeoStudy já implementado.
- **Motion × leitura:** efeitos ambientais ficam atrás da área de leitura; a interface continua completa com movimento reduzido e sem JavaScript decorativo.

## 5. Tokens principais aprovados

Prefixo: `--ns-`. Estes nomes são novos; não copiar os IDs `--ds-*` nem classes das marcas. Valores de referência documentados no catálogo legado não são considerados tokens oficiais.

| Token | Valor inicial | Proveniência e papel |
| --- | --- | --- |
| `--ns-bg` | `#09090F` | **Novo/adaptado** da profundidade fria de P1 e do carvão de N2; página |
| `--ns-surface` | `#14131D` | **Novo**, primeiro nível de conteúdo |
| `--ns-surface-raised` | `#1E1B2B` | **Novo**, painéis/overlays |
| `--ns-primary` | `#7933FF` | **Extraído:** DataCamp `--color-purple`, declarado em D1 (`--ds-027d619ded511c441661a559`); há observação de fundo `rgb(121,51,255)` nos tokens. Novo papel dominante |
| `--ns-primary-hover` | `#6825E5` | **Novo**, estado hover; verificar contraste no uso real |
| `--ns-primary-deep` | `#5B21B6` | **Novo**, gradiente e active |
| `--ns-accent` | `#C4B5FD` | **Novo**, links, foco e realces claros sobre superfícies escuras |
| `--ns-secondary` | `#67E8F9` | **Novo/adaptado** do ciano de P1; uso secundário em visualizações e detalhes |
| `--ns-text` | `#F6F5FA` | **Novo**, texto principal |
| `--ns-text-muted` | `#B8B5C7` | **Novo**, metadados e helper text |
| `--ns-border` | `#2C2B3A` | **Novo**, separador decorativo; não basta por si só para delimitar todo controle |
| `--ns-control-border` | `#777187` | **Novo**, borda de controles; validar nos fundos efetivos |
| `--ns-success` | `#37F1A3` | **Valor herdado de P1**, novo papel semântico |
| `--ns-warning` | `#FFD62C` | **Valor herdado de P1**, novo papel semântico |
| `--ns-danger` | `#FF667D` | **Novo/adaptado**, feedback de erro |
| `--ns-font` | `Roboto, "Segoe UI", Arial, sans-serif` | **Família local extraída da FIAP; aplicação unificada nova** |
| `--ns-font-mono` | `ui-monospace, Consolas, monospace` | **Novo**, apenas amostras técnicas |
| Espaçamento | `4, 8, 12, 16, 24, 32, 48, 64, 96, 112px` | **Adaptado** de P1/D4 e ampliado para seções |
| Raios | `8, 12, 20px, 999px` | **Adaptado** de D4/N1; papéis definidos na matriz |
| Contêiner | máximo `1320px`, gutters `20–64px` | **Novo/adaptado** da composição fluida de P2 |
| Elevação | `0 16px 48px rgb(0 0 0 / .36)` | **Novo**, overlays; cards comuns separados por superfície/borda |
| Motion | `120ms / 200ms / 320ms`; `cubic-bezier(.2,.8,.2,1)` | **Novo/adaptado**; não afirmar que a curva foi extraída |

O roxo aparece em botão, foco, indicadores e gradiente `#7933FF → #5B21B6`; luz radial violeta a 12–20% e linhas sutis dão profundidade ao hero. Textos corridos usam cor sólida. A opacidade da luz é uma proposta decorativa; seu fundo efetivo deve ser considerado na medição de contraste.

### Tipografia inicial

Roboto 400 para corpo; 500 para navegação/labels; 700 para títulos e CTAs. Carregamento local com `font-display: swap`, sem pesos sintéticos planejados. Disponibilidade de arquivos confirmada abaixo.

| Papel | Tamanho desktop / mobile | Peso | Line-height | Tracking / transformação |
| --- | --- | --- | --- | --- |
| h1 | 72 / 40 px, fluido | 700 | 1,05 | -0,035em / nenhuma |
| h2 | 48 / 32 px, fluido | 700 | 1,12 | -0,025em / nenhuma |
| h3 | 32 / 26 px | 700 | 1,2 | -0,015em / nenhuma |
| h4 | 24 / 22 px | 700 | 1,25 | -0,01em / nenhuma |
| h5 / h6 | 20 / 18 px | 700 / 500 | 1,3 | 0 / nenhuma |
| body-lg | 20 / 18 px | 400 | 1,55 | 0 / nenhuma |
| body | 16 px | 400 | 1,6 | 0 / nenhuma |
| body-sm / helper | 14 px | 400 | 1,5 | 0 / nenhuma |
| caption | 12 px | 400 | 1,5 | 0,01em / nenhuma |
| label | 14 px | 500 | 1,3 | 0,02em / nenhuma |
| eyebrow | 12 px | 500 | 1,4 | 0,12em / uppercase |

Escala e papéis são **propostos**, não uma escala extraída. Na Etapa 3, documentar cada papel separadamente, incluindo h5 e h6 e família efetiva.

### Contraste preliminar calculado

Cálculo executado na Etapa 0 com luminância relativa sRGB e razão `(Lmais_clara + 0,05) / (Lmais_escura + 0,05)`, para cores sólidas opacas. São resultados dos pares abaixo, **não certificação da página implementada**.

| Primeiro plano / fundo | Razão medida | Aplicação prevista |
| --- | --- | --- |
| `#F6F5FA / #09090F` | 18,31:1 | texto principal |
| `#B8B5C7 / #14131D` | 9,18:1 | texto secundário |
| `#FFFFFF / #7933FF` | 5,63:1 | CTA primary |
| `#FFFFFF / #5B21B6` | 8,98:1 | extremo escuro do gradiente |
| `#C4B5FD / #14131D` | 9,97:1 | links/foco sobre painel |
| `#09090F / #37F1A3` | 13,50:1 | badge de sucesso |
| `#09090F / #FFD62C` | 14,10:1 | badge de atenção |
| `#09090F / #FF667D` | 7,04:1 | badge de erro |

Intenção: AA para texto normal e controles; AAA nos pares de texto em que a razão efetiva permitir. Hover, active, disabled, foco, transparências, gradientes completos e contornos serão medidos nas Etapas 3/4/6; medir os extremos acima não certifica todo gradiente.

## 6. Arquitetura do catálogo e recursos

Saída planejada: `design-system/new/NeoStudy/design_system.html`, com HTML semântico, CSS por tokens e componentes e JavaScript pequeno para as demonstrações. Sem framework ou dependência externa planejada. CSS e JavaScript podem permanecer organizados em blocos no HTML; assets binários ficam em `assets/` com caminhos relativos.

Seções do catálogo, nesta ordem:

1. Navegação única, skip link e hero com demonstração de identidade.
2. Fundamentos tipográficos e escala aplicada a conteúdo real de exemplo.
3. Paleta, gradientes, papéis semânticos e tabela de contraste.
4. Componentes: ações e formulários; cards de conteúdo e progresso; navegação e seções; modal, badges e tooltips.
5. Ícones e motion com controles de demonstração e alternativa reduzida.
6. Composição integrada e orientações curtas de uso.

Os exemplos são demonstrações visuais; durações de curso, progresso e nomes ilustrativos não serão apresentados como dados reais. Nenhuma funcionalidade do produto NeoStudy é estabelecida por este catálogo.

### Recursos reutilizados na Etapa 1

Fontes locais da captura FIAP; o CSS `sites/fiap.com.br-both/assets/006a7d39b1facd1e0b743c49.css` associa os arquivos abaixo aos pesos. A assinatura TrueType e os nomes internos também foram verificados com Pillow:

| Arquivo de origem em `sites/fiap.com.br-both/assets/` | Nome interno confirmado | Destino verificado |
| --- | --- | --- |
| `df9da0203e938fc924a9cae1.bin` | Roboto Regular | `assets/fonts/roboto-regular.ttf` |
| `06d5e319b7bcce4de465d79f.bin` | Roboto Medium | `assets/fonts/roboto-medium.ttf` |
| `2ae66e24e0b97cbbebcef895.bin` | Roboto Bold | `assets/fonts/roboto-bold.ttf` |

SHA256 dos três arquivos, respectivamente:

```text
4e147ab64b9fdf6d89d01f6b8c3ca0b3cddc59d608a8e2218f9a2504b5c98e14
9d0d55a303bfd13b79a87721f65185e93f235e2d77fe398b2dca67ac519915f5
ec685a46105296fe46c8744da4a11cf8118ba6c11271941766f7a546df6aa7c7
```

Os três arquivos de fonte foram copiados na Etapa 1, com SHA256 de origem e destino conferidos. Imagens, logos, fontes Ember/Netflix Sans/Gotham/Feixen e scripts das marcas não estão selecionados para cópia. Miniaturas abstratas e ícones serão composições novas em CSS/SVG. Preservar `sites/`, `design-system/original/`, a saída `design-system/new/NeoReader/` e demais arquivos existentes.

## 7. Plano incremental e critérios de verificação

| Etapa | Partes pequenas | Critério de conclusão | Situação |
| --- | --- | --- | --- |
| 0 — Análise | inventário; confronto visual/código; matriz; tokens; plano | quatro fontes cobertas, associações resolvidas e limitações documentadas | Concluída e aprovada |
| 1 — Fundação | 1A: estrutura semântica, fontes e reset; 1B: tokens, base, navegação e seções vazias | abrir localmente, fontes válidas, âncoras/skip link, menu mobile, foco e reduced-motion preparados | Concluída; direção revista em 1-R1 |
| 0-R1 — Revisão da direção | contexto de criação agêntica; matriz revista; paleta por papel | proposta independente de preferências da skill, com contraste preliminar calculado | Concluída e aprovada com “aprovo” |
| 1-R1 — Fundação revisada | tokens azul-noite/ciano; seleção/foco; tipografia e primitivas de leitura | navegação/teclado preservados, contraste dos usos medido, abertura desktop/mobile | Concluída e verificada; seção 12 |
| 2 — Hero | 2A: composição e conteúdo; 2B: painel demonstrativo, luz e microinterações | inspeção desktop/mobile, legibilidade, foco e movimento reduzido | Concluída com revisão 2-R1; seções 13–14 |
| 3 — Tipografia e cores | 3A: espécimes e documentação completa; 3B: paleta, estados e contrastes | famílias/pesos/medidas explícitos; HEX/RGB/HSL/opacidades; contraste medido nos exemplos efetivos | Concluída e verificada; seção 15 |
| 4 — Componentes | 4A: botões/campos; 4B: cards/badges/navegação/seções; 4C: modal/tooltips | estados aplicáveis, teclado, labels, erro, disabled, modal com Escape e retorno de foco, tooltip por foco | Concluída e verificada; seção 16 |
| 5 — Ícones e motion | 5A: família e dimensões; 5B: demos, duração/easing e redução | ícones consistentes, controles com nomes acessíveis, reduced-motion sem perda de conteúdo | Concluída e verificada; seção 17 |
| 6 — Integração | composição integrada; revisão visual/funcional; limpeza | nove larguras entre 320 e 1920 px, sem overflow global, recursos relativos, console/rede, teclado e correspondência com a matriz | Concluída e verificada; seção 18 |

Não gerar o HTML completo em uma única alteração. Atualizar este registro em cada etapa, com alterações, evidências, assets e próxima parte. Aprovação humana e verificações técnicas são registros distintos.

## 8. Verificações da Etapa 0 e limites das referências

- Inventário das quatro referências, presença/ausência de arquivos e leitura dos relatórios de geração e captura relevantes.
- Conferência de IDs FIAP/DataCamp e de URLs. Divergência Netflix e candidatos Prime explicitados; decisão por fontes legadas aceita pelo usuário.
- Leitura de trechos de HTML/CSS dos catálogos e sites, componentes selecionados, observações e inferências em `analysis/`, e HTML em `originals/` nas duas capturas modernas.
- Inspeção visual dos quatro catálogos em desktop e mobile; o primeiro viewport desktop do Prime também foi visto em largura aproximada de 930 px antes de fixar 1440 px para as demais observações desktop. Mobile emulado a 390×844.
- Reabertura dos sites legados Prime/Netflix em desktop, FIAP em desktop/mobile e DataCamp em mobile. Originais não foram certificados funcionalmente; não houve teste de teclado ou de fluxos externos.
- Screenshots de origem FIAP desktop/mobile e DataCamp mobile inspecionados; estado FIAP desktop `s0002` também visto. Composição de consulta e recorte em `.cache/neostudy-etapa0/` servem apenas à análise.
- O navegador integrado não pôde iniciar a sessão; inspeção realizada pelo Chrome DevTools, em contexto isolado e rede offline para os sites baixados. Nenhum novo download público foi feito. A aba temporária foi fechada.
- As falhas de rede, imagens, blob URLs, fontes/CORS e hidratação observadas pertencem às fontes reabertas, não a uma implementação NeoStudy.
- Fontes Roboto locais confirmadas por nome interno, assinatura, tamanho e hash; oito pares de contraste sólido calculados. Nenhum teste visual/funcional do novo catálogo foi alegado.
- Conteúdo capturado foi usado como referência; não foram executados scripts extraídos no terminal nem transferidos rastreadores ou integrações para a saída.

### Identificação dos catálogos consultados

SHA256 de `design-system.html` de cada referência nesta análise:

```text
prime-video  bb8d720f104af910c6173c3ba474bc2cff66b4310408e199ffe0ea479588d31a
netflix      fb4176e4fd30481bedff6bc8dbbad8cc47ec86b4d189866ed226b7fa6005518f
fiap.com.br  42ce5b1d5cce1fa1dd4a6eeb23a5fb4c7ad975fd3c3119681c76936147d3150e
datacamp.com f8e2fcfdaa7da44d0b2ed00167041db7a08141322e5491eb696a34677f336b06
```

## 9. Aprovação e próxima ação

**Aprovações existentes:** destino NeoStudy; uso das fontes legadas com limitações; Etapas 0/1 originais; revisão 0-R1; aplicação à fundação 1-R1; execução da Etapa 2. **Ainda pendente:** aprovação para iniciar a Etapa 3 — Tipografia e cores.

Regra da [skill aplicada](../../../.agents/skills/design-system-compose/SKILL.md): “Preserve o fluxo de aprovações: pare ao fim da Etapa 0 e das Etapas 1 a 5 para aprovação da próxima.” O [detalhamento das etapas](../../../.agents/skills/design-system-compose/references/etapas.md) determina que a Etapa 0 escreva apenas documentação.

Próxima ação após autorização da Etapa 3: preencher somente Tipografia e Cores com espécimes, documentação completa dos papéis e tokens, valores HEX/RGB/HSL e medição dos pares realmente aplicados. Preservar o hero aprovado e as seções posteriores.

## 10. Entrega da Etapa 1 — Fundação

Autorização: “siga”, em resposta à aprovação da Etapa 0, em 07/12/2026. Essa autorização cobre a Etapa 1; não foi interpretada como execução contínua das etapas seguintes.

### Arquivos e decisões implementadas

- `design_system.html`: criado incrementalmente em 1A (estrutura, fontes, reset e tokens) e 1B (navegação, destinos vazios, rodapé e comportamento do menu).
- Três arquivos `assets/fonts/roboto-{regular,medium,bold}.ttf`, correspondentes aos pesos reais 400/500/700. Caminhos relativos, `font-display: swap` e sem pesos sintéticos.
- Fundo `#09090F`, superfícies escuras, destaque violeta, linha de separação e luz radial estática discreta. Tipografia global e utilitário de grid preparados, sem espécimes antecipados.
- Uma barra de navegação sticky, wordmark tipográfico novo, link para pular ao conteúdo e menu de navegação compacto abaixo de 960 px. Navegação por disclosure, sem tratá-la como modal ou prender o foco.
- Regiões semânticas de visão geral, tipografia, cores, componentes, ícones, movimento e composição. Os seis recipientes de demonstração permanecem vazios; o título inicial é provisório para a Etapa 2.
- Não foram copiados CSS, JavaScript, logos ou rastreadores dos sites. Não há bibliotecas externas na implementação.

### Verificações executadas

Inspeção no Chrome DevTools por HTTP local e abertura direta `file://`:

- Desktop a 1440 px e mobile a 390×844 inspecionados visualmente, incluindo menu aberto. Corrigido o respiro da primeira linha do cabeçalho quando o menu abre; reinspeção confirmou botão a 14 px do topo.
- Medição de overflow global em 360, 390, 768, 1024 e 1440 px: nenhum. Menu compacto visível nas larguras menores; navegação desktop exposta em 1024/1440 px.
- Tab até o skip link e Enter: foco chegou a `main#conteudo`; contorno visível de 2 px confirmado.
- Clique na âncora Cores: hash, foco e `aria-current` atualizados; início da região abaixo da barra sticky (topo aproximado de 104 px, cabeçalho até 81 px).
- Menu mobile: abertura por clique, fechamento com Escape e retorno de foco ao botão; reabertura com Enter, navegação com Tab e ativação de Tipografia com Enter. Destino recebeu foco e menu fechou com `aria-expanded="false"`.
- `prefers-reduced-motion: reduce` emulado: `scroll-behavior: auto` e transições de navegação `0s`. Não há animação de background nesta etapa.
- Roboto 400/500/700 com status `loaded`; por HTTP, os três recursos retornaram 200 na verificação final. Foram solicitados somente o HTML e as três fontes locais; nenhum recurso externo.
- Abertura direta inicialmente revelou erro de CORS no preload da fonte. O preload foi removido; após recarregar, as três fontes estavam carregadas e não havia avisos/erros no console. Abertura por HTTP também reinspecionada, sem avisos/erros.
- Verificação estática: IDs únicos, todas as âncoras internas resolvidas, três declarações `@font-face`, nenhuma URL externa. Hashes das fontes conferidos antes/depois da cópia.

Prévia HTTP local disponível enquanto o servidor desta sessão estiver ativo: `http://127.0.0.1:8766/design_system.html`, restrito a `127.0.0.1` e à pasta de saída. O catálogo também pode ser aberto diretamente pelo arquivo HTML.

### Limites e próxima etapa

Esta entrega é a fundação, não o catálogo final. Hero cinematográfico, espécimes tipográficos/cromáticos, componentes, ícones e animações permanecem nas respectivas etapas. Não foi alegada conformidade integral de acessibilidade; a medição de contraste dos usos efetivos e a revisão completa pertencem às etapas seguintes. Etapa 2 aguardando aprovação.

## 11. Revisão 0-R1 — contexto do produto e skill sem preferências fixas

Solicitação: “revise o design system novamente”, após corrigir a skill para não determinar cor/estética.

- Entrega: [revisao-direcao-visual.md](revisao-direcao-visual.md), com achados, matriz das quatro referências, nova hierarquia de influência, tokens propostos, contrastes calculados, contextos de uso e plano incremental.
- Recomendações: azul-noite/ciano para biblioteca e ação; verde semântico para progresso; superfície clara de leitura; demonstrar criar, descobrir e aprender. Preferências cromáticas continuam sujeitas à aprovação.
- Evidência desta passagem: reabertura visual do HTML desktop/mobile; leitura do CSS/estrutura; fontes carregadas, âncoras válidas, apenas recursos locais e seis recipientes vazios confirmados; hashes dos catálogos e IDs FIAP/DataCamp reconfirmados; fontes relevantes e imagens FIAP/DataCamp reconsultadas.
- Ciano `#4CD2FF` confirmado como declaração CSS tanto no catálogo quanto no `index.html` Prime. Seu uso dominante no NeoStudy é proposta nova; não é alegado como cor principal oficial do Prime.
- O HTML e as fontes não foram modificados. A revisão é da direção da composição, não uma certificação funcional do produto nem uma entrega de catálogo completo.
- A fundação da versão 1 permanece preservada para aplicação incremental da proposta após aprovação. Etapa atual: 0-R1; próxima: 1-R1.

## 12. Entrega da Etapa 1-R1 — Fundação revisada

Autorização: “aprovo”, em resposta à proposta de aplicar a direção revisada à fundação, em 07/12/2026. Não foi interpretada como autorização de execução contínua ou início do hero.

### Alterações aplicadas

- `design_system.html`: tokens azul-noite/ciano, estados hover/active e foregrounds `on-primary`/`on-secondary`; verde de conclusão; seleção de texto e foco por tokens. Removidos o gradiente de ação violeta e `primary-deep`, com seu antigo uso em `::selection` substituído.
- Header opaco por token, sem blur decorativo; ponto do wordmark e navegação selecionada em ciano. Background da abertura com transição estática entre superfícies da própria paleta.
- Tipografia aplicada: h1 64 px desktop/40 px mobile e h2 32 px/28 px; níveis inferiores ajustados para manter hierarquia. Tracking do wordmark -0,035em. Removidos o eyebrow redundante e números ornamentais das seções; IDs e destinos preservados.
- Texto de abertura passa a representar criar cursos, descobrir percursos e continuar aprendendo, mantendo o título técnico do catálogo. Não foram criadas rotas ou funcionalidades de produto.
- Tokens e primitivas `.ns-reading-surface`/`.ns-reading-measure` preparados para leitura clara: texto 18 px/1,7, medida de até 68ch, links e foco escuros, seleção adaptada. As demonstrações de leitura não foram antecipadas; sua inspeção visual permanece para as etapas correspondentes.
- Fontes, reset, menu disclosure, âncoras, grid e reduced-motion preservados. Nenhum novo asset ou dependência externa.

### Verificações executadas nesta entrega

- Página recarregada pelo servidor local existente; inspeção visual a 1440×1000 e 390×844, incluindo menu aberto. Não houve necessidade de uma segunda rodada de correções visuais.
- Overflow global medido em 360, 390, 768, 1024 e 1440 px: ausente. Menu compacto e navegação desktop alternam conforme o breakpoint existente.
- Roboto 400/500/700 com status `loaded`. Rede: apenas HTML local e três fontes; respostas HTTP 200/304. Console sem erros ou avisos.
- Teclado desktop: Tab revelou skip link com contorno ciano de 2 px; Enter transferiu foco para `main#conteudo`.
- Âncora Cores: hash, foco e `aria-current` corretos; região começou a aproximadamente 104 px do topo com header terminando a 81 px.
- Menu mobile: abertura, Escape e retorno ao botão; reabertura com Enter, Tab até Tipografia e ativação com Enter; foco no destino, menu fechado e estado acessível atualizado.
- Redução de movimento emulada: scroll automático e transição da navegação em `0s`. Nenhuma animação ambiental nesta etapa.
- Medição dos estilos computados: texto principal 18,09:1; navegação normal 10,19:1; navegação selecionada 8,71:1; descrição no extremo mais claro do fundo 9,07:1; seleção e foco contra o header 11,09:1.
- Botão do menu: texto 16,11:1 e borda 3,62:1 no estado normal; hover real confirmado a 768 px, com texto 14,22:1 e borda 3,19:1. O preenchimento de hover usa a superfície elevada.
- Validação estática: IDs únicos, âncoras resolvidas, variáveis CSS referenciadas existentes, recursos relativos presentes, ausência dos antigos tokens/valores violetas e de URLs externas. SHA256 das três fontes conferido e preservado.
- Detector Impeccable executado uma vez sobre o HTML: um aviso `overused-font` relativo à Roboto. Mantida por ser a fonte local explicitamente aprovada. O aviso não comprova defeito de acessibilidade; a escolha não foi substituída automaticamente.

Esses resultados são das condições verificadas; não constituem certificação integral de acessibilidade. Estados e componentes ainda não implementados não foram apresentados como testados.

SHA256 do HTML entregue: `3500bd2caf2a3a9ba059afbe32766c4c027080e29e4bbf08c59874ae5a8d3ab3`.

**Etapa atual: 1-R1 concluída. Próxima: Etapa 2 — Hero, aguardando aprovação.**

## 13. Entrega da Etapa 2 — Hero

Autorização: “pode seguir para etapa 2”, reiterada por “siga para etapa 2”, em 07/12/2026. Escopo executado: somente a Etapa 2, em duas alterações incrementais principais e um ajuste de confirmação.

### Composição e interatividade

- 2A: substituído o título provisório por “Seu objetivo. Seu próximo curso.”; layout assimétrico de duas colunas no desktop e empilhado abaixo de 1024 px; form com label, select nativo, ação “Criar meu curso”, link “Ver a estrutura” e nota de demonstração.
- Prévia em painel com capa tipográfica/geométrica nova, título, metadado ilustrativo, três módulos sequenciais e resumo de próximo passo. As etapas do percurso têm ordem real dentro da demonstração; não são números ornamentais de seção.
- 2B: interação local com três conjuntos de conteúdo de exemplo: IA no trabalho, Python na prática e histórias com dados. Confirmar atualiza capa, título, módulos e status; o foco vai para a prévia, com rolagem quando necessária para sua visualização.
- Link secundário navega à mesma prévia e mantém Visão geral como localização atual do catálogo. Form nomeado, select associado a label/helper, artigo nomeado por título e status `aria-live="polite"`/atômico.
- A nota “Demonstração interativa com percursos de exemplo” e o metadado “Percurso ilustrativo” identificam o escopo. Os conteúdos são autorais de demonstração, não cursos pesquisados, publicados ou gerados por agentes.
- Não há chamada a provedor, estimativa de tempo, percentual de progresso fictício, persistência ou geração real. O botão atualiza uma prévia local; isso não comprova a funcionalidade do futuro produto.
- Capa e seta são SVGs novos inline, com recursos da paleta e geometria definida em código; nenhuma imagem/logo/script das marcas foi copiado. Roboto local preservada.

### Motion e refinamento limitado

- Luz radial ciano no fundo do hero, com entrada de 4 segundos e uma única execução; depois permanece estática. Novo comportamento, sem alegação de extração do site original.
- Traçado do percurso revela-se em 700 ms quando uma prévia é confirmada; classe removida ao fim da animação. Não há loop de animação.
- Hover da ação principal usa `primary-hover` e deslocamento de 2 px; active tem cor própria declarada. Não foi criado um catálogo de todos os estados de botão nesta etapa.
- Uma passada de inspeção desktop/mobile e uma confirmação após ajuste: o traçado foi contido à esquerda da capa para não cruzar a palavra do assunto; foi acrescentado nome acessível ao formulário. Sem outras rodadas de polimento.
- Seis recipientes de demonstração das etapas seguintes continuam vazios; a implementação não antecipou espécimes, a biblioteca de componentes ou a documentação completa de motion.

### Verificações executadas

- Inspeção visual desktop a 1440×1000 e mobile emulado a 390×844, incluindo prévia Python com título e descrições maiores. Fontes 400/500/700 carregadas.
- Larguras 360, 390, 768, 1024 e 1440 px: sem overflow horizontal global. Colunas empilhadas abaixo de 1024 px e duas colunas em 1024/1440 px. Formulário/ações permanecem disponíveis no mobile; o painel segue abaixo.
- IA, Python e dados selecionados pela interface e confirmados. Título e os três módulos corresponderam ao exemplo escolhido; mensagem e foco foram atualizados.
- Teclado: Tab até o botão e Enter confirmaram Python; contorno de foco ciano de 2 px observado. Foco chegou a `ns-course-preview`, cujo topo ficou a aproximadamente 96 px no mobile, abaixo do header de 73 px.
- Link “Ver a estrutura”: hash, foco e navegação Visão geral corretos. Skip link também ativado com Enter durante a inspeção.
- Hover real do botão confirmado: fundo `#72DEFF`, texto `#080D16` e deslocamento -2 px. Cor active declarada; não foi alegado teste de botão pressionado por dispositivo físico.
- Contraste calculado a partir de estilos computados: CTA normal 11,09:1; texto do select 16,11:1; borda do select 3,62:1; descrições dos módulos 9,07:1. Considerando a intensidade máxima declarada da luz ciano sobre a base, limite conservador do título ciano 8,98:1 e do texto secundário 8,25:1.
- `prefers-reduced-motion: reduce`: luz e traçado com animação `none`, transição do botão `0s`, scroll `auto`; troca para Python, atualização dos módulos e foco continuaram funcionando.
- Abertura direta `file://`: HTML e fontes carregados, sem erros/avisos de console; ausência de overflow reconfirmada. Interação completa foi verificada por HTTP local.
- Rede da prévia HTTP final: somente HTML e três fontes locais, respostas 200/304. Console sem erros/avisos. Não foi feito novo download das referências ou chamada externa.
- Verificação estática: IDs únicos, âncoras/action válidos, variáveis CSS resolvidas e seis seções posteriores preservadas. Detector Impeccable executado uma vez: apenas o aviso já conhecido `overused-font`; Roboto mantida conforme aprovação.

Os testes de estrutura acessível e teclado não substituem teste com leitor de tela ou aparelho móvel físico; estes não foram executados. A revisão completa do conjunto permanece na Etapa 6.

### Prévia e integridade

O servidor anterior na porta 8766 interrompia as respostas das fontes (`ERR_EMPTY_RESPONSE`), confirmado também por requisição local fora do navegador. Não foi alterado o CSS de fontes para contornar a falha. Foi iniciado um servidor separado em `127.0.0.1:8767`, com logs em `.cache/neostudy-etapa2/`, e as três fontes passaram a carregar normalmente.

Prévia desta entrega: `http://127.0.0.1:8767/design_system.html`. Processo auxiliar iniciado oculto, PID `91524`, restrito à pasta de saída. Para encerrar futuramente, conferir que esse PID ainda corresponde a `python -m http.server 8767` e à pasta NeoStudy antes de usar `Stop-Process`. O servidor da porta anterior não foi encerrado nem substituído.

SHA256 do HTML entregue: `763fc8558242379f7a60c66379ec0d3c197aefbe67f6c93bae309a262ae7da95`.

**Etapa atual: 2 concluída. Próxima: Etapa 3 — Tipografia e cores, aguardando aprovação.**

## 14. Revisão 2-R1 — A conversa como ponto de partida

Solicitação do usuário em 07/12/2026: substituir a seleção por chat com agente para comunicar o caráter agêntico desde a abertura, preservar a animação de dados e acrescentar personalidade e impacto ao hero. Esta solicitação autoriza a revisão da Etapa 2; não inicia a Etapa 3 nem integra um provedor de IA.

### Mudanças aplicadas

- Headline “Você conta. O curso ganha vida.”, com display específico de até 80 px no desktop e 44–56 px no mobile. Esta ampliação responde ao pedido atual de impacto e substitui, apenas no hero, o limite anterior de 64/40 px. Roboto e os tokens cromáticos aprovados foram preservados.
- Chat aberto com identidade Neo, monograma geométrico novo e função “Seu agente de aprendizagem”. Entrada livre multiline substitui integralmente o select. Há label, limite de 600 caracteres, ajuda de teclado, envio com Enter/botão, quebra com Shift+Enter e validação de mensagem vazia.
- Histórico recente limitado a 13 mensagens, com rolagem própria, nomes de interlocutores, `role="log"` e anúncios educados de novas mensagens. O foco permanece na entrada após envio. O usuário escolhe abrir o percurso pelo link que surge após atualização; não há salto automático da conversa para o resultado.
- Diálogo determinístico local reconhece exemplos de IA, Python e dados. O pedido “mais prática” retoma o assunto da conversa e troca o último módulo por um projeto autoral de exemplo. Temas não reconhecidos recebem uma explicação dos exemplos disponíveis e preservam a prévia anterior.
- Prévia deixou o painel fechado: composição aberta, assunto em grande escala, traçado horizontal com três nós e módulos separados por linhas. A relação conversa → percurso substitui o aspecto de formulário → card. Fonte, paleta e traçado continuam ligados à síntese anterior: clareza funcional DataCamp, estrutura de streaming Prime/Netflix e geometria tecnológica FIAP.
- Traçado animado na entrada (1,2 s) e em atualizações (700 ms); luz ambiental de entrada preservada. Animações finitas, sem indicador de processamento fictício. Uma correção de confirmação separou a entrada da atualização, evitando que o traçado fosse animado duas vezes após uma resposta.
- Nota visível “Demo com respostas locais sobre IA, Python e dados” e metadado “Percurso ilustrativo” delimitam a demonstração. Não há geração por IA, pesquisa, armazenamento, chamadas externas ou promessas de cursos publicados.

### Verificações da revisão

- Inspeção visual desktop 1440×1000 e mobile emulado 390×844; uma rodada de correções e confirmação. O campo de chat e o envio aparecem na primeira dobra mobile verificada; o percurso fica abaixo. Não houve nova substituição de fonte nem acréscimo de imagens externas.
- Medições em 360, 390, 768, 1024 e 1440 px: sem overflow horizontal global. Layout empilha abaixo de 1024 px. Seis recipientes de demonstrações posteriores continuam vazios; nenhum componente da Etapa 3 foi antecipado.
- Interação por interface: envio Python por Enter; Shift+Enter inseriu nova linha sem envio; “mais prática” atualizou o projeto final; dados atualizou título e três módulos. IA também foi confirmada via submissão do formulário no navegador durante a verificação de movimento reduzido.
- Envio vazio exibiu erro associado e `aria-invalid`, com foco na entrada; digitar removeu o erro. Tema fora dos exemplos gerou resposta de limitação e preservou o curso anterior. Mensagem contendo marcação HTML foi exibida como texto, sem criar elemento ou executar código.
- Link para o percurso: hash e foco corretos, navegação em Visão geral e topo a aproximadamente 96 px no mobile, abaixo do header. Mensagens são inseridas com nós de texto, sem `innerHTML`.
- `prefers-reduced-motion: reduce`: traçado e luz com animação `none`, transições `0s` e scroll `auto`; o chat e a atualização de IA continuaram funcionando. Em movimento normal, observação após envio registrou somente `ns-course-update`, com animação final `none` e classe removida.
- Contraste calculado: ação 11,09:1; texto do chat 16,11:1; ajuda do chat 9,07:1; borda do chat 3,62:1; erro 6,14:1. Considerando a luz ambiental em sua intensidade máxima, limite conservador do título ciano 8,61:1 e descrição 7,91:1.
- Roboto 400/500/700 carregadas. Rede: apenas HTML e três fontes locais, HTTP 200/304. Console sem erros/avisos nas condições verificadas.
- Verificação estática: IDs únicos, âncoras válidas, tokens definidos, assets relativos presentes e nenhuma URL HTTP externa no HTML. SHA256 dos quatro catálogos originais conferidos e preservados.
- Detector Impeccable executado uma vez: somente o aviso conhecido sobre Roboto; preservada a fonte local aprovada. A revisão não constitui certificação de acessibilidade; leitor de tela e dispositivo físico não foram testados.

Prévia local permanece em `http://127.0.0.1:8767/design_system.html`. O PID anotado na entrega anterior é histórico; conferir o processo atual e a pasta servida antes de qualquer encerramento.

SHA256 atual do HTML: `82476244bc4c557d5b637be8c8047447495876a94dd6bd87f6d5c1dd65746a7a`.

**Etapa atual: 2-R1 revisada e verificada, aguardando avaliação do usuário. Próxima etapa: 3 — Tipografia e cores, mediante aprovação.**

## 15. Entrega da Etapa 3 — Tipografia e cores

Autorização: “siga”, após a apresentação do hero 2-R1 e o pedido explícito de aprovação para avançar à Etapa 3. Implementação restrita às duas seções, centralização dos estilos necessários e atualização desta documentação. A entrega não inicia a biblioteca de componentes.

### 3A — Tipografia em contexto

- Roboto local 400/500/700, fallback e monospace de sistema documentados; estratégia de carregamento e ausência de síntese de pesos explícitas. Nenhum novo arquivo de fonte ou dependência.
- Quinze papéis: display, H1–H6, body-lg, body, body-sm, caption, label, helper, leitura e código. Cada um tem amostra real, aplicação e família, peso, tamanho, entrelinha, tracking e transformação obtidos de `getComputedStyle`.
- Novos tokens `--ns-type-*` concentram os shorthands de fonte; `--ns-track-*` concentram o espaçamento entre letras. Os títulos globais e o display do hero usam esses mesmos tokens, preservando as medidas anteriores. As métricas são recalculadas ao redimensionar, sem duplicar os valores numéricos no script.
- As amostras visuais H1–H6 são parágrafos: não criam quinze títulos semânticos nem alteram a hierarquia do catálogo. Continua existindo somente um H1 real.
- Exemplo de aula com conteúdo autoral identificado: texto a 18 px / 30,6 px e medida máxima de 68ch, superfície clara e link sublinhado. O texto do exemplo não é material pesquisado nem um curso publicado.
- Navegação passou a reconhecer a seção que contém um alvo interno: o link da amostra de leitura mantém Tipografia selecionada. Âncoras anteriores do hero continuam vinculadas à Visão geral.

### 3B — Cores por papel e contraste

- Vinte e cinco tokens sólidos, incluindo aliases, com amostra, HEX, RGB, HSL e uso. Todos são opacos; declarada a contribuição das referências e a distinção entre valor observado/declarado e adaptação do NeoStudy.
- Papéis principal, secundário, accent, neutros, feedback, leitura, foco, seleção, borda de controle e separador decorativo. `secondary` e `on-secondary` passaram a aliases das superfícies/texto já existentes, sem mudança visual. Novos aliases `disabled-bg` e `disabled-text` preservam legibilidade.
- Amostras cromáticas estáticas de normal, hover, active e disabled, identificadas como tal. Não são botões falsamente apresentados como interativos; a semântica e os comportamentos dos componentes ficam para a Etapa 4.
- Feedback acompanhado de texto. A conclusão exibida é uma amostra de linguagem/cor, não atividade ou progresso real.
- Luz do hero centralizada em tokens: ciano a 14%, gradiente radial em 85% 22% até transparente em 58%, entrada com opacidade de 0,45 a 1. A contribuição máxima efetiva varia de 6,3% a 14%. Sombra futura preta a 36% documentada como reservada, sem aplicar sombra aos espécimes.
- Tabela com 23 pares e cálculo por luminância relativa sRGB. Vinte e dois pares têm metas: texto AA/AAA ou contorno ≥3:1. Todos atingiram suas metas. O par restante é o separador decorativo de 1,66:1, explicitamente inadequado para identificar um controle.
- Composição da luz calculada antes da luminância, sem arredondar os canais: título 8,61:1 e descrição 7,91:1 no limite de maior intensidade. A documentação não trata a tabela como certificação integral de acessibilidade.

### Verificações executadas

- Inspeção visual das duas seções em 1440×1000 e 390×844; espécimes, painel de leitura e tabela em mobile também inspecionados. Uma rodada de ajustes e confirmação por DOM/estilos computados. Uma captura adicional de confirmação não retornou e foi interrompida; não é apresentada como evidência obtida.
- Detector Impeccable executado uma vez. Além de Roboto, apontou contraste claro/claro, hierarquia plana e saturação de travessões. A amostra de contorno sobre leitura clara tinha um rótulo claro: foi corrigido para `reading-text`, mantendo o contorno em `reading-link`. A varredura posterior dos textos renderizados das duas seções, considerando o fundo opaco efetivo de seus ancestrais e o tamanho/peso, não encontrou pares abaixo do mínimo. Os pares do gradiente foram tratados separadamente pelo limite conservador.
- O aviso de hierarquia foi confrontado com o navegador: H1 64 px, H2 32, H3 24 e H4 22 no desktop; o detector não interpretou os shorthands em variáveis. A contagem de travessões inclui os nomes técnicos `--ns-*`. Roboto permanece por aprovação anterior. Não se declara detector sem avisos.
- Larguras 360, 390, 768, 1024 e 1440 px: sem overflow horizontal global. Display observado em 44/44/56/56,504/79,8 px; H1 em 40/40/40/45,405/64 px. As métricas visíveis acompanharam essas alterações.
- Tabela de 608 px dentro de região rolável no mobile, sem ampliar a página. Região com nome acessível, foco de 2 px e orientação visível para gesto/setas. ArrowRight deslocou a região em 40 px; scroll horizontal da página permaneceu em zero.
- Teclado: a partir da seção Tipografia, Tab alcançou o link da leitura e Enter ativou `#ns-reading-note`, com foco no destino e Tipografia mantida como seção atual. Próximo Tab alcançou a região da tabela. Skip link também reconfirmado durante a sequência.
- Foco da leitura em `#00647D`, seleção com fundo `#00647D` e texto `#F5F3ED`; texto da aula confirmado em 18 px / 30,6 px. Texto de leitura: 13,03:1; link/seleção clara: 6,07:1; rótulo do contorno claro corrigido: 13,03:1.
- Pares adicionais: texto principal/base 18,09:1; texto principal/elevada 14,22:1; texto secundário/elevada e disabled 8,01:1; CTA normal/hover/active 11,09 / 12,61 / 8,85:1; bordas sobre superfície/elevada 3,62 / 3,19:1; erro/superfície 6,14:1.
- Movimento reduzido: luz e traçado `none`, scroll `auto`; métricas e contraste continuam disponíveis. Submissão de Python no chat reconfirmou prévia e foco na entrada. O comportamento continua sendo uma demonstração local, sem geração real.
- Roboto 400/500/700 carregadas; rede com apenas HTML e três fontes, HTTP 200/304; console sem erros/avisos nas condições verificadas. Sem requisição externa ou download de referência.
- Verificação estática: IDs únicos, âncoras resolvidas, variáveis definidas e recursos relativos presentes. Os quatro recipientes posteriores continuam vazios. SHA256 das três fontes locais e dos quatro catálogos originais conferidos e preservados.

As métricas e a tabela calculada dependem de JavaScript; há aviso em `noscript`, e os tokens permanecem no CSS. Leitor de tela, dispositivo físico e certificação de acessibilidade não foram executados. A integração final continua reservada à Etapa 6.

SHA256 atual do HTML (86.929 bytes): `4cd6abdd206bd208af9f45c536e7823320f9c51278d7e4422d32acfe69d2046f`.

**Etapa atual: 3 concluída e verificada. Próxima: Etapa 4 — Componentes, aguardando aprovação.**

## 16. Entrega da Etapa 4 — Componentes

Autorização: “siga”, após a apresentação da Etapa 3 e a pergunta explícita para avançar à Etapa 4; reiterada durante a execução. A reiteração foi tratada como continuidade desta etapa, sem inferir autorização contínua para as Etapas 5–6.

### Implementação em três partes

- **4A — Controles:** botões primário/secundário/discreto, controles com ícone nomeado, busca, textarea de conversa, validação, helpers, erro e disabled nativo. Tokens da Etapa 3 reaproveitados; altura mínima de ação em 44 px, foco de 2 px, raios e espaçamentos da fundação.
- **4B — Contextos de produto:** biblioteca com três cards de exemplo e filtro real por assunto/título/objetivo, estado vazio e limpeza; navegação de produto por âncoras; conversa local com proposta revisável; aula em superfície clara com três módulos de leitura/prática. Os materiais são autorais ilustrativos, não cursos pesquisados ou publicados.
- **4C — Revisão e ajuda:** modal nativo `dialog` para revisar antes de confirmar uma proposta ou estudar um exemplo; tooltip com descrição acessível, hover/foco/toque e Escape. Os oito tipos exigidos têm visual, tokens, regras, responsividade, motion e estados aplicáveis documentados em “Contrato dos componentes”.

O hero com chat permanece preservado. As três regiões posteriores — Ícones, Movimento e Em conjunto — continuam vazias. Os ícones necessários às ações e a entrada discreta do modal não equivalem à documentação completa da Etapa 5.

### Comportamentos e limites explícitos

- Busca ignora caixa e acentos, atualiza a quantidade anunciada, esconde os cards que não correspondem e permite limpar o estado vazio com retorno de foco.
- Conversa reconhece IA, Python e dados, sempre com resposta local identificada. Mensagem vazia ou fora dos exemplos produz erro explicativo associado ao campo. Edição invalida a proposta/confirmação anterior; a revisão fica indisponível até novo envio válido. Nenhuma chamada a IA, persistência ou publicação foi acrescentada.
- Revisar abre o modal com objetivo e módulos. Confirmar altera o badge e a mensagem da conversa somente após a ação explícita. Reiniciar conversa limpa o exemplo; a indisponibilidade do campo/envio pode ser experimentada por um controle de demonstração separado do fluxo de produto.
- Modal começa pelo título, com o conteúdo no topo mesmo para objetivos longos. Fundo inerte, Tab contido, fechamento por Escape, ação ou clique completo no backdrop. Cancelamento retorna ao acionador; “Estudar este exemplo” leva à aula escolhida. Novo token `--ns-modal-backdrop`: base #080D16 a 82%; cor, RGB, HSL e alfa documentados no contrato.
- Tooltip permanece acessível no trajeto entre o botão e o conteúdo, com uma ponte de hit area no espaço de 8 px. Escape fecha mantendo o foco; toque abre e segundo toque fecha. Ajuda essencial também aparece nos helpers/notas. Não há controles dentro do tooltip.
- Aula conta apenas módulos marcados pelo usuário nesta sessão. É possível avançar, voltar e reiniciar. Não há porcentagem, tempo estimado, vídeo ou execução de agente fictícios. Estado reinicia ao recarregar o documento; navegar por âncoras preserva a sessão.
- Log de conversa limitado a 12rem, com rolagem própria e acesso por teclado. Mensagens longas não expandem indefinidamente a área acima do campo; texto inserido é tratado como texto, inclusive marcação HTML.
- Cards, seções e badges informativos não simulam estados de botão. Active/disabled não se aplicam ao conteúdo; suas ações têm os estados nativos documentados. Operações locais são imediatas: não foi introduzido carregamento artificial.

### Verificações e evidências

- O conector Chrome carregou e inspecionou o DOM, mas a captura de imagem não retornou e foi interrompida. A inspeção visual usou Chromium local via Playwright já instalado, sem adicionar dependência à página. A documentação da biblioteca foi consultada pelo Context7 antes do helper de validação.
- Capturas inspecionadas em desktop 1440×1000 e mobile 390×844: biblioteca, criação, modal e aula. Arquivos em `.cache/neostudy-etapa4/`: `desktop-library.png`, `desktop-create.png`, `desktop-modal.png`, `mobile-library.png`, `mobile-create.png`, `mobile-modal.png` e `mobile-lesson.png`.
- Rodada principal com **40 cenários aprovados**, mais **um cenário direcionado aprovado** após limitar o histórico longo: **41 verificações locais** registradas em [verification.json](../../../.cache/neostudy-etapa4/verification.json). O helper está em `verify.py` na mesma pasta. O cenário direcionado cobre altura, scroll, teclado e revisão após a última mudança do histórico; o relatório registra o SHA atual separadamente das capturas.
- Busca por PYTHON, zero resultados e limpeza; mensagem vazia, assunto não suportado, Shift+Enter sem envio e Enter com envio; objetivo com marcação tratado como texto; confirmação explícita e invalidação ao editar; disabled reversível.
- Modal: foco inicial no título, Tab até fechar, ciclo de Tab/Shift+Tab, Escape, cancelamento, confirmação, retorno de foco e desbloqueio do scroll. Objetivo longo a 390×844: scrollHeight 994 / clientHeight 804, scrollTop inicial zero. Modal comum no mobile: 335 × 663,25 px, contido no viewport.
- Tooltip: foco e Escape, hover e passagem real do ponteiro pelo espaço até o conteúdo, saída completa, clique fora e dois taps em contexto emulado com `is_mobile`/`has_touch`. Limites medidos no mobile: x 27 px e largura 304 px, dentro do viewport. Teste emulado não comprova aparelho físico.
- Aula: abertura a partir da biblioteca, foco na aula, próximo/anterior, três conclusões explícitas e reinício. Navegação técnica manteve Componentes enquanto a navegação de produto indicou Aprender.
- Estados do primário medidos com hover e mouse pressionado reais: normal #4CD2FF, hover #72DEFF, active #24BDEB, texto #080D16. Tab produziu `:focus-visible` com contorno ciano de 2 px.
- Varredura dos **122 elementos com texto renderizado** nos componentes na condição auditada: nenhum par abaixo do mínimo para seu tamanho/peso, usando fundo opaco efetivo. Tokens dos pares reaproveitam as medições da Etapa 3. Esta varredura não certifica todos os estados nem acessibilidade integral.
- Sem overflow global em 360, 390, 768, 1024 e 1440 px; cards em 1/1/2/3/3 colunas. Com movimento reduzido, animação do modal `none`, transições dos botões `0s` e scroll `auto`; interações permaneceram funcionais.
- Após o ajuste final do histórico: 192 px de altura, scrollHeight 369, scrollTop 177, tabindex 0 e overflow auto; revisão e Escape com retorno de foco reconfirmados, sem overflow global.
- Console sem erros/avisos na rodada principal; rede restrita ao HTML e às três fontes locais. Reabertura final no conector Chrome confirmou oito contratos, três seções futuras vazias, navegação em Componentes e fontes carregadas.
- Detector Impeccable executado uma vez nesta etapa: sem aviso de contraste; mantidos os avisos conhecidos de Roboto, leitura estática dos shorthands tipográficos e contagem de `--ns-*` como travessões. Não foi declarado detector sem avisos.
- Verificação estática: IDs únicos, âncoras resolvidas, variáveis definidas, recursos relativos presentes, um H1 e nenhuma URL externa no HTML. Hashes dos quatro catálogos originais e três fontes locais preservados.

Leitor de tela, dispositivo físico, backend de agentes, persistência e publicação não foram testados nem implementados nesta demonstração. A revisão integral do conjunto continua reservada à Etapa 6.

SHA256 atual do HTML (136.234 bytes): `dd3ffe9b841d82c202c9bd2ff67f51c4daecc0eb1012d9cef604e92cec765464`.

**Etapa atual: 4 concluída e verificada. Próxima: Etapa 5 — Ícones e motion, aguardando aprovação.**

## 17. Entrega da Etapa 5 — Ícones e motion

Autorização: “siga”, após a entrega dos componentes e a pergunta explícita para avançar à Etapa 5. Foram implementadas somente as duas seções autorizadas e a unificação dos recursos que elas documentam; a composição final continua vazia.

### 5A — Família de ícones local

- Oito símbolos autorais inline: enviar, avançar, fechar, ajuda, buscar, concluir, conversar e menu. Uma definição por desenho, reutilizada por `use` com referência local. Os desenhos de ação existentes foram reunidos nesse vocabulário; busca, confirmação e conversa também têm espécimes e orientação de uso.
- Grid 24 × 24, traço 1,75, `fill: none`, pontas/encontros arredondados e tamanhos de 16/20/24 px por tokens `--ns-icon-sm/md/lg` e `--ns-icon-stroke`. O traço escala com o desenho; alvos de ação continuam com no mínimo 44 px.
- Envio do hero, setas das ações, ajuda, fechamento do modal e menu compacto passaram a usar os símbolos compartilhados. O menu alterna entre menu/fechar junto do rótulo e de `aria-expanded`. A antiga seta Unicode do link da prévia foi substituída pelo SVG local.
- `currentColor` mantém os papéis de ação, texto, contraste sobre ciano e leitura clara. Exemplos de cor são identificados e acompanhados de texto. SVG redundante fica oculto à tecnologia assistiva e não entra em Tab; ações só com desenho mantêm nome no botão.
- Monograma Neo (32 px, preenchimento pontual) e traçados de capa (1,5 px) têm funções distintas e não foram misturados à família de ações. Não foi introduzido play para conteúdo de leitura/prática.
- Nenhuma biblioteca, fonte de ícones, imagem de marca ou arquivo externo foi incorporado. A origem autoral e as regras de nome acessível estão explícitas no catálogo.

### 5B — Movimento ligado à ação

- Durações existentes centralizadas sem mudar sua intenção: 120 ms para controles, 200 ms para borda/revisão, 320 ms reservado e não aplicado, 4000 ms para entrada de luz, 1200 ms para entrada do percurso e 700 ms para atualização. Easing `cubic-bezier(0.2, 0.8, 0.2, 1)`, com curva representada em SVG.
- Novos tokens `duration-ambient`, `duration-route-enter` e `duration-route-update` substituem os valores literais do hero. Os traçados usam comprimento normalizado para que a revelação corresponda ao desenho completo.
- Laboratório manual com “Revelar percurso”, “Rever luz de entrada” e “Parar demonstração”. Repetir a ação reinicia a transição; parar restaura o conteúdo visível. Eventos reais de fim da animação atualizam o status, sem temporizador de espera artificial ou loop.
- A demonstração é identificada como movimento de traçado/luz, sem representar preparação de curso, progresso ou processamento por agentes. Os textos e controles permanecem disponíveis durante a animação.
- `prefers-reduced-motion` é observado também durante a sessão: interrompe a reprodução, mantém o estado final e informa a preferência atual. Voltar ao modo padrão não inicia o laboratório sozinho. No hero, o deslocamento de 2 px no hover também foi removido na preferência reduzida; a resposta de cor/foco permanece imediata.
- Regras de microinteração documentam controles, percurso, cards, modal, tooltip, badges e leitura. Abertura do modal é finita; fechamento, foco e ajuda não recebem atraso. Não há animação de aula ou reprodução automática de mídia.
- Os quatro catálogos foram reabertos para confrontar vocabulário e declarações de transição. Valores de apresentação das extrações não foram promovidos a comportamento comprovado dos sites. A família e os comportamentos NeoStudy são propostas novas, mantendo as limitações das fontes legadas/parciais.

### Verificações executadas

- **28 verificações locais aprovadas**, vinculadas ao SHA do HTML em [verification.json](../../../.cache/neostudy-etapa5/verification.json). Helper em `.cache/neostudy-etapa5/verify.py`, usando o navegador de teste local disponível.
- Inspeção visual desktop 1440×1000 e mobile 390×844: grade de ícones, tamanhos/cores, curva de easing e laboratório. Capturas: `desktop-icons.png`, `desktop-easing.png`, `desktop-motion.png`, `mobile-icons.png`, `mobile-motion.png`, na mesma pasta de evidências.
- A primeira captura desktop foi feita enquanto a navegação suave ainda deslocava a página; não foi usada como evidência da grade. A captura foi substituída com alinhamento instantâneo apenas no helper, sem mudar o scroll da aplicação. A nova imagem foi inspecionada; não houve correção visual adicional no produto.
- Oito símbolos e oito amostras nomeadas; todas as referências `use` resolveram IDs locais. Tamanhos computados 16/20/24 px, sem fill. SVGs redundantes ocultos e não focáveis; ajuda e fechamento mantiveram nomes acessíveis.
- Tab alcançou os controles do laboratório e Enter reproduziu o percurso. Duração computada 0,7 s, easing correto e uma iteração; ao terminar, animação `none`, sem perda de foco. Repetição manual e parada imediata confirmadas.
- Luz: 4 s, uma iteração, evento de fim real e estado final sem repetição. Mudança da preferência durante luz e traçado interrompeu ambos, preservando a informação visível.
- Em movimento reduzido: laboratório e luz do hero com animação `none`, botão com transição `0s`, scroll `auto` e hover do envio sem transform. A ação de reprodução exibiu o exemplo imediatamente. Restabelecer a preferência padrão manteve o laboratório parado.
- Migração de ícones reconfirmada no modal: símbolo de fechar compartilhado, Escape e retorno ao acionador. No mobile, menu aberto usou o ícone fechar; Escape restaurou ícone menu e foco.
- Larguras 360, 390, 768, 1024 e 1440 px sem overflow global. Grade de ícones em duas colunas nas três primeiras e quatro nas duas últimas. Apenas “Em conjunto” permanece vazio.
- Varredura de 106 elementos com texto renderizado nas duas seções: nenhum par abaixo do mínimo aplicável, considerando fundo opaco efetivo. Os fundos com luz seguem os limites conservadores medidos na Etapa 3. Não se afirma certificação integral de acessibilidade.
- Console sem erros/avisos; rede apenas HTML e três fontes locais. Reabertura final no Chrome confirmou fonte 400/500/700 carregada, navegação em Ícones, oito símbolos e uma seção futura vazia.
- Validação estática: IDs únicos, referências de âncora/símbolo resolvidas, variáveis definidas, assets presentes e um H1. Nenhum recurso externo; o URI padrão `xmlns` de SVG é namespace, não requisição de rede. Fontes e quatro catálogos originais preservados por SHA256.
- Detector Impeccable executado uma vez: avisos conhecidos de Roboto, leitura dos shorthands de fonte e contagem dos nomes `--ns-*` como travessões. Sem aviso de contraste nesta execução; não se declarou detector sem avisos.

Leitor de tela e aparelho físico não foram testados. Os exemplos continuam locais e sem integração com provedores. A revisão final de consistência, conteúdo, acessibilidade e composição ainda pertence à Etapa 6.

SHA256 atual do HTML (158.723 bytes): `5639ebf3a0cd0cd6eb31f70c1928d7aa4dcf624e7595e8a6328a8c4a4295b7ba`.

**Etapa atual: 5 concluída e verificada. Próxima: Etapa 6 — Integração e refinamento final, aguardando aprovação.**

## 18. Entrega da Etapa 6 — Integração e revisão final

Autorização: solicitação do usuário para avançar à “Etapa 6 — Integração e revisão final”. A entrega conclui o catálogo local NeoStudy, mantendo a direção azul-noite/ciano, a tipografia local e as associações das quatro referências. A aprovação desta execução não é apresentada como avaliação humana da aparência final.

### Fluxo integrado e consistência

- O percurso do hero ganhou “Revisar este percurso”, disponível depois de uma resposta local suportada. A revisão apresenta o objetivo enviado e exatamente os módulos exibidos; confirmar abre a aula correspondente. Cancelar/Escape preserva o exemplo e retorna ao acionador.
- “Mais prática” agora acompanha o percurso até a aula: a variação do terceiro módulo inclui uma prática autoral própria. A estrutura dos três cursos passou a ter uma fonte compartilhada entre hero, revisão e aula; foram removidas as duas definições divergentes de conteúdo. O preview inicial sem interação também foi alinhado à amostra de IA.
- Propostas do exemplo de componentes, depois de confirmadas, oferecem “Estudar proposta confirmada”. Editar o objetivo invalida a confirmação e oculta essa ação. A biblioteca mantém a abertura por revisão explícita.
- “Em conjunto” reúne os passos da jornada, links funcionais para a conversa/prévia/aula, síntese das contribuições das referências e retomada da sessão. Sem atividade, mostra que nenhum percurso foi iniciado. Depois da abertura ou da primeira conclusão explícita, informa o percurso atual, os módulos marcados e o próximo passo.
- “Continuar exemplo” retorna ao módulo em que o usuário está. Somente três conclusões explícitas produzem o estado concluído. Reiniciar limpa as marcações; trocar de percurso preserva o progresso de cada exemplo na sessão. A variante com projeto tem estado separado do curso padrão. Recarregar reinicia tudo.
- A navegação técnica agora inclui as sete seções; nenhuma fica vazia. Rodapé e textos deixaram de anunciar etapas futuras já implementadas. Removida uma declaração de fonte redundante; tokens, ícones e componentes compartilhados foram reaproveitados.
- A inspeção visual gerou uma única rodada de ajustes: 8 px entre o campo do hero e suas ações para dar espaço ao foco, e 24 px antes da ação de revisar o percurso. Houve confirmação posterior, sem nova rodada de polimento. Nenhum asset externo foi acrescentado.

### Verificação final executada

Resumo em [final-verification.json](../../../.cache/neostudy-etapa6/final-verification.json). **106 cenários locais aprovados no mesmo SHA256 final**:

- [38 verificações de integração e revisão](../../../.cache/neostudy-etapa6/verification.json), reproduzíveis com `.cache/neostudy-etapa6/verify.py`: conversa → refinamento → revisão → aula, cancelamento, foco, Tab/Shift+Tab, retomada, conclusão, reinício, troca de curso/variante, invalidação do rascunho e recarregamento.
- [40 verificações dos componentes](../../../.cache/neostudy-etapa6/regression4/verification.json), repetindo a rodada principal da Etapa 4 sobre o HTML final: busca e vazio, erro, disabled, tooltip por teclado/hover/toque, modal, estados de botão, aula e recursos locais. Evidências anteriores foram preservadas; esta execução tem pasta própria.
- [28 verificações de ícones e movimento](../../../.cache/neostudy-etapa6/regression5/verification.json), repetindo a Etapa 5 sobre o HTML final. A expectativa de uma composição vazia foi atualizada para nenhuma seção vazia. Reprodução finita, interrupção por preferência reduzida, parada, foco e ícones compartilhados passaram.

Condições e resultados:

- Chromium via Playwright local; inspeção visual desktop 1440×1000 e mobile emulado 390×844. Hero, revisão, aula, composição vazia/ativa e retomada mobile inspecionados; biblioteca, conversa de componentes, ícones e laboratório também confrontados nas capturas das regressões. Imagens em `.cache/neostudy-etapa6/` e subpastas `regression4/` e `regression5/`.
- Nove larguras: 320, 360, 390, 640, 768, 960, 1024, 1440 e 1920 px. Sem overflow horizontal global ou sobreposição entre marca e navegação. Composição em uma coluna abaixo de 1024 px, duas a partir dessa largura. Tabela cromática mantém a rolagem local prevista.
- Texto ampliado a 200% por tamanho da raiz em viewport 1440 px, sem overflow ou sobreposição no header. O viewport de 640 px também foi conferido como cenário de reflow; isso não é apresentado como operação real do zoom do navegador.
- Teclado: skip link, âncora de composição, retorno ao campo abaixo do header, revisão, ciclo de Tab/Shift+Tab, Escape, retorno ao acionador e retomada com foco na aula. Menu compacto fecha depois de seguir para “Em conjunto”.
- Objetivo longo na revisão mobile: área interna rolável, início no topo e limites dentro do viewport. Marcação fornecida pelo usuário tratada como texto. Contexto de toque emulado completou conversa, revisão e abertura de aula.
- Varredura de 654 elementos com texto renderizado no estado auditado: nenhum contraste abaixo de 4,5:1 para texto normal ou 3:1 para texto grande. Os fundos com luz mantêm os limites conservadores documentados na Etapa 3; a varredura não certifica todos os estados ou o uso com leitor de tela.
- Fontes Roboto 400/500/700 carregadas. IDs únicos; âncoras, relações ARIA, símbolos e tokens resolvidos; um H1; recursos relativos presentes. Hashes das três fontes e dos quatro catálogos originais preservados.
- Sem erros/avisos de console ou recursos HTTP ausentes nas rodadas. Rede restrita ao HTML e às fontes locais; sem requisições externas. O namespace SVG é metadado, não requisição.
- Detector Impeccable executado uma vez antes dos ajustes finais de espaçamento/texto. Manteve os avisos conhecidos sobre Roboto aprovada, leitura estática dos shorthands tipográficos e contagem de nomes `--ns-*` como travessões; sem aviso de contraste. Os tamanhos efetivos e o contraste foram medidos no navegador. Não se declara detector sem avisos.

### Limites e entrega

O resultado é um design system HTML funcional com conteúdo demonstrativo autoral. Não implementa geração real por agentes, backend, cadastro de usuários, persistência ou publicação. Leitor de tela, aparelho físico, Firefox e WebKit não foram testados. As fontes legadas Prime/Netflix e capturas parciais FIAP/DataCamp mantêm as limitações da seção 2; não se atribui a elas comprovação dos comportamentos novos.

Prévia local: `http://127.0.0.1:8767/design_system.html`. Saída portátil: `design_system.html`, pasta `assets/` e os dois registros Markdown juntos. Não depende da pasta `.cache` para funcionar; ela contém apenas evidências e helpers de verificação.

SHA256 final do HTML (168.753 bytes): `1c1e16a492337e86bd5799b4fc19042b36d707d5dbf67646d4748449b8b7c290`.

**Etapa atual: 6 concluída e verificada. Nenhuma etapa de implementação do catálogo pendente. Entrega disponível para avaliação final do usuário.**
