# Constitution — MCP Design System

Version: 2.0.0 | Ratified: 2026-12-06 | Last amended: 2026-12-12

## Princípios Fundamentais

### I. Escopo e decisões explícitos

O desenvolvimento DEVE seguir o escopo e as decisões do usuário registrados na spec e nos documentos da feature. Ambiguidades que mudem comportamento, limites ou critérios de aceite DEVEM ser esclarecidas antes do trabalho dependente. Mudanças fora de escopo NÃO DEVEM ser introduzidas silenciosamente. Decisões e riscos relevantes DEVEM ter justificativa rastreável.

### II. Preservação de dados e originais

O sistema DEVE preservar capturas existentes, arquivos originais e trabalho local não relacionado. Transformações, análises e exportações DEVEM produzir artefatos separados dos originais ou uma cópia identificável. Capturas e design systems só PODEM ser apagados ou substituídos por ação explícita do usuário sobre o item, como excluir ou recapturar; numa substituição, o anterior DEVE permanecer intacto até o novo estar salvo e com conteúdo útil. Fora dessas ações, repetir uma captura NÃO DEVE sobrescrever a anterior. Limpezas de arquivos temporários DEVEM ficar limitadas aos caminhos da própria execução e nunca alcançar acervos existentes.

### III. Separação de responsabilidades

O código DEVE separar captura/navegação, transformação offline, análise de estilos, persistência/diagnóstico e apresentação na interface ou terminal. Regras compartilhadas DEVEM ter uma fonte de verdade; as interfaces NÃO DEVEM duplicar lógica de captura. Essa separação DEVE ser suficiente para testar as regras sem depender de navegador ou rede quando eles não forem o objeto do teste.

### IV. Qualidade verificável e limitações honestas

Mudanças DEVEM ter verificações proporcionais e evidências reproduzíveis. Testes automatizados da área e contratos travados, quando existentes, DEVEM passar antes da apresentação para aceite. Mudanças de captura ou interface DEVEM ter teste ponta a ponta com Chromium contra servidor local. Mocks, testes locais e verificações em sites reais DEVEM ser distinguidos; falhas e limitações NÃO DEVEM ser apresentadas como cobertura completa. Passar nos testes NÃO DEVE substituir o aceite final do usuário.

### V. Simplicidade e reutilização

A implementação DEVE preferir a solução mais simples que cumpra o escopo e reutilizar as convenções e estruturas existentes quando adequadas. Dependências, novas camadas e substituições de stack DEVEM ser justificadas por necessidade concreta e pelas consequências. O projeto NÃO DEVE ganhar serviços, banco de dados ou infraestrutura obrigatórios sem necessidade do escopo e decisão explícita registrada.

### VI. Evolução geral da captura

Todo ajuste na captura DEVE ser pensado para melhorar e evoluir a captura em geral, e não para um site específico. O site relatado é evidência e caso de prova, não o alvo da solução. A correção DEVE tratar a classe do problema, descrita pelo comportamento observável na página, e NÃO DEVE depender de domínio, URL, template, texto, classe ou identificador de um site em particular. O padrão DEVE ser reproduzido em fixture local, e os riscos de efeito colateral em outros sites DEVEM ser avaliados e registrados.

## Restrições do Projeto

- Ferramenta local de uso individual para manter referências de sites e design systems.
- A stack atual é Python, Flask, Playwright/Chromium, arquivos em disco e interface web local, com Node/npm como atalhos e ferramentas auxiliares. Essa descrição não trava a stack: o usuário permite substituições quando houver justificativa explícita e avaliação de consequências.
- Uso compartilhado ou hospedagem não é requisito do projeto nesta fase. Alterações fundamentais de arquitetura devem ter decisão registrada no mecanismo de ADR do projeto quando aplicável.
- O acervo e as capturas persistem localmente. Capturas, originais e trabalho local existente devem ser preservados, salvo exclusão ou substituição pedida pelo usuário conforme o princípio II.
- Os limites, modos, escopo de navegação e resultados parciais de cada feature seguem sua spec; não devem ser ampliados implicitamente por uma escolha técnica.
- O usuário é responsável pelo aceite final. Testes em sites reais são evidência separada e não substituem nem equivalem a esse aceite.

## Fluxo de Desenvolvimento

1. Especificar comportamento e critérios de aceite, registrar clarificações e preservar decisões já tomadas.
2. Planejar contra esta constitution, explorar o código real e definir contratos executáveis quando necessários; contratos devem ser travados antes da implementação.
3. Executar tarefas por fase, manter rastreabilidade e verificar os contratos sem alterá-los para acomodar a implementação.
4. Convergir a implementação contra spec, plano, tarefas e constitution; registrar lacunas e evidências.
5. Apresentar ao usuário o resultado revisável e as limitações para seu aceite. Não marcar aceite humano de forma automática.

### Checklist antes da apresentação para aceite

- Testes automatizados da área aprovados e regressões conhecidas explicitadas.
- Contratos da feature verdes e trava íntegra quando houver contratos. No planejamento, a saída vermelha esperada é a evidência requerida, não uma implementação pronta.
- Para mudanças de captura/interface: E2E com Chromium real contra servidor local, verificando os artefatos produzidos, o fluxo e a preservação dos dados.
- Runtime, dependências, navegador e serviço local necessários verificados; falhas de ambiente separadas de falhas da funcionalidade.
- Comandos de lint, tipos e build executados somente quando existirem e forem aplicáveis ao projeto; ausência deve ser registrada como não aplicável, sem inventar gates.
- Evidências locais, simuladas e em sites reais identificadas separadamente.
- Para mudanças de captura: solução genérica (sem regra específica de site), padrão reproduzido em fixture local e riscos para outros sites registrados.
- Documentação e backlog coerentes com a entrega; pendências e limitações acessíveis ao usuário.
- Aceite final solicitado ou registrado pelo usuário; aprovação técnica não equivale a aceite.

## Governança

Emendas exigem decisão explícita registrada. MAJOR altera ou remove princípios; MINOR acrescenta regras; PATCH esclarece redação sem mudar obrigações.

Emenda 1.1.0 (2026-12-08): princípio VI e item correspondente no checklist, por pedido explícito do usuário durante a correção da captura de sites com conteúdo revelado por rolagem.

Emenda 2.0.0 (2026-12-12): princípio II e restrição de persistência passam a permitir apagar e substituir capturas e design systems por ação explícita do usuário, aprovada por ele durante o sdd-specify da feature `006-gestao-web-claude`.

As decisões de bootstrap foram confirmadas pelo usuário em 2026-12-06 durante o sdd-plan da feature `001-website-downloader-captura-completa`. Esta constitution substitui apenas o template não preenchido como referência normativa do projeto; não altera a spec nem concede aceite da implementação.
