# Pesquisa dirigida

## Browser e concorrência

Decisão: conservar threads de admissão e adicionar scheduler de duas vagas,
independente da vida do adaptador. Reutilizar browser por job em loop próprio,
com contextos separados por página/modo. Alternativas: browser global descartado
por mistura de propriedade/threads; browser por navegação repete custo observado.

Context7 `/websites/playwright_dev_python`: `browser.new_context` isola cookies
e cache; contextos devem ser fechados explicitamente antes do browser. Gravação
de vídeo só é garantida ao fechar o contexto. Isso favorece sequência temporal
limitada inicialmente, em vez de gravar exploração inteira e ampliar o orçamento.
Fontes: https://playwright.dev/python/docs/api/class-browser e
https://playwright.dev/python/docs/videos .

## Animações observáveis e replay

Decisão: observar por frame antes/durante os gatilhos, normalizar keyframes/tempos
e reconstruir somente efeitos suportados por runtime local próprio. CSS e Web
Animations são candidatos, não uma promessa de suporte a qualquer biblioteca.
Canvas/RAF/timelines não equivalentes recebem sequência com contexto e lacunas.

Context7 `/mdn/content`: `document.getAnimations` inclui CSS Animations,
Transitions e Web Animations; `getKeyframes` retorna propriedades, offsets e
metadados. Iterações infinitas e offsets nulos precisam de normalização explícita.
Cancelar pode rejeitar a promise `finished`; tratar sem criar erro não observado.
Fontes: https://developer.mozilla.org/en-US/docs/Web/API/Document/getAnimations
e https://developer.mozilla.org/en-US/docs/Web/API/KeyframeEffect/getKeyframes .

## Evidência real e limitação

As URLs do usuário carregam conteúdo em srcdoc; o shell passou por loader e tem
texto diferente do conteúdo interno. Aura AI revelou CSS/Transitions/Web Animations
no frame e uso de IntersectionObserver/RAF. Verdant não tinha animações ativas
nas duas amostras; runtime presente não comprova efeito. Não foram observados
canvas ou vídeo nesses recortes; cobertura de canvas vem de fixture controlada.

Artefatos: `.cache/extrator-diagnostico/examples/`. As origens das capturas antigas
`www.aura.build/templates/...` diferem dos previews; não substituir por inferência.
