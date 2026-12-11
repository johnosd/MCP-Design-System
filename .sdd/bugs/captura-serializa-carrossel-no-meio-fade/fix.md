# Bug Fix: Captura serializa conteúdo rotativo no meio do fade

- **Status**: applied
- **Data**: 2026-12-08

## Mudanças

- `website_downloader/browser_scripts.py`: `REVEAL` também registra elementos no fluxo com `transition` em `opacity` e se estavam visíveis em repouso (espera até 1,5 s por quem está em fade); `SERIALIZE` usa opacidade 1 na cópia visual quando um deles é pego apagado por opacidade inline (representação `rotating_content`).
- `website_downloader/browser_capture.py`: `_authored_motion` descarta, nesses elementos, as `css-transition` que terminam ocultas.
- `tests/test_capture_motion.py`: `RotatingContentTests` (dois casos).

Solução genérica, sem regra específica de site (constitution, princípio VI).

## Deviations from Assessment

Nenhuma.
