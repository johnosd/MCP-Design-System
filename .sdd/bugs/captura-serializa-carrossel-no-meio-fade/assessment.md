# Bug Assessment: Captura serializa conteúdo rotativo no meio do fade

- **Veredito**: valid
- **Severidade**: medium (intermitente; quando ocorre, o bloco some da cópia)
- **Data**: 2026-12-08
- **Origem**: achado na verificação de https://visual-collaborat.aura.build/; correção pedida pelo usuário.

## Sintoma e evidências

- Padrão genérico: um timer faz `style.opacity = 0`, troca o conteúdo e volta a `1`, com `transition` CSS em `opacity` (carrossel de depoimentos, banners, frases rotativas).
- No caso observado (intervalo de 4,5 s, fade de 0,3 s), a recaptura serializou o bloco com `opacity: 0`; outra captura do mesmo site o pegou visível.

## Causa

`SERIALIZE` copia o DOM num instante qualquer; sem os scripts, a cópia fica presa nesse instante. O replay das `CSSTransition` de apagar, quando gravadas, também pode manter o bloco invisível (`fill: both`).

## Proposed Remediation

- Antes de rolar, registrar elementos no fluxo (não `absolute`/`fixed`/`sticky`, não empilhados) com `transition` em `opacity` e se estavam visíveis em repouso; para os que estão ocultos com opacidade inline, esperar até 1,5 s.
- Em `SERIALIZE`, se o elemento era visível em repouso e tem opacidade inline escrita por script, usar opacidade 1 na cópia visual.
- Para esses elementos, descartar as `css-transition` que terminam ocultas.

## Files likely to change

- website_downloader/browser_scripts.py
- website_downloader/browser_capture.py
- tests/test_capture_motion.py

## Tests to add or update

Fixture local: bloco em fade, bloco que já estava no meio do fade antes de rolar, elemento `absolute` dispensado, e oculto por classe sem opacidade inline.

## Risks & Considerations

- Conteúdo no fluxo que o autor apaga de vez por script (ex.: aviso temporário) apareceria na cópia.
- Carrosséis sem `transition` CSS (fade só por JavaScript) ou com slides empilhados ficam fora.
- A rotação em si não é reproduzida: a cópia mostra o item que estava no DOM.
