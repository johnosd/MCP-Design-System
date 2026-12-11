# Research — 001-website-downloader-captura-completa

Data: 2026-12-06. Pesquisa dirigida às incertezas encontradas no código; não é validação da feature em sites reais.

## Q-001 — Captura de frames e Shadow DOM na versão instalada

**Decisão:** manter Playwright 1.57.0; percorrer a árvore de frames e ler o DOM renderizado de cada contexto. Serializar recursivamente shadow roots abertos no próprio navegador, para HTML declarativo em uma cópia; manter o documento de referência antes das adaptações offline. Roots fechados são limitação estrutural, não sucesso de extração.

**Justificativa:** a inspeção do pacote instalado confirmou `Page.content(self)` e `Frame.content(self)`, sem `include_shadow`. A documentação oficial informa que essa opção só existe a partir de 1.64. Não planejar uma API ausente nem atualizar o navegador implicitamente.

**Alternativas consideradas:** atualizar para 1.64+ aumenta o escopo de regressão; usar somente content() perde os shadow roots; usar apenas screenshot não preserva estrutura. Context7 não encontrou a consulta específica da versão 1.57; a lacuna foi suprida com inspeção instalada e documentação oficial.

**Fontes:** [árvore de frames](https://playwright.dev/python/docs/frames), [Frame.content e include_shadow](https://playwright.dev/python/docs/api/class-frame#frame-content). A captura real de frames continua a ser demonstrada nos testes de navegador da execução.

## Q-002 — CSS sem substituições globais

**Decisão:** usar tinycss2 na execução para percorrer tokens de CSS, imports e dependências, reescrevendo somente referências da cópia offline. Preservar bytes dos originais; inferir tokens em analysis/tokens.json, sem injetar novas variáveis nas folhas usadas pela réplica.

**Justificativa:** o código atual recria --color-1 por arquivo e usa substituição textual global. Uma árvore de tokens permite preservar escopo, ordem, media queries e funções. URLToken usa representation na serialização: atualizar apenas value é insuficiente.

**Alternativas consideradas:** regex é inadequado para CSS aninhado, escapes e imports; reconstruir CSS inteiro a partir de estilos computados elimina seletores e regras responsivas; um navegador adicional não resolve reescrita de dependências.

**Fonte:** [tinycss2 — tokens, parse e serialize](https://github.com/Kozea/tinycss2).

## Q-003 — Comparação visual e aceite humano

**Decisão:** usar Pillow para diferença por pixel, dimensões, bounding box e imagem de diferença; screenshots da origem e da cópia usam o mesmo perfil e estado. Diferenças e regiões variáveis são evidências; não criar limiar universal de aceite. O aceite permanece pending até manifestação do usuário.

**Justificativa:** a diferença visual deve ser consultável, sem afirmar que uma nota prova fidelidade universal. Imagens de dimensões diferentes são divergência registrada, não comparação forçada por redimensionamento. Ausência de evidências ou diferenças não explicadas gera pendência/resultado parcial, não aceite automático.

**Alternativas consideradas:** só contar recursos não detecta mudanças de layout; só comparação manual elimina diagnóstico reproduzível; serviços externos seriam dependência injustificada.

**Fonte:** [Pillow ImageChops.difference](https://pillow.readthedocs.io/en/stable/reference/ImageChops.html#PIL.ImageChops.difference).

## Q-004 — Runner e trava

**Decisão:** manter unittest, fornecer o backend scripts/check-contract-tests.cjs que o wrapper PowerShell já procura, delegando a .tools/check_contract_tests.py. A contagem usa TestLoader, com no máximo cinco casos; proibir skips/expectedFailure e verificar SHA256 dos arquivos de contrato e fixture.

**Justificativa:** o wrapper existia, mas seu backend não. O adapter existente FakeDownloader serve ao fluxo legado, não representa snapshots de frames; criar fixture específica de CaptureAdapter é necessário. Não adicionar pytest ou outro runner.

**Alternativas consideradas:** ignorar a trava descumpre a skill; mudar o wrapper e manter o alvo ausente esconde o problema; contar apenas nomes por regex não prova os casos que unittest descobre.

**Fonte:** [Node spawnSync](https://nodejs.org/api/child_process.html#child_processspawnsynccommand-args-options). Backend sem shell e com windowsHide.

## Dependency policy

tinycss2 e Pillow serão adicionados por T002 com uv, produzindo lock reproduzível e sem upgrade intencional de Flask/Playwright/BS4/requests. Não foram instalados no planejamento: os contratos usam somente dependências já existentes. A liberdade de trocar a stack foi aprovada, mas não há necessidade concreta de fazê-lo nesta feature.
