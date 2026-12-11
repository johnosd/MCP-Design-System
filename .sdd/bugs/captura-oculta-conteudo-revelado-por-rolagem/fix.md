# Bug Fix: Captura oculta conteúdo revelado por rolagem

- **Status**: applied
- **Data**: 2026-12-08

## Mudanças

- `website_downloader/browser_scripts.py`: novo script `REVEAL` marca o que está oculto abaixo da dobra e guarda o estado mais visível; `SERIALIZE` aplica esse estado só na cópia visual (atributo `data-capture-revealed`, representação `scroll_reveal`), exceto quando há `CSSTransition` completa de opacidade já gravada.
- `website_downloader/browser_capture.py`: `_scroll` amostra a cada passo e espera estabilizar (até 3 s) antes de voltar ao topo; `_authored_motion` descarta as `css-transition` dos elementos materializados.
- `tests/test_capture_motion.py`: `ScrollRevealTests`.

## Deviations from Assessment

Nenhuma.
