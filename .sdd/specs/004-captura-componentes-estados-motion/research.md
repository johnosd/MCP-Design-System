# Research — feature004

Data: 2026-12-10, America/Sao_Paulo. Pesquisa técnica para planejamento; não é implementação nem aceite.

## R-001 — Restaurar sem liberar serviços da origem

**Decisão:** separar aquisição, restauração e ação. Na restauração, servir respostas de leitura já observadas no mesmo contexto, com chave exata e sem novo acesso de rede a fetch/xhr. Requisição desconhecida ou mutante é recusada e gera lacuna. Recursos estáticos elegíveis continuam sujeitos à fronteira de navegação/origem e orçamento; redirects de documentos mantêm proteção CDP existente.

**Justificativa:** o guard atual bloqueia a requisição que recria o iframe; liberar todo GET permitiria ações com efeitos via GET. Um cache genérico por URL também pode trocar respostas variantes. A captura inicial já possui respostas e bytes para formar um ledger efêmero. A política evita pedir confirmação a cada restauração e mantém o contrato de leitura.

**Alternativas:** liberar xhr/fetch durante reload (rejeitado por escopo de ações); executar cópia sanitizada para descoberta (perde comportamento da origem); replay integral de HAR (não resolve sozinho classificação, versões, ações e redação de credenciais).

Context7: Playwright, IDs resolvidos `/microsoft/playwright-python` e `/websites/playwright_dev`; consulta em10/12. [Rotas](https://playwright.dev/python/docs/api/class-browsercontext#browser-context-route) e [service workers](https://playwright.dev/docs/service-workers). Routing intercepta requisições com decisões explícitas; manter `service_workers="block"`. Não remover a defesa CDP de redirects por presumir equivalência do routing comum. A consulta é à documentação atual, não garantia de APIs posteriores ao Playwright1.57 instalado.

## R-002 — Habilitar apenas o runtime autoral nos exemplos novos

**Decisão:** catálogo e exemplos estáticos continuam sem scripts. Somente documentos novos classificados como `motion-example-v2` recebem script autoral inline com hash do conteúdo fixo empacotado, controles internos e dados JSON normalizados. Frame e resposta HTTP usam sandbox `allow-scripts`, sem `allow-same-origin`; conexão, formulários, popups e navegação superior ficam bloqueados. Não usar mensagens do manifesto como código. Recursos são relativos; fontes mantêm a incorporação local já usada pelo gerador.

**Justificativa:** CSP atual bloqueia todo script, e `AssetBundle.html` remove scripts e torna a cópia inerte. Relaxar globalmente quebraria a fronteira e contratos002. A demonstração nova deve envolver um fragmento sanitizado em wrapper próprio, com controles fora da área inerte e sem reinserir scripts de origem. O modo portátil documentado será HTTP local; não prometer funcionamento integral de `file://`.

**Alternativas:** `unsafe-inline` geral ou `allow-same-origin` com scripts (rejeitados); vídeo como única saída (não atende exemplos animados editáveis suportados); biblioteca nova de sandbox (não necessária).

Context7 `/mdn/content`: [script-src por hash](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/script-src), [sandbox](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/sandbox). O hash depende dos bytes exatos do script, não das tags. Não elevar permissões de outros documentos ou liberar scripts somente porque um arquivo está no manifesto.

**Prova executada:** `.cache/sdd-plan-004/platform-probe.py` e `platform-probe.json`, Chromium143.0.7499.4: runtime autoral executou; segundo script não autorizado não executou; fetch externo bloqueado; frame não pôde ler DOM do pai. Apenas dois documentos locais virtuais foram solicitados. É prova de viabilidade da política, não teste do futuro endpoint/catalogo004.

## R-003 — Casos mínimos de motion avançado

**Decisão:** acrescentar SVG `strokeDashoffset` com caminho/traço preservados e `::before`/`::after` com opacidade/transformação. Preservar `endDelay` e `iterationStart`, além do timing atual. Pseudo alvo é par `(element_ref,pseudo)`; não é um seletor DOM de nó inexistente. Timelines contínuas de scroll, composição aditiva, canvas/mídia e escrita arbitrária por script mantêm observação/evidência; não ganham replay automático nesta feature.

**Justificativa:** atende a ampliação mínima exigida por FR-033 com classes concretas. MDN documenta `pseudoElement` na API de animação. A prova local verificou interpolação real de pseudo opacidade0,2→0,8 e SVG stroke offset96px→24px. Dados: `platform-probe.json`. Outros efeitos precisam de casos próprios, sem generalizar suporte.

**Alternativas:** reproduzir todos os scripts/bibliotecas (fora de escopo); tratar todo pseudo/SVG só como screenshot (não atende FR-033); usar CDP como runtime obrigatório (desnecessário para os mínimos observados).

Fonte Context7: [KeyframeEffect.pseudoElement](https://developer.mozilla.org/en-US/docs/Web/API/KeyframeEffect/pseudoElement). Documentação atual e prova local têm papéis distintos.

## R-004 — Compatibilidade e concorrência

**Decisão:** manter schema1 do relatório e motion legado. Acrescentar descriptor opcional `extensions.component_evidence` para artefato versionado/hash. Não reinterpretar captura antiga como se tivesse observado nós/motion novos. Manter duas vagas web externas e contextos internos sequenciais como padrão; priorizar deduplicação, readiness e retomada. Paralelismo interno só será adotado após ensaio isolado com um/dois jobs e melhoria sem regressão, não é condição para concluir O10.

**Justificativa:** loader002 aceita explicitamente schema1, contratos001–003 prendem superfícies existentes, e o adaptador pertence à thread/event loop do job. Não há justificativa para nova infraestrutura/dependência. Reprocessamento local e complementação já satisfazem a entrega operacional de O10, com capacidade preservada.

**Alternativas:** schema global2 obrigatório (quebra consumidores); browser global/thread compartilhada (mistura estado e viola propriedade do adaptador); pool interno fixo adicional (multiplica carga sem prova).
