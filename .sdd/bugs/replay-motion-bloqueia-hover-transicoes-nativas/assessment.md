# Bug Assessment: Replay de motion bloqueia hover e transições nativas

- **Veredito**: valid
- **Severidade**: medium
- **Data**: 2026-12-08
- **Origem**: usuário relata perda de animações ao capturar https://verdant-saas-21.aura.build/ e espera melhoria que valha para outros sites.

## Sintoma e evidências

### Verdant (relato original): não reproduzido

Inspeção em Chromium 1920x1080 do site publicado e do preview em aura.build/templates:

- Documento de conteúdo (`srcdoc`) sem `document.getAnimations()` em carga e rolagem, sem SMIL, classes `animate-*`, GSAP, Framer ou AOS. O único `@keyframes` é um shimmer de carregamento do CMS da plataforma.
- Screenshots 0,1 s e 1,2 s após cada passo de rolagem são idênticas.
- 23 elementos com `hover:`/`transition`: os 18 que aceitam ponteiro mudam de estilo com a mesma duração no site ao vivo e na cópia `sites/verdant-saas-21.aura.build`.
- O único efeito no manifesto da captura é o spinner de carregamento da casca externa.

O usuário ainda precisa indicar qual animação percebe como ausente.

### Defeito genérico: reproduzido

Fixture local com reveal por `IntersectionObserver` + `transition: all .5s` + `:hover { transform: scale(1.1) }`:

| | Origem | Cópia offline |
| --- | --- | --- |
| Hover após o reveal | `scale(1.1)`, suave | `scale(1)`; só a cor muda, sem transição |

## Causa

`website_downloader/motion_runtime.js`:

1. Aplica `animation:none` e `transition:none` com `!important` em todo alvo com efeito observado, já na carga, e nunca restaura. Isso também desliga animações/transições nativas não reproduzidas pelo runtime.
2. Mantém `fill: both` em toda transição, mesmo quando o DOM capturado já está no estado final. A animação sobrepõe o `:hover` para sempre.

## Proposed Remediation

- `animation:none` somente para `css-animation` (substituída pelo replay).
- `transition:none` somente enquanto uma transição está sendo reproduzida; restaurar depois.
- Ao terminar uma transição, liberar o efeito quando o estilo base da cópia já for igual ao quadro final (medido na carga, sem ponteiro). Manter `fill` quando diferir, preservando o contrato atual.

## Files likely to change

- website_downloader/motion_runtime.js
- tests/test_capture_motion.py (teste complementar; o arquivo de contrato travado não muda)

## Tests to add or update

Chromium local: reveal reproduzido, depois hover aplica `transform` e `transition` volta a valer; transição cujo estado base difere continua retida.

## Risks & Considerations

- A validação offline (`validation.py`) manipula `currentTime`; precisa continuar marcando `reproduced`.
- Capturas já salvas embutem o runtime antigo: só novas capturas recebem a correção.
- Fora do escopo: animações por JavaScript (rAF, GSAP, Framer) continuam apenas como evidência; gatilho de scroll continua baseado em posição, sensível ao tamanho da janela.
