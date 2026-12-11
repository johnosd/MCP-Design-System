# Bug Fix: Replay de motion bloqueia hover e transições nativas

- **Status**: applied
- **Data**: 2026-12-08

## Mudanças

`website_downloader/motion_runtime.js`:

- `animation:none` apenas em alvos de `css-animation`.
- `transition:none` apenas durante o replay de uma `css-transition`; o valor inline anterior é restaurado quando não há outro efeito ativo no alvo.
- Cada `css-transition` é medida na carga: se o estilo base já é igual ao último quadro, o efeito é solto ao terminar (e no modo de menos movimento). Se difere, continua retido como antes.
- Efeitos `load` começam depois que todas as entradas foram medidas.

`tests/test_capture_motion.py`: `ReplayReleaseTests`, que falha com o runtime anterior e passa com o novo.

## Deviations from Assessment

Nenhuma.

## Alcance

O relato sobre Verdant não foi alterado por esta correção: nenhuma animação ausente foi reproduzida naquela URL (ver assessment). Capturas já salvas mantêm o runtime antigo.
