# Captura paralela e motion — execução 07/12/2026

Feature003 implementada,29/29. Referência de manutenção:
`.sdd/specs/003-captura-paralela-e-motion/verification.md` e handoff.md.

- Scheduler web suporta duas execuções e espera adicional sem gastar prazo de coleta. É local ao processo; CLI não compartilha a fila. Callback com falha precisa liberar vaga em finally.
- Adaptador mantém asyncio.Runner/BrowserSession na thread proprietária, um browser por job, contexto por URL/modo. Corpos temporários permanecem vivos até persistência; fechar o adaptador em uso direto.
- Shell vazio pode estabilizar muito antes de receber srcdoc. Esperar conteúdo útil com prazo limitado antes de enumerar frames. Fixture de seis segundos e duas URLs Aura reproduziram o problema. Na restauração, comparar URL canônica para tolerar a barra final da raiz.
- O sandbox opaco original dos previews impedia controle local e causava erro no bloqueio de service worker do Playwright. Só a derivação com documentos sanitizados recebe allow-scripts/allow-same-origin; original permanece intacto. Frames/srcdoc e object/embed sem cópia sanitizada e preloads executáveis não devem reativar código da origem.
- CSS transitions dependem do estado final de classes/handlers na origem. Runtime autoral mantém seu valor final com fill both, política declarada no manifesto. Cancelar efeitos conflitantes antes de acionar outro; não iniciar todos os históricos concorrentes. Registrar subida/descida no scroll: comparar apenas >= também acionava reversões no evento errado.
- Validação estática continua JS-off; replay usa contexto separado com rede bloqueada e observa gatilho/interpolação reais. Um efeito verificado não elimina outras faltas de recurso; status global continua parcial. Sequência idêntica não comprova movimento. Menos movimento deve manter texto visível.
- Smokes usam assertions da UI ou predicates síncronos para aguardar término. O primeiro helper com predicate async em wait_for_function aceitou uma Promise antes de aguardar status final; foi corrigido sem alterar contratos.
- Provas públicas: Aura36 efeitos nativos verificados na derivação local;33 evidências e5 não verificados. Verdant não comprovou animação no conteúdo. Resultados públicos parciais e sujeitos a mudanças futuras; não generalizar para outros efeitos/sites.
- Evidências em `.cache/capture-motion/`; baseline37,547s vs off30,531s (-18,69%), auto estático30,391s, mesma cobertura. Suíte127, complementares10, três smokes e três locks verdes.13 arquivos críticos preservados;31 fontes estáveis na validação final. Sem deploy/reinício de servidor existente ou aceite humano presumido.

## Incidente Verdant/porta duplicada — 07/12/2026

- Erro03831177 de Verdant veio de backend antigo em5001. Não presumir apenas falta de reinício: havia duas instâncias reais (06/12 e07/12) na mesma porta, comportamento reproduzido com Werkzeug/SO_REUSEADDR no Windows. GET em5001 sem motion e relatório sem performance eram indicadores da versão antiga.
- `website_downloader/local_server.py` agora usa SO_EXCLUSIVEADDRUSE no Windows, sem SO_REUSEADDR concorrente. `main` reserva a porta antes de abrir o navegador; duplicação é recusada e não mascara o start abrindo o servidor antigo. Não matar instâncias automaticamente: conferir identidade/PID/criação/comando, filhos e staging antes de substituição.
- Duas instâncias ociosas foram substituídas por uma única atual. Reteste real pela UI com opções originais desktop/600s/20 estados salvou sites/verdant-saas-21.aura.build em106,4s, qualidade parcial, principal+srcdoc e ZIP. Erro original preservado por hash. Não confundir correção do erro com clone integral: estados/recursos continuam pendentes.
- Bug `.sdd/bugs/captura-verdant-falha-na-instncia-local/` verified:129 testes, E2E local de três abas, três locks e13 hashes críticos verdes. Evidências em `.cache/sdd-bugfix-verdant/`. A instância oficial foi deixada ativa em5001; PIDs dos relatórios são históricos e não podem ser reutilizados sem verificação atual.

## Verdant e replay x hover — 08/12/2026

- https://verdant-saas-21.aura.build/ (inspeção de 08/12) não tem animação automática no conteúdo: só hover/transition Tailwind, iguais ao vivo e na cópia salva. O único efeito do manifesto é o spinner da casca externa. Antes de mexer no motor por um relato de "motion perdido", confirmar qual elemento se move na origem.
- Runtime não deve desligar `animation`/`transition` nativos além do necessário nem reter `fill` quando o estilo base já é o final: isso matava o hover após reveals. Bug `.sdd/bugs/replay-motion-bloqueia-hover-transicoes-nativas/`, verified, 130 testes.
- Limites conhecidos: animação por JavaScript (rAF/GSAP/Framer) só vira evidência; gatilho de scroll usa posição gravada em 1920x1080, não interseção com a janela.

## Fonte corrompida por MIME textual — 08/12/2026

- Google Fonts (`/l/font?kit=`) pode responder `text/html`; `response.body()` do Chromium decodifica como texto e corrompe fontes **válidas** (fonte inválida e PNG não reproduzem). Captura refaz o pedido por `context.request`. Bug `.sdd/bugs/fontes-corrompidas-na-captura-mime-textual/`, 131 testes.
- Para julgar fidelidade, comparar `document.fonts` status e geometria origem x cópia: comparar só computed styles/hover não pegou o defeito.
- Edições via script na ferramenta podem gravar bytes nulos reais no lugar de escapes `\x00`; conferir o arquivo.

## Reveal por scroll sumindo na cópia — 08/12/2026

- GSAP ScrollTrigger com `play none none reverse` desfaz a revelação quando a captura volta ao topo; a cópia (sem scripts) ficava com `opacity:0`. A captura guarda o estado mais visível durante a rolagem e o aplica só na cópia visual. Bug `.sdd/bugs/captura-oculta-conteudo-revelado-por-rolagem/`, 132 testes.
- Script que escreve `transform` quadro a quadro em elemento com `transition` gera `CSSTransition` artificiais, que gastam o limite de 128 efeitos por frame e não podem ser reproduzidas.
- A screenshot de referência de página em iframe cobre só a primeira dobra: a validação offline não detecta conteúdo ausente abaixo dela. Para julgar, percorrer a página inteira origem x cópia.
- Conteúdo rotativo (timer + fade por `transition`) podia ser serializado em `opacity:0`. Distinção usada: visível em repouso, antes de rolar, é rotação; oculto até rolar é reveal. Bug `.sdd/bugs/captura-serializa-carrossel-no-meio-fade/`, 134 testes. Fora do alcance: fade só por JavaScript, slides empilhados e a própria rotação.
