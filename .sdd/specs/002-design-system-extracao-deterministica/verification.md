# Verificação — feature 002

Observação: 2026-12-06, America/Sao_Paulo. Execução local no Windows; sem Git inicializado. Aceite humano **pendente**.

## Entrega

Geração determinística independente do download, com catálogo, tokens correspondentes CSS/JSON, exemplares HTML/CSS inertes, dependências locais, evidências e relatório. Um resultado por site normalizado. Nova saída útil parcial substitui a anterior; erro conserva a anterior. Entradas e conteúdo alheio ao manifesto são preservados.

## Gates

| Comando | Resultado observado |
| --- | --- |
| `npm.cmd test` | 95/95 em 119,728s. Log: `.cache/sdd-execute-002/full-suite.log`. |
| `uv run --locked python -m unittest discover -s tests -p test_ds_exports.py -v` | 3/3 em 12,942s: inspeção real, portabilidade/fontes e HTML vazio. Log: `exports-final.log`. |
| `npm.cmd run test:download` | Aprovado: captura real desktop/mobile, páginas/frames/estados, recursos modernos, parcial/erro, ZIP e reinício. Log: `.cache/sdd-execute-002/capture-e2e.log`. |
| `uv run --locked python tests/smoke_design_system.py` | Aprovado: dez cenários integrados, com Chromium real/HTTP local. `result.json` status=passed. |
| `check-contract-tests.ps1 -Slug 001-website-downloader-captura-completa` | 5/5 casos, dois arquivos, SHA256 íntegros. |
| `check-contract-tests.ps1 -Slug 002-design-system-extracao-deterministica` | 5/5 casos, dois arquivos, SHA256 íntegros. |
| lint / tsc / build | Não aplicáveis: não há esses comandos no projeto. Dependências/stack mantidas. |

Os cinco contratos 002 fazem parte da suíte completa. Inspector/validator sintéticos dos contratos **não são prova de navegador**. Essa prova está em test_ds_exports e smoke_design_system, que usam Chromium real. A suíte original da captura também permanece verde.

A suíte completa encontrou dois erros de leitura CP1252 em testes adicionais. Textos da interface/gerador foram normalizados para UTF-8 e leituras dos testes próprios ficaram explícitas; contratos e fixtures travados não foram alterados. A repetição completa passou. Depois disso, um caso adicional de HTML vazio foi acrescentado à verificação real, com reexecução do arquivo afetado e do E2E; não foi apresentada uma execução integral de 96 casos.

## Cobertura e rastreabilidade

| Requisitos | Implementação e evidência |
| --- | --- |
| FR-001..005, FR-029; SC-001/009 | source/api/web/jobs, resolução antes do início, UI e dois pontos de entrada; test_ds_source/web, C1 e E2E. |
| FR-006..008; SC-001 | Identidade local do corpo/fontes, hero e layouts reais; render/inspect, C1, test_ds_exports e screenshots E2E. |
| FR-009..013, FR-031; SC-003/010 | Valores observed/declared/local_computed separados, evidências/hashes e escopos estáveis; extract, test_ds_extraction e C1/C2. Motion somente declarado. |
| FR-014..016, FR-018; SC-004 | Exemplares por regras com contexto/estado/modo/frame e isolamento indicado; render/inspect, test_ds_contexts e E2E. |
| FR-003/017/019/020; SC-002/005 | Cópias locais inertes, recursos relativos, fonte embutida, CSP e JS da fonte desativado; assets/validation, C2, test_ds_exports e E2E HTTP/file. |
| FR-021..023; SC-008 | Legado/unknown, lacunas, limites e erro sem saída útil; source/api, test_ds_budget/contexts/generation, C5 e E2E. |
| FR-024/032; SC-009 | Logs reais, tempo/inatividade sem renovar sinal, SSE/replay e polling, foco/labels/status; jobs/web/static JS, test_ds_web e E2E. |
| FR-025/033; SC-009 | Consulta persistente por manifesto/site_id, boundary e CSP; web/publication, testes HTTP e reinício real E2E. |
| FR-026..028/030; SC-006/007 | Ownership, candidato, lock de SO, journal/recuperação; C3/C4, test_ds_publication/generation e E2E. |
| FR-034; SC-011 | Relatório acceptance=pending, gates e limitações explícitos; C1, testes HTTP e esta verificação. |

O mapa detalhado FR/SC→tasks permanece no plan.md; a spec não foi reescrita. SHA256 preservado: `0c80fd95c765e40ca4b23011345a21e1b64c82b294f2d6b346820140f3871137`.

## Evidências reais e limites

E2E da geração: `.cache/design-system/evidence/002/` contém result.json, generation-report.json, server.log e screenshots do catálogo/interface desktop/mobile. Os diretórios de captura/publicação usados nesse E2E são temporários e isolados do acervo. O teste de regressão da captura usa nomes únicos e limpa somente as próprias fixtures.

Casos cobertos: download sem geração automática; botão posterior; captura salva; modos/estados separados; perda de SSE com polling; replay; fontes/CSS/pseudo-elementos e frames sandbox; cópia movida HTTP/file; legado sem identidade; A→B removendo obsoletos e preservando index/assets; erro vazio; lock entre processos; morte real entre renames e recuperação no reinício; relatório sem sessão anterior.

Iterações do E2E corrigiram a fixture (tipo de botão e valor CSS normalizado pelo CSSOM), liberação de file:// no bloqueio da própria fixture, codificação da saída de console, encerramento cooperativo do servidor de teste e duas lacunas da implementação: HTML vazio não deve gerar sucesso a partir apenas dos estilos padrão do navegador, e a UI deve ocultar o resultado anterior imediatamente ao iniciar outra geração. Nenhum contrato foi adaptado para passar.

QA visual delimitado: uma inspeção das screenshots desktop/mobile após o E2E. Detector mecânico em `.cache/sdd-execute-002/ui-detector.json`: um aviso de contraste 4,4:1 no botão global preexistente da captura; o novo botão da geração usa cor de contraste maior. Não houve redesenho do downloader/acervo.

As cópias podem precisar de contexto maior; diferenças de pixels são registradas como parcial, nunca escondidas por redimensionamento. Conteúdo dinâmico não capturado, Shadow DOM fechado, frames/recursos ausentes e classificações não reconhecidas não são reconstruídos. A acessibilidade original dos exemplares permanece limitada pela fonte. O limite de tempo interrompe inspeção/validação; finalização/publicação segura pode ultrapassar o orçamento.

Não houve teste em site público nesta feature, nem geração sobre capturas reais do usuário para validar a implementação. Nenhum resultado implica recuperação do design system oficial ou aceite humano.

Runtime 5001 atualizado após conferir o relatório persistente do repositório e ausência de processo filho de captura. Novo painel e API responderam; oito capturas salvas listadas, sem gerar ou sobrescrever o acervo real.

## Complemento — catálogo visual aprovado para execução pelo usuário (2026-12-06)

A avaliação do usuário rejeitou a apresentação técnica e indicou o acervo Netflix como referência de qualidade. T041–T045 implementam a seleção e composição visual no gerador, sem LLM ou mudança da identidade de cada fonte.

### Mudanças verificadas
- O inspetor reconhece header principal e composições sem depender de h1. Candidatos são priorizados por regras, com redução de estilos repetidos dentro do contexto; o orçamento reserva contextos e espaço para famílias de controles nos documentos iniciais.
- O catálogo abre com hero real, família e escala tipográfica aplicadas, paleta visual e espaçamentos demonstrados. Exemplos têm prévias, HTML/CSS, variantes e evidência; diferenças locais continuam identificadas.
- O agrupamento visual reúne pares de propriedade/valor, preservando os tokens e escopos nos exports. O inventário fica recolhido em details.
- FIAP regenerada a partir de sites/fiap.com.br-both, sem visitar o site. Abertura real selecionada, 88 exemplares, 17 grupos, 22/62 contextos com exemplos; os demais contextos e lacunas continuam no relatório.
- Apresentação dos 10.000 tokens em 673 valores distintos. A finalização acrescentou controles dos dois contextos iniciais sem repetir a extração dos 62 documentos; hashes dos insumos relidos e dos tokens mantidos.
- Qualidade continua partial: fonte original parcial, dependências indisponíveis e diferenças entre referência e fragmentos. A reformulação não declara recuperação integral ou aceite humano.

### Gates e evidências
- npm.cmd test: **104/104** em 158,194s. .cache/design-system/quality-002/full-suite.log.
- Após o ajuste final das quotas e das prévias: test_ds_curation.py **4/4** e contratos002 **5/5** novamente verdes.
- uv run --locked python tests/smoke_design_system.py: aprovado novamente após o ajuste final; dez cenários, Chromium/HTTP reais locais. e2e-final.log. Uma primeira tentativa detectou leitura CP1252 no próprio smoke; leituras ficaram explicitamente UTF-8.
- Travas001/002: ambas íntegras, 5/5 casos e SHA256. Spec mantida.
- QA visual delimitado: desktop1440/mobile390 e amostras de componentes/tipografia/cores, uma rodada inicial e uma confirmação após correções. Sem overflow horizontal, hero carregado, dados técnicos recolhidos e nenhuma solicitação externa/erro de página.
- Impeccable detector: [] no catálogo final. design-detector.json.
- Fontes documentais via Context7 /microsoft/playwright-python confirmaram locator.screenshot(animations="disabled", timeout=...) para prévias locais.
- Runtime5001 recarregado após ausência de locks ocupados/filhos de captura; catálogo novo respondeu HTTP200.

Artefatos em .cache/design-system/quality-002/: regenerate.log, fiap-result.json, finish.log, finish-result.json, visual-check-final.json, fiap-desktop-final.png, fiap-mobile-final.png, fiap-components-final.png e fiap-colors-final.png. A geração completa consumiu320s, incluindo finalização segura após orçamento de300s; complemento de controles reutilizou o pacote. Aceite final continua pendente do usuário.

## Complemento — aproximação de Netflix, Prime Video e NeoReader (2026-12-06)

Pedido do usuário: resultado final mais próximo de design-system/original/netflix, design-system/original/prime-video e design-system/new/NeoReader. As referências orientam somente organização visual; valores, fontes, textos e imagens vêm da captura (FR-006). Fase 10, T046–T052.

### Mudanças verificadas
- inspect.py: observações locais com tag e texto próprio (≤90 caracteres); render.py: exemplares com propriedades medidas (style). Identidade das evidências inalterada.
- extract.py: select_tokens aplica o orçamento com partilha justa entre observed/local_computed/declared e rodízio de categorias; o issue token_limit informa a distribuição. Motion e @media declarados passam a chegar aos exports.
- catalog.py: composição no padrão das referências; papéis tipográficos derivados da tag HTML (não da marca); cores agrupadas pela propriedade em que aparecem, sem papéis inventados; prévias uniformes (Pillow) ou com bytes repetidos descartadas; motion somente declarado.

### Gates e evidências (.cache/design-system/quality-003/)
- npm.cmd test: 109/109 (full-suite.log). Novo tests/test_ds_presentation.py 5/5.
- smoke_design_system.py aprovado (smoke.log). Travas001/002 5/5 com SHA256.
- FIAP regenerada de sites/fiap.com.br-both sem rede (regenerate.log, fiap-result.json): source_hashes_preserved=true, status partial.
- QA visual (visual-check.json): 1440 e 390 sem overflow horizontal e sem erros de página; 33 demos, 8 amostras vivas. Comparação por screenshots com as três referências.
- npm.cmd run test:download não reexecutado nesta fase: a captura não foi alterada.

### Limites
Cards/composições do FIAP ainda vêm de screenshots de regiões amplas (seletores que cobrem a viewport em alguns estados); 22 exemplares sem prévia utilizável ficam recolhidos. Papéis "Heading/Parágrafo" refletem a tag, não a nomenclatura da marca. Aceite final pendente do usuário.
