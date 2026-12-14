# neostudy — design system composto · referências e progresso

Saída prevista: `design-system/new/neostudy/design_system.html` (+ `assets/`).
Etapa atual: **6 — Integração concluída; aguardando aceite humano**. Etapas 0–5 e o conceito “Sala e Bancada” aprovados em 2026-12-14.

---

## 1. Inventário e associações

| # | Referência | Site/captura correspondente | Evidência da associação | Limitações |
|---|---|---|---|---|
| A | `design-system/original/Neostudy/neostudy — Design system.html` | — (é o próprio protótipo do produto, não captura de site) | Bundle com 12 páginas (Fundamentos, Componentes, Início, Estúdio, Série, Aula, Publicar, Criar curso 1–5). Desempacotado para leitura no scratchpad; o original não foi alterado. | Estilos inline, sem tokens.json; fontes embutidas só no subconjunto *latin* (cobre português). |
| B | `design-system/original/postech.fiap.com.br` | `sites/postech.fiap.com.br_curso_agentes_de_ia` | `generation-report.source.source_id` = `capture.json.capture_id` = `349572e0-2089-4750-b497-c923756d213f`; mesma `origin_url`. | Captura só desktop, `quality: partial`; várias imagens não reabrem offline (placeholders quebrados nas dobras 5–8). |
| C | `design-system/original/media.netflix.com` | `sites/media.netflix.com-both` | `source_id` = `capture_id` = `7d82bc00-edb0-4438-b36a-f608f178d3f9`. Divergência menor: relatório diz `/en/`, captura diz `/` (redirecionamento; mesmo ID). | `quality: partial`. Desktop e mobile disponíveis. |
| D | `design-system/original/netflix` (legado) | **sem captura em `sites/`** — usa o `index.html` + `assets/` da própria pasta como fonte | Rodapé do catálogo: “Extracted from Netflix.com — reference only”. | Catálogo legado (sem tokens/catalog-model/evidence). Pôsteres não carregam offline (lazy-load). Tratada como referência incompleta. |

Inspeção visual feita com Playwright local (rede externa bloqueada): hero e dobras do site FIAP offline, página inteira do Media Center (desktop), catálogo legado Netflix e seu `index.html`, catálogo gerado da Postech. O Neostudy foi lido pelo markup (as páginas dependem do runtime do bundle).

## 2. Matriz comparativa

Legenda: **H** herdar · **A** adaptar · **D** descartar.

| Padrão | Neostudy (A) | Postech FIAP (B) | Netflix Media Center (C) | Netflix legado (D) | Decisão no sistema novo |
|---|---|---|---|---|---|
| Modelo mental | Curso = série, módulo = temporada, aula = episódio. Princípios: uma decisão por vez, praticar > assistir, fonte à vista, humano aprova. | Pós-graduação, fases e microcertificações. | Calendário de lançamentos por mês. | Linhas temáticas de títulos. | **H (A)** como linguagem de produto; **A (B)** microcertificação → “conquista por temporada”. |
| Tipografia | Bricolage Grotesque 500/700 (títulos), Instrument Sans 400–700 (UI), JetBrains Mono (código). Escala 56/40/28/20/16/14. | Gotham HTF 300 em CAIXA ALTA gigante (80–96px), tracking aberto; Flecha (serifa) pontual. | Netflix Sans; 40px máx; semibold. | Netflix Sans bold. | **H (A)** famílias (OFL, já embutidas). **A (B)** contraste: display enorme + rótulos em caixa alta rastreada; nada de Gotham/Flecha (proprietárias). **D (C, D)** Netflix Sans. |
| Cor | bg `#0B0D12`; lima `#C8F560` = ação/progresso; lilás `#9DB0FF` = IA; tema claro para leitura. | Preto + magenta `#ED145B`; cinza claro `#E3E3E3` em blocos. | `#0F0F0F`/`#161616`, vermelho `#E50914`, faixas de luz rosa/azul no hero. | Preto, vermelho, branco. | **H (A)** paleta e semântica. **A (C)** faixas de luz como grafismo, recoloridas em lima/lilás/rosa. **D** magenta e vermelho como CTA (conflitam com lima e com `danger`). |
| Grid / estrutura | max 1200, padding 32, cards em `auto-fill minmax(250px)`. | Grade de **linhas finas** (`rgba(255,255,255,.14)`) dividindo hero em células; colunas assimétricas. | Grade de pôsteres 6 col., rails. | Rails horizontais com seta. | **H (A)** container; **A (B)** linhas finas como estrutura editorial do catálogo e dos heros; **A (C/D)** rails. |
| Espaçamento | Base 4: 4 8 12 16 24 32 48 64. | 8…100 (seções muito arejadas). | 4…59, denso. | — | **H (A)** + `96` novo para seções (ritmo de B). |
| Raio | chip 999 · botão 10 · card 16 · tela 24. | Retos (0) e pílulas. | 4px. | Pílulas, hero com base curva. | **H (A)**. **D** 4px da Netflix; **A (B)** cantos retos só em “molduras” de linha fina. |
| Navegação | Top bar: logo, Início/Estúdio/Publicar, “Criar curso”, avatar. | Logo + botão MENU central contornado; barra fixa inferior de aviso (“Vagas limitadas”). | Top bar com idioma, CTA vermelho, busca. | Top bar mínima + “Sign In” pílula. | **H (A)** top bar. **A (B)** barra fixa inferior → “faixa de próximo passo” (revisões, publicação). **D** cookie bar e WhatsApp. |
| Hero | “Continue de onde parou · T2 E3” com CTA. | Imagem de túnel de luz + display em caixa alta + metadados com separadores (100% ONLINE · 360 HORAS). | Faixas de luz verticais + busca centralizada. | Card hero com base curva + CTA pílula. | **Composição protagonista**: sala escura com faixas de luz (C) dividida por linhas finas (B), display Bricolage gigante, metadados em linha (B) e card “Continuar T2 E3” (A). |
| Capas / imagem | Capas **geradas** em SVG (fundo sólido + traço do tema, título sobre a capa), 16:9, barra de domínio. | Fotografia e grafismo de luz. | Pôsteres 2:3 com data abaixo. | Pôsteres em rails. | **H (A)** capas generativas (sem fotos de terceiros). **A (C)** variante pôster 2:3 e legenda de data/atualização. **D** pôsteres e fotos reais (direitos). |
| Componentes | Botões (primário lima, secundário, agente contornado, ghost), chips de tipo e status, input com anexo, capa, episódio (3 estados), chat do agente, passos da pesquisa, contexto/fontes, quiz, desafio de código, checklist de publicação. | Anel de conquista, trilha de 5 achievements, cards de preço, lista de benefícios com check, FAQ. | Chips de filtro com ícone, card de notícia com imagem + “Read more”, botão contornado “Show more”. | Rail com setas, CTA pílula flutuante. | **H** todo o repertório A. **A (B)** anel + trilha → progresso de temporada; lista com check → requisitos de publicação; FAQ → acordeão. **A (C)** chips de filtro, card destaque com imagem, “mostrar mais”. **A (D)** rail com setas. **D** cards de preço, captura de e-mail. |
| Superfícies / sombras | Cards `#131722` + borda `#2A3142`, sem sombra. | Planos chapados preto/cinza. | Sombras suaves; gradiente sobre imagem. | Vidro/blur no hero. | **H (A)** borda em vez de sombra; **A (C)** gradiente de legibilidade sobre capas; sombra só em camadas flutuantes (modal, popover). |
| Ícones | Traço 1.8, 24px, linecap round. | Ícones finos, setas. | Ícones de categoria 16px. | Chevrons. | **H (A)** linguagem de traço; conjunto próprio em SVG inline. |
| Motion | Não documentado. | `cubic-bezier(.16,1,.3,1)`, `(.22,1,.36,1)`, 200–450ms. | `cubic-bezier(.4,0,.2,1)`, 150–700ms. | Hover de capa. | **A (B)** easings como base; **A (C)** durações curtas. Hover de capa com elevação = **proposta nova** (sem evidência de comportamento capturado). |
| Responsivo | Desktop 1280–1440 apenas. | Desktop apenas (captura). | Desktop + mobile (grade 2 col., top bar compacta). | — | **A (C)** comportamento mobile; rails roláveis com scroll-snap. |

## 3. Direção visual

> **Revisão aprovada em 2026-12-14** — o conceito abaixo substitui a tese inicial (“Sala de estreia”) e os pesos percentuais, que eram arbitrários. Os critérios originais (modelo do produto, evidência, sem marca de terceiros, uma cor de ação, acessibilidade) continuam como **filtros**; o conceito define o que torna o resultado excelente.

**Conceito: “Sala e Bancada”.** O app tem dois momentos e cada referência é a melhor em um deles.

- **Sala — descobrir e continuar** (Início, Série, conquistas). Sempre escura, mesmo no tema claro. Imagem é a interface (C), rails com nomes de intenção e prévia ao passar o mouse (D), display gigante, numerais como grafismo e linhas finas (B), faixas de luz (C).
- **Bancada — praticar e criar** (Aula, Prática, Estúdio, Publicar). Calma e legível: semântica lima/lilás e estados do agente (A); segue o tema escolhido (claro para leitura longa).
- **Transição**: ao entrar no episódio, a capa encolhe e vira o cabeçalho da aula.

O que se pega de melhor em cada referência:

| Referência | Mecanismo de força adotado |
|---|---|
| A · Neostudy | Modelo série/temporada/episódio; lima = ação humana, lilás = IA; pesquisa visível do agente; fonte sempre à vista; humano aprova; estados do episódio. Base **funcional**, não visual. |
| B · Postech | Contraste de escala extremo (display ~100px × rótulo 12px); **numerais como grafismo** (Bricolage peso 200, verificado); assimetria com linhas finas; progresso como **credencial** (anel + trilha de conquistas). |
| C · Media Center | **Imagem como interface**; navegação pelo **tempo** (“Revisar esta semana”, “Fontes atualizadas em dezembro”); card com texto sobre a imagem; faixas de luz. |
| D · Netflix legado | Rails com nome de **intenção** (“Antes que você esqueça”, “Para destravar sua vaga”); backdrop com gradiente; “continue”; card que expande com prévia. |

**Gerador de capas (aprovado no lugar de fotografia).** Cada série recebe key art original gerada a partir de `título + tema + paleta`: fundo profundo, faixas de luz determinísticas (semente = título), motivo de traço do assunto (herdado das capas Neostudy, ampliado), granulação e vinheta de legibilidade. Formatos: **backdrop 16:9**, **pôster 2:3**, **quadrado 1:1**. O título é HTML sobre a arte (acessível, quebra de linha real); sem JS cai para a cor sólida da paleta.

Critérios de “muito melhor” (avaliados nas Etapas 2 e 6):
1. **Teste da marca** — sem o logo, a tela ainda é neostudy (não Netflix, não dashboard genérico).
2. Um protagonista por tela; contraste de escala ≥ 6:1 entre display e rótulo.
3. Na Sala, a arte ocupa mais área que o cromo da interface.
4. Variantes e estados comparáveis lado a lado, sem jornada.
5. Cada amostra comparada em captura de tamanho equivalente com a referência que a inspira.

Conflitos resolvidos:
- *Três cores quentes de ação* (lima, magenta, vermelho) → só lima é ação; vermelho/magenta saem para não competir com `danger`.
- *Raio 4px (Netflix) × 0 (FIAP) × 10/16 (Neostudy)* → Neostudy; o “reto” sobrevive só nas molduras de linha fina.
- *Display em caixa alta fina (FIAP) × Bricolage bold (Neostudy)* → Bricolage em tamanho grande, caixa normal; a caixa alta rastreada vira papel de **rótulo/eyebrow**.
- *Fotografia (Netflix/FIAP) × capas geradas (Neostudy)* → capas geradas; luz e gradiente fazem o papel da fotografia no hero.

Decisões que produzem a identidade:
1. Gerador de capas (key art própria) como imagem do produto.
2. Numerais finos gigantes (T2 · E3 · 62%) contra títulos Bricolage bold e rótulos em caixa alta rastreada.
3. Modo Sala (escuro, imagem, linhas finas, faixas de luz) × modo Bancada (calmo, legível, segue o tema).
4. Dupla semântica lima/lilás visível em todos os componentes.
5. Progresso como credencial (anel/trilha) e faixa fixa inferior de “próximo passo”.

## 4. Tokens principais

| Token | Valor | Origem |
|---|---|---|
| `--ns-bg` | `#0B0D12` | extraído (A) |
| `--ns-bg-deep` | `#06070A` | adaptado (B `#000`, C `#0F0F0F`) — “sala” dos heros |
| `--ns-surface` / `-2` / `-3` | `#131722` / `#1B2030` / `#232A3D` | extraído (A) / extraído (A) / novo |
| `--ns-line` | `#2A3142` | extraído (A) |
| `--ns-hairline` | `rgba(255,255,255,.12)` | adaptado (B `.14`) |
| `--ns-text` / `--ns-muted` | `#F4F6FA` / `#A3ACBD` | extraído (A) |
| `--ns-primary` / `--ns-on-primary` | `#C8F560` / `#101405` | extraído (A) |
| `--ns-agent` | `#9DB0FF` | extraído (A) |
| `--ns-success` / `-warning` / `-danger` | `#5EDC9E` / `#FFB857` / `#FF8A93` | extraído (A) |
| `--ns-glow-pink` | `#FF9CCB` | extraído (A, capa) — usado nas faixas de luz (papel de C) |
| capas `--cover-*` | `#1E2A5E`, `#143D33`, `#4A1F3D` (+2 novas) | extraído (A) + novo |
| tema claro | bg `#F7F8FA`, surface `#FFF`, text `#141821`, muted `#525C6E`, primary-text `#3F5C00`, agent `#3446B8`, success `#0F6B43`, danger `#A8202D` | extraído (A) |
| fontes | Bricolage Grotesque 500/700 · Instrument Sans 400/500/600/700 · JetBrains Mono 400/600 | extraído (A), arquivos locais |
| escala | 112/88 (novo, ritmo B) · 56/60 · 40/46 · 28/34 · 20/26 · 16/24 · 14/20 · 12/16 eyebrow `+.14em` | extraído (A) + novo/adaptado (B) |
| espaço | 4 8 12 16 24 32 48 64 **96** | extraído (A) + novo |
| raio | 999 · 10 · 16 · 24 | extraído (A) |
| motion | `--ease-out: cubic-bezier(.16,1,.3,1)`, `--ease-std: cubic-bezier(.4,0,.2,1)`; 150 / 250 / 450 ms | extraído (B, C) |

Contraste será **medido** na Etapa 3 (não afirmado aqui).

## 5. Arquitetura do catálogo

Um único `design_system.html` com CSS e JS próprios embutidos, `assets/fonts/*.woff2` (Bricolage, Instrument, JetBrains — OFL, extraídos do bundle Neostudy) e SVGs inline. Nenhuma requisição externa.

Seções: 0 Abertura (hero) · 1 Princípios · 2 Tipografia · 3 Cor (escuro/claro) · 4 Layout (container, grade de linhas, densidades, rails) · 5 Componentes (bibliotecas comparáveis) · 6 Padrões de agente/IA · 7 Cenas de aplicação (Início, Série, Aula) · 8 Ícones · 9 Motion · Rodapé com proveniência resumida.

### Cobertura prevista por família

| Família | Variantes | Estados |
|---|---|---|
| Botão | primário (lima), secundário, agente (contorno lilás), ghost, destrutivo-texto; sm/md/lg; só ícone | default, hover, active, focus, disabled, carregando (ilustrado) |
| Chip / tag | tipo de episódio (Teoria/Prática/Quiz/Projeto), status (Gerado por IA, Aprovado, Revisar, Falhou), filtro selecionável (C) | default, selecionado, focus, disabled |
| Campo | texto, compositor do agente (anexo + enviar), select, textarea | default, focus, ajuda, erro, disabled |
| Abas / segmentado | Temporadas, Teoria/Prática/Quiz/Desafio | ativo, hover, focus |
| Capa de série | 16:9 com barra de domínio; pôster 2:3 com legenda (C); “comunidade” com data de atualização | default, hover/foco (elevação — proposta) |
| Rail | linha de capas com setas (D) e scroll-snap | setas desabilitadas nas pontas |
| Card “continuar” | hero de retomada (A) | — |
| Episódio | dominado, em andamento, rascunho, bloqueado | hover, focus |
| Progresso | barra de domínio, anel de conquista (B), trilha de temporada (B) | 0 / parcial / completo |
| Stepper | Criar curso 1–5 com contagem de arquivos | concluída, atual, futura, desatualizada |
| Agente | bolha do agente, bolha do usuário, respostas rápidas, passos da pesquisa | concluído, em andamento, na fila, aguardando aprovação, **falhou + tentar de novo** |
| Fonte / contexto | arquivo enviado, vaga, livro, vídeo; papel (Base / Apoio / Estilo) | lido, lendo, erro |
| Avaliação | opção de quiz, explicação; resultado de testes | correta, incorreta, não respondida; passou / falhou |
| Checklist de publicação | requisito atendido / pendente / bloqueante | — |
| Navbar + faixa inferior | top bar desktop/mobile; faixa “próximo passo” (B) | — |
| Modal | confirmar publicação | abrir/fechar, foco preso, retorno de foco |
| Tooltip / toast | dica de ícone; aviso “fontes atualizadas” | foco e hover |
| Acordeão | perguntas / detalhes das fontes (A de B FAQ) | aberto/fechado |

Descartes justificados: cards de preço (fora do app), captura de e-mail, cookie bar, botão WhatsApp, pôsteres reais, logotipos de terceiros, avatar/voz clonada como componente visual (fica só como opção de formato na cena do Estúdio).

## 6. Esquema visual

Abertura (desktop ~1440):
```
┌──────────────────────────────────────────────────────────────────────┐
│ neo●study   Fundamentos Cor Componentes Agente Cenas Motion   [tema] │
├───────────────┬──────────────────────────────┬───────────────────────┤ ← linhas finas (B)
│ ░▌ faixas de  │ DESIGN SYSTEM · V1 · 2026    │                       │
│ ░▌ luz lima / │ Aprenda fazendo.             │  ┌ Continue · T2 E3 ┐ │ ← card flutuante (A)
│ ░▌ lilás/rosa │ Em temporadas.  (112px)      │  │ capa  ▬▬▬▬▬ 62%  │ │
│               │ série · temporada · episódio │  └──────────────────┘ │
│               │ [▶ Explorar componentes] [Ver tokens]                │
│               │                              │ ┌ Agente ✦ pesquisa ┐ │
│               │ 4 PRINCÍPIOS · 3 FONTES · AA │ │ ✓ ✓ ◌ ○           │ │
├───────────────┴──────────────────────────────┴───────────────────────┤
│ rail de capas generativas  ▢ ▢ ▢ ▢ ▢ ▢ ›                             │
└──────────────────────────────────────────────────────────────────────┘
[ faixa fixa inferior: 2 aulas para revisar · Revisar hoje → ]
```

Trecho representativo (Componentes › Botão) e versão estreita (~390):
```
BOTÃO ────────────────────────────── 05.1     │  BOTÃO            05.1
Primário  Secundário  Agente  Ghost           │  [Primário      ]
[■ Criar] [□ Ver fontes] [✦ Perguntar] Cancel │  [Secundário    ]
 sm / md / lg     ícone                       │  [✦ Agente      ]
 default hover active focus disabled ← grade  │  estados → rolagem horizontal
 ▸ Tokens e acessibilidade (detalhes)         │  ▸ Tokens e acessibilidade
```
No mobile: navegação vira barra rolável fixa, grade de linhas vira coluna única, rails mantêm scroll-snap, faixa inferior encolhe para ícone + texto curto.

## 7. Plano incremental

| Etapa | Entrega | Verificação |
|---|---|---|
| 1 Fundação | HTML semântico, fontes locais, reset, tokens CSS (escuro/claro), nav por âncoras, seções vazias, grade de linhas, `prefers-reduced-motion` | Âncoras, fontes carregadas, zero requisições externas, 1440/390 |
| 2 Hero | Abertura com faixas de luz animadas, display, card “continuar”, card do agente, rail | Captura desktop/mobile comparada às referências; foco; reduced-motion |
| 3 Tipografia e cor | Escala com specs; amostras por papel; tema claro; contraste medido via script | Tabela de contraste medida |
| 4 Componentes | 4a ações/chips/campos · 4b capas/rails/episódios/progresso · 4c agente/fontes/avaliação · 4d nav/modal/tooltip/toast/acordeão · 4e cenas (Início, Série, Aula) | Teclado, foco, modal, tooltip por foco, rótulos |
| 5 Ícones e motion | Conjunto de ícones de traço, tokens de motion, demonstrações | reduced-motion |
| 6 Integração | Revisão visual e técnica completa | Avaliação por dimensão, console, overflow, mobile |

## 8. Assets a reutilizar

- Fontes OFL do bundle Neostudy (`Bricolage Grotesque`, `Instrument Sans`, `JetBrains Mono`, subconjunto latin) → `assets/fonts/`.
- Motivos SVG das capas do Neostudy (redesenhados como SVG inline).
- Nenhuma imagem da Netflix ou da FIAP (direitos de marca/conteúdo).

## 9. Progresso

- [x] Etapa 0 — análise e plano (2026-12-14)
- [x] Etapa 1 — fundação (2026-12-14)
  - `design_system.html`: head, `@font-face` local (fontes variáveis: Bricolage 200–800, Instrument 400–700, JetBrains 100–800), reset, tokens `--ns-*` escuro/claro, topbar fixa com nav por âncoras + seção ativa + alternância de tema, skip link, 10 seções com cabeçalho numerado, seção **Layout** já demonstrada (grade 12 col., containers, espaço, moldura de linhas finas, raios, densidades), rodapé, `prefers-reduced-motion`.
  - `assets/fonts/`: 3 woff2 extraídos do bundle Neostudy + `OFL-LICENSES.txt` (licenças copiadas do comentário do bundle).
  - Verificado (Playwright, 1440 / 390, escuro e claro): 3 fontes `loaded`; 0 requisições externas; 0 falhas; 0 erros de console; 11 âncoras, nenhuma quebrada; sem overflow horizontal (a nav rola dentro do próprio container no mobile); topbar sticky em `top:0`; clique em âncora marca `aria-current`.
  - Corrigido: `preload` com `crossorigin` falhava em `file://` (CORS) → removido.
  - Limitações: subconjunto latin apenas (sem latin-ext); o contraste ainda não foi medido (Etapa 3). O skip link existe, mas o teste por teclado fica para a Etapa 6.
- [x] Revisão do conceito — “Sala e Bancada” + gerador de capas aprovados (2026-12-14)
- [x] Etapa 2 — hero (2026-12-14)
  - Fundação ampliada: modo `[data-mode="sala"]` sempre escuro (redeclara os tokens escuros dentro do tema claro); tokens `--text-numeral`/`--weight-numeral: 200` (eixo de peso 200–800 e `opsz` verificados no arquivo; **não há eixo de largura**); paletas de capa `ocean` e `ember` (novas); token `--grain`; botão e chip base (a biblioteca completa fica para a Etapa 4); sprite de ícones de traço.
  - **NSCover** (gerador de capas): SVG determinístico por `título + motivo`; 7 paletas × 7 motivos (`nodes`, `bars`, `blocks`, `waves`, `orbit`, `flow`, `brackets`); formatos backdrop/pôster/quadrado; título em HTML com tamanho por container query; granulação e vinheta em CSS; sem JS, cai para um gradiente da paleta.
  - Abertura = cena Sala: backdrop gerado + faixas de luz animadas (C), moldura de linhas finas (B), numeral “T2 · E3” em peso 200 (B), título Bricolage 700 (A), chips com selo de IA lilás, três ações (lima / vidro / agente), painel de **credencial** com anel de domínio + trilha de temporadas + data das fontes (B + A + C), rail “Antes que você esqueça” com 7 pôsteres, datas da semana e prévia no hover/foco (D).
  - Verificado (Playwright): 0 requisições externas, 0 erros, 21 âncoras válidas, sem overflow de página (1440/390); a Sala continua escura no tema claro; as setas do rail habilitam e desabilitam; com `reduced-motion`, a animação cai para ~0 e o conteúdo fica visível (opacity 1).
  - Corrigido: um `<style>` dentro do SVG vazava para o documento (trocado por atributos); o título da capa aparecia por baixo da prévia (agora é ocultado); os nós do backdrop estavam grandes demais (reduzidos, raiz com halo).
  - Avaliação visual: identidade **forte** (numerais + capas + lima/lilás; sem o logo continua neostudy); composição **forte** (um protagonista; numeral 196px × rótulo 12px ≈ 16:1); imagem **forte** nos pôsteres e **adequada** no backdrop (atmosférico, o motivo pouco legível atrás do painel); interação **adequada** (prévia só no hover/foco; no toque, abre direto); mobile **adequado**.
  - Em aberto: contraste do texto sobre a arte (medição na Etapa 3); faixas de luz próximas do hero do Media Center (adaptação intencional, recolorida); as âncoras das ações apontam para seções ainda vazias.
- [x] Etapa 3 — tipografia e cores (2026-12-14)
  - **Princípios**: 4 células em moldura de linhas finas, numeral 01–04 peso 200 e um sinal concreto por princípio (botão lima, barra de domínio, chip de data da fonte, chip de aprovação da IA).
  - **Tipografia**: espécimes das 3 famílias com os pesos disponíveis; nota de carregamento/fallback; escala de 15 papéis (numeral, h1–h6, body-lg/body/body-sm, label, eyebrow, caption, helper, code), cada um com família, peso, tamanho/altura (incluindo o valor no mobile), tracking e caixa; comparação “Dois modos, uma voz” (Sala × Bancada).
  - **Cor**: papéis primary (lima = você) e secondary (lilás = IA) em destaque; paletas escura e clara **geradas por JS a partir dos tokens computados** (HEX, opacidade e, em detalhes, RGB/HSL); 7 paletas de capa (renderizadas pelo NSCover); 4 gradientes; matriz de estados (default/hover/active/focus/disabled × primary/IA/neutro/campo, marcada como estática); tabelas de contraste calculadas dos tokens.
  - Tokens novos ou ajustados após a medição: `--ns-line-strong` (borda de campo ≥3:1: escuro `#6B7489`, claro `#848D9D`); `--ns-progress` (lima não-texto: escuro `#C8F560`, claro `#5A8A00`, porque o lima no fundo claro media 1,18:1); `--ns-subtle` escuro `#6F788A→#7C8598` (4,37→5,24) e claro `#6B7486→#626B7C` (4,42→5,05); `--text-h5`; `--ns-focus-ring` redeclarado no tema claro; seletor `[data-theme="dark"]` para painéis.
  - **Contraste medido** (JS na página + recálculo independente em Python): escuro 25/25 e claro 16/16 pares aprovados (os pares decorativos foram declarados à parte). Uma diferença de 0,03 vem só do arredondamento hex do composto de `agent-soft`. Os títulos brancos sobre as 7 paletas de capa ficam entre 11,8 e 14,5:1, no pior caso (sem vinheta).
  - Corrigido na inspeção: “Lima é você/Lilás é a IA” renderizava com 14px (a especificidade de `.role p`); no mobile, a escala tipográfica ganhava uma coluna fantasma (`grid-column:2` herdado) e o rótulo do subtítulo se sobrepunha ao título.
  - Verificado: 0 requisições externas, 0 erros, sem overflow (1440/390, escuro e claro); o skip link fica fora da tela, aparece no Tab e leva ao conteúdo (o que aparecia nas capturas era artefato da captura por elemento).
  - Avaliação visual: fundamentos **fortes** (amostras lideram; detalhes recolhidos em `details`); papéis de cor com presença de marca; o painel Sala da comparação de modos tem o motivo encostando no texto (aceitável, vinheta lateral).
  - Limitação: o preenchimento lima no tema claro tem 1,18:1 contra o fundo (o botão é identificado pelo texto, 14,84:1); se for preciso, a Etapa 4 pode dar ao botão primário uma borda no tema claro.
- [x] Etapa 4 — componentes (2026-12-14), em 5 subpartes
  - **4a** Botão (5 hierarquias, 3 tamanhos + ícone, estados default/hover/active/focus/disabled + carregando ilustrado, variante vidro sobre arte); Chip (tipo, 6 estados, filtro com `aria-pressed` e desabilitado); Campo (texto com ajuda, erro com `aria-invalid`, select, desabilitado com motivo, textarea, **compositor do agente** com anexo e enviar); Abas (WAI-ARIA, setas/Home/End) e segmentado.
  - **4b** Capa (3 formatos com badges; **grade por tempo** com filtros de mês, inspirada no Media Center); Episódio (dominado, em andamento, rascunho, bloqueado + variante com miniatura); Progresso (barras de 3 alturas, anel 0/parcial/completo como credencial, trilha de criação concluída/atual/desatualizada/futura).
  - **4c** (seção Agente) Conversa (bolhas, respostas rápidas, digitando); Pesquisa (concluído, em andamento, na fila, aguardando aprovação, **falhou + tentar de novo + pular**); Fontes (lido, lendo, erro; papel escolhido em select); Avaliação (quiz interativo com correta/incorreta em texto + explicação; editor; resultado de testes); Checklist de publicação (atende/revisar/bloqueia).
  - **4d** Navegação (barra Bancada sólida, barra Sala transparente, abas inferiores no mobile — **proposta nova**; faixa “próximo passo” adaptada da Postech); Modal (`<dialog>`, checklist, retorno de foco); Tooltip (hover/foco, Esc dispensa — WCAG 1.4.13); Aviso (3 variantes estáticas + demonstração ao vivo com `role=status`, 6s com pausa no hover/foco); Acordeão (`details`).
  - **4e** Cenas: **Início** (Sala: hero compacto, rail “Minhas séries”, faixa de próximo passo), **Série** (Sala: backdrop, abas de temporadas, episódios, credencial, atualidade), **Aula** (Bancada: capa encolhida no cabeçalho, segmentado de formato, abas da aula, editor, quiz bloqueado com motivo, temporada e tutor).
  - Cada família tem um `details` com tokens, acessibilidade, responsivo e motion; as amostras estáticas estão identificadas.
  - **Verificação de interação** (Playwright, 23/23): abas por teclado (setas, End, circular), painel oculto de verdade; modal abre, mantém o foco dentro, Esc fecha e o foco volta ao gatilho; tooltip visível no foco e dispensável com Esc mantendo o foco; quiz (errada e correta em texto, explicação, reinício); chip de filtro alterna; aviso entra na região `role=status`; todos os campos rotulados; ids únicos; todos os `<use>` com símbolo existente; todos os botões com nome acessível; 0 erros de console.
  - Saúde: 0 requisições externas, 81 âncoras válidas, sem overflow em 1440/390 (escuro e claro).
  - Corrigido: `[hidden]` era anulado por `.stack` (regra global `[hidden]{display:none!important}`); overflow de 565px no mobile (itens de grid com `min-width:auto` e coluna fixa de 390px); cabeçalho das famílias com chip solto; linha sob a barra da Sala; episódios cortados e miniatura espremida no mobile.
  - Observado, não é bug: a cauda do “Q” da Bricolage passa sob as letras seguintes (parece sublinhado em “Quando usar RAG?”).
  - Avaliação visual: repertório **forte** (variantes e estados comparáveis lado a lado, sem jornada); identidade **forte** nas cenas (Sala com arte/numeral, Bancada calma, capa encolhida como transição); informação **adequada** (descrições curtas, specs recolhidas).
  - Limitações: os estados de hover/active/focus nas amostras são estáticos (classes `is-*`); pesquisa, fontes “lendo”, editor e “Rodar testes” são demonstrações sem execução real; os filtros da grade não refazem a busca.
- [x] Etapa 5 — ícones e motion (2026-12-14)
  - **Ícones**: grade de construção (24 · área útil 20 · traço 1,8, ilustrada); regras (traço e pontas redondas; play sólido; check/x com 2,2; `currentColor`; ✦ exclusivo da IA em lilás); 5 tamanhos (13/16/20/24/40); **biblioteca de 28 ícones montada por JS a partir do próprio sprite**, com o significado de cada um; faça/evite (ícone + texto para estado; nome acessível em botão de ícone; não usar ✦ em ação humana). Origem: linguagem do protótipo neostudy, ampliada; nenhum ícone de terceiros.
  - **Motion**: curvas `--ease-out` (.16,1,.3,1 · Postech) e `--ease-std` (.4,0,.2,1 · Media Center) desenhadas; trilhos ao vivo das durações 150/250/450; laboratório (anel com “Repetir”, capa com hover/foco — proposta nova, agente trabalhando); **transição Sala → Bancada** (a capa encolhe para o cabeçalho da aula — proposta nova, assinatura do conceito); inventário de 10 animações com o comportamento em movimento reduzido.
  - **Movimento reduzido**: interruptor “Simular movimento reduzido” (classe `html.rm`, mesmas regras da media query); já vem marcado quando o sistema pede redução.
  - Verificado (Playwright, 12/12 + regressão de interações 23/23, sem overflow em 390): grade de ícones = 28/28 símbolos; trilhos chegam ao fim; a transição anima (290px aos 80ms → 96px) e anuncia `aria-pressed`; a simulação para as faixas de luz, torna a transição instantânea e mostra o anel já preenchido; com `reduced_motion=reduce` do sistema, o interruptor vem marcado, a arte fica visível e a rolagem não é suavizada; 0 erros.
  - Corrigido: o `animation-delay` não era zerado com movimento reduzido (o anel ficava vazio por 0,4s); `data-mode` indevido no texto da transição; `justify-items` em flex.
  - Limitação: com o sistema em “reduzir”, desmarcar o interruptor não reativa as animações (a preferência do sistema prevalece, de propósito).
- [x] Etapa 6 — integração e refinamento (2026-12-14)

### Etapa 6 · correções aplicadas
- CSS: 2 seletores repetidos fundidos (`.ds-sub h3`, `.cover__body`); 8 classes órfãs removidas (`ds-pending`, `grid-12`, `t-meta`, `t-mono`, `backdrop-row`, `ep__end`, `field__label`, `toast__ico`) e suas regras responsivas.
- Hierarquia de títulos: o salto h2→h4 na seção Motion foi corrigido com o subtítulo “Curvas”.
- Alvo de toque: “remover arquivo” no compositor passou de 22 para 24px (WCAG 2.5.8).

### Etapa 6 · verificação técnica (executada)
| Item | Resultado |
|---|---|
| Requisições externas / falhas / erros de console | 0 / 0 / 0 (1440 e 390, escuro e claro) |
| Overflow horizontal | nenhum em 320, 390, 768, 1024, 1280 e 1920, nos dois temas |
| Fontes | 3 famílias `loaded`, caminhos relativos `assets/fonts/` |
| Âncoras internas | 82, nenhuma quebrada |
| Referências ARIA (`labelledby`/`describedby`/`controls`/`label for`) | 0 quebradas |
| Títulos | 1 h1, sem saltos de nível |
| Teclado | 171 elementos percorridos por Tab, todos com foco visível; alvos ≥24px (exceções válidas: interruptor clicável pelo rótulo; link inline no rodapé) |
| Interações (abas, modal, tooltip, quiz, filtros, aviso, rótulos, ids, ícones, nomes) | 23/23 |
| Ícones e motion (incl. movimento reduzido simulado e do sistema) | 12/12 em 3 rodadas (uma rodada anterior deu 11/12 por amostragem temporal do teste aos 80ms — instabilidade do teste, não do catálogo) |
| Contraste dos tokens | escuro 25/25, claro 16/16; recálculo independente em Python confere (única diferença: 0,03 de arredondamento) |
| Cores fixas fora dos tokens | só constantes decorativas: fundos profundos das 7 capas (espelham o gerador), o painel “Lilás é a IA” (sempre escuro) e máscaras `#000` |

### Etapa 6 · avaliação visual (desktop/mobile, comparada às referências em tamanho equivalente)
Folhas comparativas: abertura (Neostudy original · Postech · Media Center · novo) e componentes/cenas (Neostudy original × novo).

| Dimensão | Avaliação | Evidência e consequência |
|---|---|---|
| Identidade e síntese | **Forte** | Sem o logo, continua reconhecível: numerais finos + capas geradas + lima/lilás. Cada referência aparece transformada (linhas finas e escala da Postech; luz e grade por tempo do Media Center; rails e prévia da Netflix; semântica do Neostudy), sem copiar marca. |
| Composição e tipografia | **Forte** | Um protagonista por tela; numeral 196px × rótulo 12px. Em relação ao Neostudy original (cards iguais, título 40px), a hierarquia ficou muito mais clara. |
| Imagem, grafismo e superfícies | **Forte** nos pôsteres e cenas; **adequada** no backdrop da abertura | As capas substituem a fotografia com variedade real (7×7). No backdrop, o motivo é atmosférico e fica parcialmente atrás do painel. |
| Repertório e comparação | **Forte** | 12 famílias + 5 padrões do agente, variantes e estados lado a lado; estados de domínio (falha, recuperação, desatualizado) com amostras próprias. |
| Informação e layout | **Adequada** | As amostras lideram e as specs ficam recolhidas. O catálogo é longo (~29 mil px no desktop) por variedade, não por texto; o índice de famílias e a navegação fixa compensam. |
| Interação e movimento | **Forte** | Microinterações reais, transição Sala → Bancada e movimento reduzido verificável na página. Estados estáticos e demonstrações estão identificados; não há progresso inventado. |
| Coerência entre tamanhos | **Adequada a forte** | A intenção sobrevive em 390 e 768 (numeral, capas, rails com snap). No mobile, a nav superior vira rolagem horizontal, e os rótulos de cena perdem a descrição. |

### Ajuste pós-revisão (aprovado pelo usuário em 2026-12-14)
- Token `--ns-primary-edge` (borda do botão primário): escuro/Sala `#C8F560` (igual ao lima, sem mudança visual); claro `#5A8A00`, **3,90:1** contra o fundo claro (antes, o contorno do lima media 1,18:1). Aplicado a todos os estados do primário e à linha Primary da tabela de estados; entrou nas paletas e nas tabelas de contraste (escuro 26/26, claro 17/17).
- Reverificado: interações 23/23; 0 requisições externas e 0 erros nos dois temas.

### Wireframes de alta fidelidade (2026-12-14, pedido do usuário)
Pasta `wireframes/`: **10 telas** do protótipo neostudy original, montadas só com o DS, em **desktop 1440 e mobile 390**.
- `index.html`: quadro com os dois fluxos (Aluno: 01→02→03 · Autor: 06→07→08→09→10→04→05), cada tela em desktop e mobile lado a lado, com alternância “Mostrar mobile” e “Bancada no tema claro”, e link “Abrir” para a tela em tamanho cheio.
- `screens/01…10-*.html`: Início e Série (Sala); Aula, Estúdio, Publicar e Criar curso 1–5 (Bancada). As telas são navegáveis entre si; abas, segmentados, filtros, modal de publicação e rails funcionam.
- `ds/neostudy.css` e `ds/neostudy.js` são **gerados** por `build_ds.py` a partir de `design_system.html` (fonte única; rodar de novo quando o catálogo mudar). `ds/app.css` só compõe padrões de tela (área de trabalho em 3 colunas, envio de arquivos, opção marcável, memória .md, barras de requisitos, player, temporadas da ementa, cartões de publicação) com tokens existentes, sem nenhuma cor, fonte ou raio novo.
- Verificado (Playwright): as 10 telas em 1440 e 390 sem overflow, sem erros, sem requisições externas e com todos os ícones; quadro com 20 iframes, alturas reportadas por `postMessage` e alternâncias funcionando; tema claro na Bancada.
- Corrigido durante a construção: ciclo de altura (`100vh` × iframe que acompanha o conteúdo) → `html.in-frame` desliga as alturas mínimas por vh dentro do quadro; conflito de duplo toggle em `.chip--filter` no quadro; player com título sobreposto no mobile; título da teoria movido para fora das abas da prática.
- **Correção no DS** encontrada pelos wireframes: em telas ≤640px, o 3º filho de `.src` (botão ou chip) caía numa coluna de 40px; a regra passou de `.src__end` para `.src > :nth-child(3)`. O catálogo foi revalidado (23/23, sem overflow) e os arquivos `ds/` foram regerados.
- Limitações: conteúdo de demonstração (nomes, datas e números ilustrativos); ações de agente, upload, testes e publicação não executam; a faixa de próximo passo e as abas mobile são fixas na janela, e no quadro aparecem ao fim de cada tela.

### Etapa 6 · aceite humano
**Pendente.** As verificações técnicas e a avaliação visual acima foram feitas pelo agente; elas não substituem a revisão e o aceite do usuário.

### Limitações remanescentes
- Hover/active/focus nas amostras são estáticos (`is-*`); pesquisa, editor, “Rodar testes” e filtros da grade são demonstrações sem execução real.
- O motion da capa e a transição Sala → Bancada são propostas novas (as capturas não registram o motion das referências).
- Fontes só no subconjunto latin (cobre o português).
- Captura da Postech só desktop; o Netflix legado não tem captura em `sites/` (usado o `index.html` da própria pasta).
- Com “reduzir movimento” no sistema, o interruptor da página não reativa as animações (intencional).

Próxima etapa: **aceite humano** do catálogo; ajustes pontuais conforme a revisão.
