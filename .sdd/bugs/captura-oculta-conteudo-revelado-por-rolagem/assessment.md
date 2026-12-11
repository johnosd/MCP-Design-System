# Bug Assessment: Captura oculta conteúdo revelado por rolagem

- **Veredito**: valid
- **Severidade**: high
- **Data**: 2026-12-08
- **Origem**: usuário, captura `sites/visual-collaborat.aura.build` de https://visual-collaborat.aura.build/.

## Sintoma e evidências

- Os cards abaixo de "Everything you need to turn ideas into action." aparecem no site e não na cópia.
- Chromium, 1920x1080: na cópia os `article` estão no DOM, no lugar certo, com `opacity: 0; transform: translate(0px, 30px)`; no site, `opacity: 1`.
- O site usa GSAP 3.12.2 + ScrollTrigger: `fromTo(cards, {y:30, opacity:0}, ..., toggleActions: "play none none reverse")`.
- O manifesto de motion tem 6 `css-transition` no load (`none` → `translate(0px, 30px)`) e 9 na rolagem (incrementos parciais de `translate3d`) nesses cards.

## Causa

1. `browser_capture._scroll` rola até o fim (cards revelados) e `RESET_SCROLL` volta ao topo; o `reverse` do ScrollTrigger desfaz a revelação antes de `SERIALIZE`. A cópia remove os scripts e nada volta a revelar.
2. Os cards têm `transition` CSS em `transform`; cada escrita do GSAP vira uma `CSSTransition` gravada e reproduzida como se fosse motion do autor.

A validação offline não acusou: o conteúdo está num iframe e a screenshot cobre só a primeira dobra.

## Proposed Remediation

- Antes de rolar, marcar elementos ocultos abaixo da primeira dobra (sem animação CSS própria, sem ancestral `fixed`/`sticky`, não empilhados sobre irmão de mesma tag).
- Durante a rolagem, e até estabilizar no fim, guardar o estado mais visível de cada um.
- Em `SERIALIZE`, aplicar esse estado **somente na cópia visual**. Não aplicar quando uma `CSSTransition` completa de opacidade já foi gravada (o replay atual cobre esse caso).
- Descartar as `css-transition` iniciais dos elementos materializados.

## Files likely to change

- website_downloader/browser_scripts.py
- website_downloader/browser_capture.py
- tests/test_capture_motion.py

## Tests to add or update

Fixture local com revelação por script que reverte ao voltar ao topo: cópia visual com o conteúdo visível, DOM de referência intacto, botão que só aparece rolado (`fixed`) e slides empilhados inalterados, revelação por classe + `transition` ainda oculta e com replay.

## Risks & Considerations

- A cópia passa a mostrar o conteúdo já revelado: o fade-in ao rolar, escrito por script, não é reproduzido.
- Em páginas sem iframe, a screenshot de origem (tirada no topo) pode divergir da cópia abaixo da dobra e marcar diferença visual.
- Os estados de interação (`scroll=False`) não rolam a página e continuam sem essa materialização.
