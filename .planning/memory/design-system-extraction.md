# Design system extraído — decisões de especificação

## Sessão 2026-12-06

Fonte: entrevista do usuário e .sdd/specs/002-design-system-extracao-deterministica/spec.md.

- Segunda fase em uma única feature: catálogo HTML, tokens CSS/JSON e exemplos reutilizáveis HTML/CSS, organizados em design-system/original/<site>/.
- Fluxo completo local sem depender de LLM. Não usar o site externo para completar o material.
- Início independente por botão após o download ou seleção de uma captura já salva. Não gerar automaticamente.
- Aceitar capturas modernas e antigas, indicando a evidência disponível e as limitações.
- Catálogo usa a identidade visual extraída, com hero e layouts reais quando disponíveis; não inventar componentes ou estados.
- Estados visuais lado a lado. Não recriar a lógica JavaScript original.
- Decisão expressa: “mesmo site sobrescreve sempre terá um apenas”. Não manter uma versão por captura. Isso substitui a recomendação inicialmente apresentada na entrevista.
- Nova saída útil substitui o resultado do mesmo site; erro antes da publicação preserva o anterior. Capturas, originais e arquivos alheios ao design system permanecem preservados.
- Identidade operacional assumida na spec: hostname normalizado sem www/caminho/query/fragmento; subdomínios e portas não padrão distintos. Entrada legada sem origem confiável exige identificação pelo usuário. Não migrar em massa apelidos do acervo.
- Material observado, declarado em CSS, medido na cópia local e inferido por regras deve ser distinguido. Não afirmar recuperação do design system oficial.
- Feature 002 somente especificada. Plano, implementação, verificações da feature e aceite humano pendentes. Não executar geração ou sobrescrever o acervo durante a especificação.

## Planejamento da feature 002 em 2026-12-06

- Plano e 40 tarefas/8 fases em .sdd/specs/002-design-system-extracao-deterministica/. Constitution pré e pós conforme, spec SHA256 preservado, Analyze sem achados; 34 FR/11 SC mapeados.
- Stack mantida, nenhuma dependência nova. API provisória em website_downloader/design_system/api.py e publisher em publication.py; apenas stubs/tipos, não geração implementada.
- Cinco contratos/fixtures novos travados, falham por NotImplementedError esperado. Baseline e regressão após stubs:58/58 verdes; travas001/002 íntegras. npm test completo agora inclui os vermelhos planejados. Logs em .cache/sdd-plan-002/.
- Chromium instalado confirmou evaluate/getComputedStyle com java_script_enabled=False sem executar script da fonte; tinycss2 instalado tem parse_blocks_contents. Context7 serviu docs próximas/atuais, não versões exatas; registrado em research.md. Primitiva msvcrt de lock validada com dois handles.
- Fonte FIAP ~845,6MB, relatório29,64MiB, tokens inferidos83,68MiB. Evitar duplicar leitura e não usar tokens.json antigo como observado. Defaults técnicos visíveis:300s/80contextos/200exemplos/10000tokens/512MiB candidato/64MiB arquivo/20000files/2000elements-doc.
- Distinguir observed/declared/local_computed/inferred e jamais mapear tag@index no DOM transformado por suposição. Namespace novo ds-assets/ds-components, CSS/JSON coerentes e paths locais portáteis.
- Sobrescrita do único derivado usa publisher próprio com ownership, candidato que preserva index/assets não gerados, lock de SO, journal e recuperação; duas renames não são atômicas. Startup/leitura recuperam antes de expor. Não reutilizar ArtifactStore.publish com sufixos.
- API nova via Blueprint com root_provider avaliado por requisição; jobs separados, geração manual. E2E e integrações reais da geração ainda serão implementados/executados; aceite humano pendente. Handoff contém o mapa para executar em outra sessão.

## Implementação verificada em 2026-12-06

- Feature 002 implementada: API/loader, assets/inspeção Chromium, extração com evidências, catálogo/examples, validação local, publisher recuperável, jobs/Blueprint e painel independente. Estado corrente/evidências: .sdd/specs/002-design-system-extracao-deterministica/verification.md.
- Nenhuma dependência nova. Geração não usa LLM ou rede externa nem executa scripts da fonte. Fontes locais embutidas permitem preview em sandbox opaco; identidade do catálogo também usa @font-face local.
- Mesmo site tem um único destino; útil parcial substitui. SiteBusyError é distinto de falha operacional. Lock do SO por site, manifesto restrito, candidato preservando index/assets e journal antes das renames. Leituras recuperam antes de expor. Erro vazio conserva a saída anterior.
- UI manual por dois pontos de entrada, destino/limites antes do início, SSE com replay de até 1000 logs e polling independente. Resultado anterior é ocultado imediatamente ao iniciar nova solicitação, evitando apresentar relatório antigo como novo.
- Gates observados: npm.cmd test 95/95; revalidação final test_ds_exports 3/3 (inclui novo teste de HTML vazio); npm.cmd run test:download aprovado; smoke_design_system.py aprovado em Chromium/HTTP locais com raiz temporária; travas001/002 íntegras e spec SHA256 preservado.
- E2E002 verifica estados/modos, fontes/CSS/pseudo-elementos, portabilidade HTTP/file, legado, A→B, erro vazio, conflito entre processos e morte real entre renames + reinício. Evidências .cache/design-system/evidence/002/result.json e screenshots. Prova sintética dos contratos permanece separada da prova Chromium.
- Windows exige encoding UTF-8 explícito nas leituras/escritas; console do smoke foi configurado em UTF-8. HTTP de teste usa shutdown cooperativo para liberar handles antes da limpeza temporária.
- Runtime5001 recarregado após conferir identidade do repositório e ausência de filho de captura; novo painel/API responderam e listaram oito capturas salvas. Nenhuma geração foi executada sobre o acervo real para testar.
- Testes públicos não executados; aceite humano pendente. Não migrar aliases manuais nem tratar resultado como design system oficial. O orçamento limita inspeção/validação; finalização/publicação segura pode ultrapassá-lo.

## Qualidade visual corrigida após avaliação do usuário (2026-12-06)

- Referência expressa: design-system/original/netflix/index.html e o catálogo design-system.html da mesma pasta. O usuário autorizou melhorar o gerador e refazer FIAP; o acervo Netflix não foi modificado.
- Diagnóstico:10.000tokens/673pares e200exemplos em2/62contextos, sem hero. O gerador agora prioriza header principal/composições mesmo sem h1, usa quotas entre contextos e reserva famílias de controles na entrada. Sem LLM.
- Apresentação separada do inventário: hero real, tipografia, paleta/medidas e exemplos visuais; escopos/evidências completos nos exports. Dados técnicos recolhidos; não fundir variantes nos arquivos exportados.
- FIAP local regenerada:88exemplares,17grupos,22/62contextos com exemplos;10.000tokens em673valores visuais. Fonte parcial e diferenças locais continuam explícitas. Sem novo download; hashes verificados.
- Evidências .cache/design-system/quality-002/: suíte104/104, revalidação curation4/4/contratos5/5, E2E final aprovado, desktop1440/mobile390 sem overflow/requests externos, detector[] e runtime5001 atualizado. Aceite humano pendente.
- Para melhorar a seleção, proteger a diversidade de tipos: quotas iguais entre62contextos tinham deixado os controles de fora; os documentos iniciais precisam espaço para botões/campos além de hero/layout/card/grid. Prévia isolada disponível pode ser usada, sempre mantendo diferenças registradas e acesso à referência.

## Especificação da feature 005 em 2026-12-10

- NeoReader é a referência do usuário para organização, cobertura e acabamento, não para cores ou assets. Spec: `.sdd/specs/005-gerador-ds-limite-sem-llm/spec.md`.
- Decisões do usuário que mudam a 002/004: derivar um conjunto base fixo com selo "derivado"; componentes vivos com script próprio; tokens enxutos por papel e inventário separado; evidências em outra página.
- LLM opcional só pelo agente em uso, sem chave de API, como camada reversível e desligável por tipo. Entra depois do limite sem LLM.
- Diagnóstico nos cinco catálogos gerados: todos batem no limite de 10.000 tokens (FIAP tem 344 pares distintos); o tema usa a cor do `body` e erra quando o fundo visível vem de outra camada (Verdant escuro saiu branco e azul); só a FIAP tem estados além do inicial.
- As prévias do catálogo são lazy-load: screenshot de página inteira sem forçar o carregamento mostra caixas vazias que não são defeito.
- As quatro capturas do aceite só têm o estado inicial e não têm `components.v1`; hover/foco precisam vir das regras CSS locais.

## Planejamento da feature 005 em 2026-12-10

- Causa do tema errado em Verdant e Visual-Collaborat: o tema sai do primeiro contexto, que é a casca de hospedagem. O site está em `frame0001`.
- Prova local (Chromium 143, Playwright 1.57): `CSS.forcePseudoState` funciona com JavaScript da página desligado. Regras de grupo exigem forçar também os ancestrais, e transições precisam estar zeradas.
- Shadow DOM declarativo isola amostras, herda variáveis do `:root` e funciona em `file://` e com CSP por hash + sandbox. `<dialog>` cobre Enter, Escape e retorno do foco.
- Linha de base do gerador 002.1: 54,7 / 116,2 / 138,2 / 60,7 s (Verdant, Visual-Collaborat, Netflix, portfólio). Cópia e hashes em `.cache/ds-limit/baseline/`.
- O contrato 002 exige evidência por token e só quatro arquivos fixos; novos artefatos devem ser opcionais na publicação.

## Execução das Phases 1–3 da feature 005 em 2026-12-10

- Cópias inspecionadas têm `body inert`: `elementsFromPoint` não as enxerga. Tirar o `inert` antes de medir a pintura. `page.add_style_tag` trava com JavaScript desligado; injetar por `evaluate`.
- O tema deve vir do conteúdo principal e da superfície vista (amostragem em grade ignorando fixed/sticky). Com isso o Verdant sai escuro e verde-limão; o gerador antigo lia a casca e saía branco e azul.
- Amostras vivas em shadow DOM precisam de reset (`*{margin:0;padding:0}`, controles sem borda e fundo do navegador), porque o extrator omite valores zero. Fidelidade 99–100% nas fixtures com `trimmed` + largura fixa como segunda tentativa.
- Um navegador de validação por viewport (não por exemplo) reduziu 14–37% do tempo, mas foto de elemento maior que a janela recria animações sob `min-width`: pausar de novo antes de cada foto.
- `os.replace` da publicação falhava 2 em 20 no Windows (WinError 5, já no código original); `retrying_replace` espera até ~9 s antes de desistir.
- Hash de pastas sem `LC_ALL=C` varia com o idioma do terminal; use `.cache/ds-limit/check_acervo.sh`.

## Execução das Phases 4–8 da feature 005 em 2026-12-11

- Conjunto base derivado: a linguagem formal (cantos, borda/sombra, densidade, ênfase e movimento) vem das variantes extraídas, depois dos tokens, depois de um padrão liso; modelos só com `var(--c-*)`. Superfície e texto sobre o destaque precisam fechar 4,5:1, senão a regra recalcula (site real quebrava AA com a primeira superfície medida).
- O script do catálogo é liberado por hash e papel `catalog-v5` no manifesto. No Windows, `Path.write_text` grava CRLF e quebra o hash: use `newline="\n"`. Qualquer reescrita do `design-system.html` precisa disso.
- Render puro: o modelo lido do JSON tem chaves ordenadas. Nada do HTML pode depender da ordem de um dicionário (escalas e evidências já foram corrigidas); é o que garante a reversão byte a byte da camada de LLM.
- Medição determinística: animações CSS só existem a partir do primeiro quadro e a pausa pela API só vale no quadro seguinte. Pausar por CSS (`animation-play-state: paused`) e fixar o tempo depois; incluir SMIL (`pauseAnimations`). Antes, duas gerações do mesmo site liam `transform` diferentes.
- Fidelidade das amostras: comparar fotos desfocadas e alinhadas em até 2 px; fotografar sobre a cor do canto da referência; elemento vazio com caixa (ex.: `<iconify-icon>` sem JS) mantém `width`/`height`; pseudo-elemento vazio que ocupa espaço ou pinta é coletado; controle em bloco mantém a largura. Duplicatas se acham pela impressão digital do que a amostra desenha, não por foto (a mesma amostra em outra posição fracionária difere em pixels).
- Camada de LLM: a resposta é dado hostil; validar por item contra listas (tags, atributos, seletores de classe, propriedades, `var(--token)` existente). Aplicar, ligar/desligar e remover passam pela transação de publicação e re-renderizam a partir do modelo; a camada de uma geração anterior viaja como desatualizada.
- Limites conhecidos: em capturas com layout absoluto, links, cards e lista caem para imagem (R-016); tempo das capturas pesadas chega a 55% de 300 s; uso com LLM real não foi provado.
- Para rodar testes avulsos: `uv run --locked python -m unittest discover -s tests -p <arquivo>`; `-m unittest tests.<módulo>` não acha os apoios.
