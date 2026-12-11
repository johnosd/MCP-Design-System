# Feature Specification: Captura mais rápida, concorrência controlada e movimento

**Feature Branch:** `003-captura-paralela-e-motion`  
**Created:** 2026-12-07  
**Status:** Especificada — implementação e aceite final pendentes  
**Acceptance Owner:** Usuário solicitante

## Context

O usuário pediu extração mais rápida, duas extrações simultâneas em duas abas da
ferramenta e melhor preservação de animações de sites avançados. Esclareceu que
espera reprodução offline quando possível e evidências do que não puder ser
reproduzido. Indicou dois exemplos públicos Aura.

A investigação do estado atual confirmou concorrência básica: dois jobs reais
foram iniciados pela API e depois por duas abas Chromium, com execução sobreposta,
logs e pastas distintos. Não é necessário afirmar que o produto é estritamente
sequencial. Falta definir capacidade, sobrecarga e comprovação reproduzível.

O código abre um navegador por página/modo e repete prontidão, navegação e coleta
durante estados. A versão offline remove scripts do site e serializa canvas em
imagem; já preserva CSS disponível, mas não guarda uma linha temporal de efeitos.
Os limites da feature001, que não exigia interatividade offline, permanecem válidos
para comportamentos fora do novo escopo de movimento reproduzível.

## Scope

### Included

- Duas extrações independentes em abas distintas, com isolamento e concorrência
  limitada para evitar que a demanda degrade todas as capturas.
- Melhorias de desempenho medidas contra o mesmo escopo e evidências de baseline,
  mantendo cobertura, originais, recursos e limites declarados.
- Detecção e classificação de movimento por documento/frame e contexto.
- Reprodução offline de efeitos tecnicamente suportados e verificáveis, sem
  executar indiscriminadamente os scripts e serviços do site original.
- Evidência temporal e de estados para efeitos não reproduzíveis, incluindo os
  dependentes de rolagem, tempo, mídia ou desenho dinâmico quando observáveis.
- Identificação de resultado reproduzível, evidência visual apenas, falha e lacuna.
- Diagnóstico de duração/custos e configuração visível de limites de movimento.
- Interface, API, CLI, relatório persistente e ZIP compatíveis com os fluxos atuais.

### Out of Scope

- Clonar aplicativos, backend, login, pagamentos ou comportamentos arbitrários.
- Garantir reprodução editável de todo efeito, biblioteca 3D ou conteúdo protegido.
- Contornar bloqueios, autenticação, DRM ou modificar dados das origens.
- Executar scripts capturados sem delimitação para tentar obter fidelidade.
- Paralelismo ilimitado, serviço distribuído ou mudança de stack.
- Redesenhar os sites ou os design systems compostos; alterar retroativamente as
  capturas existentes ou reclassificar seus aceites.
- Transformar FPS, número de efeitos ou screenshots em aceite automático.

## Clarifications

### Session 2026-12-07

- Q: Ao reabrir uma extração, o que você espera das animações? → A: “Reproduzir
  offline quando possível e guardar evidências do que não puder ser reproduzido”.
- Q: Quais sites ou efeitos falharam? → A: `https://aura-ai-landing-94.aura.build/`
  e `https://verdant-saas-21.aura.build/`. O usuário não nomeou uma biblioteca ou
  efeito específico; a inspeção deve distinguir observação e inferência.
- O exemplo de paralelismo fornecido foi abrir duas páginas e extrair ao mesmo
  tempo. O escopo inicial é a mesma instância local da ferramenta em duas abas,
  com duas URLs ou duas capturas independentes da mesma URL.

## User Scenarios & Testing

### User Story 1 - Executar duas extrações sem interferência (Priority: P1)

Como usuário, quero iniciar duas extrações em abas diferentes e acompanhar cada
uma, para trabalhar simultaneamente sem misturar logs, arquivos ou resultados.

**Independent Test:**

Abrir duas abas reais, iniciar duas capturas controladas e confirmar sobreposição,
destinos independentes e andamento correto. Iniciar trabalho além da capacidade
e verificar espera explícita, sem execução ilimitada ou perda da solicitação.

**Acceptance Scenarios:**

1. Duas solicitações independentes podem estar em execução antes de qualquer uma
   terminar, com identidade, configurações, logs, relatórios e artefatos separados.
2. Capturas simultâneas da mesma origem/URL não sobrescrevem uma à outra.
3. Falha em uma captura não encerra nem altera o resultado da outra.
4. Atingida a capacidade, uma solicitação aceita aguarda e mostra esse estado;
   esperar não consome o tempo reservado à coleta efetiva da captura.
5. A interface permite descobrir como iniciar outra extração e informa espera e
   execução sem apresentar uma captura aguardando como navegador travado.

### User Story 2 - Reduzir o custo de uma captura equivalente (Priority: P1)

Como usuário, quero concluir a mesma extração mais rapidamente e identificar o
que levou tempo, para obter melhor produtividade sem perder conteúdo.

**Independent Test:** Comparar antes/depois na mesma máquina e escopo controlado,
com páginas/modos/estados iguais. Registrar duração por etapa e integridade dos
artefatos; separar captura simples de captura com evidência temporal adicional.

**Acceptance Scenarios:**

1. Uma captura de várias páginas/modos não repete recursos de execução caros
   desnecessariamente; a otimização mantém o isolamento exigido dos contextos.
2. Prontidão e exploração usam sinais observáveis e evitam trabalho redundante,
   sem aceitar apenas shell, spinner ou frame ainda sem o conteúdo esperado.
3. O diagnóstico distingue espera em fila, aquisição, exploração, persistência,
   análise e validação, permitindo reproduzir a comparação.
4. O tempo menor não resulta de reduzir silenciosamente páginas, modos, estados,
   recursos, validação ou resolução das evidências.
5. Duas capturas simultâneas respeitam capacidade e limites, com encerramento e
   liberação dos recursos mesmo após falha ou esgotamento de orçamento.

### User Story 3 - Preservar movimento com fidelidade e limites explícitos (Priority: P1)

Como usuário, quero rever os efeitos do site na cópia offline quando suportados e
consultar evidências dos demais, para usar referências avançadas no design system.

**Independent Test:** Capturar fixtures de animação declarativa, efeito iniciado
por script, efeito por rolagem e desenho dinâmico; reabrir sem rede e conferir
reprodução ou evidência temporal com classificação correta. Os dois exemplos
Aura fornecidos complementam a validação controlada quando acessíveis.

**Acceptance Scenarios:**

1. Uma animação suportada tem vínculo com elemento/frame, contexto e gatilho, e
   pode ser demonstrada offline com recursos locais, respeitando menos movimento.
2. Um efeito observado que não pode ser reproduzido recebe evidência temporal
   e/ou sequência de estados pertinente, identificada como referência visual.
3. Movimento dentro de frame ou ligado à sua rolagem é associado ao documento e
   à ação corretos, sem atribuir ao conteúdo só o movimento do shell/preloader.
4. Canvas/3D ou efeito de script não é declarado preservado apenas por existir
   uma imagem estática; falha de observação ou de gravação fica explícita.
5. Efeitos de entrada e estados durante a animação não desaparecem da análise só
   porque a coleta aguardou o estado final antes de registrar qualquer evidência.
6. Reprodução, pausa/repetição e consulta à evidência disponíveis no resultado
   não realizam requisições de negócio da origem e não dependem da sessão inicial.
7. Prazo, tamanho e duração limitam o trabalho adicional. Ao atingir um limite,
   preservam-se as evidências úteis e informa-se o que ficou pendente.

### Edge Cases

- Mesma URL em duas capturas, erro em uma delas, prazo esgotado, mais solicitações
  do que vagas e fechamento da aba sem cancelamento involuntário da captura.
- Página útil só após hidratação ou criação tardia de frame; shell com spinner,
  título válido e HTTP 200 ainda sem conteúdo de referência.
- Frames aninhados, srcdoc, frames externos acessíveis e rolagem independente.
- Loops, animações infinitas, entrada única, transições de hover/foco e efeitos
  que já terminaram no momento de leitura dos estilos.
- Movimento por CSS, runtime, scroll, vídeo ou canvas; fontes/imagens tardias,
  mídia segmentada, recursos ausentes, conteúdo inacessível e limitação de GPU.
- Preferência de movimento reduzido, limites de armazenamento e exportação ZIP.
- Diferença visual por tempo de amostragem; classificar variabilidade temporal
  sem mascarar diferenças de conteúdo ou de recursos.

## Requirements

### Functional Requirements

- **FR-001:** Cada captura DEVE manter identidade e dados isolados durante toda a
  execução, inclusive quando URLs, origem e nomes de destino coincidirem.
- **FR-002:** A instância local DEVE suportar ao menos duas capturas sobrepostas
  e limitar o trabalho simultâneo, tornando a capacidade efetiva explícita.
- **FR-003:** Uma solicitação aceita além da capacidade DEVE ter estado de espera
  visível, ser executada quando houver vaga e não perder seu orçamento de coleta.
- **FR-004:** Falha, finalização ou desconexão de observação de uma captura NÃO
  DEVE encerrar ou contaminar outra; recursos DEVEM ser liberados ao terminar.
- **FR-005:** A interface DEVE oferecer caminho claro para iniciar e acompanhar
  extrações em abas distintas, com logs e resultados atribuídos à sessão correta.
- **FR-006:** O sistema DEVE medir duração de espera e etapas relevantes da
  captura, preservando a configuração usada e os limites efetivos no relatório.
- **FR-007:** Otimizações NÃO DEVEM reduzir cobertura, alterar originais ou
  dispensar validação sem tornar a mudança explícita ao usuário.
- **FR-008:** A prontidão DEVE considerar conteúdo útil nos documentos relevantes,
  distinguindo carregamento de shell/preloader de página efetivamente observada.
- **FR-009:** O sistema DEVE registrar efeitos e evidências de movimento por
  página, modo, frame, elemento quando identificável e gatilho observado.
- **FR-010:** A classificação DEVE distinguir declarações de movimento, movimento
  observado, reprodução offline validada e representação visual sem reprodução.
- **FR-011:** Efeitos suportados DEVEM usar somente recursos necessários locais
  e comportamento delimitado para reprodução offline, preservando proveniência.
- **FR-012:** A perda de scripts da origem NÃO DEVE eliminar silenciosamente os
  efeitos que foram observados; deve haver reprodução validada ou lacuna/evidência.
- **FR-013:** Efeitos observáveis não reproduzíveis DEVEM receber evidência temporal
  ou sequência de estados adequada, com contexto, duração/posições e limitações.
- **FR-014:** Uma imagem estática de desenho dinâmico NÃO DEVE equivaler a prova
  de animação preservada; falha de gravação ou conteúdo inacessível DEVE ser relatada.
- **FR-015:** Captura por rolagem DEVE considerar o documento/container responsável,
  sem usar somente a rolagem da página externa para conteúdos encapsulados.
- **FR-016:** A observação DEVE cobrir entrada/acionamento e resultado quando
  viável, sem limitar a documentação a um estilo computado no instante final.
- **FR-017:** Limites de duração, volume e tempo de movimento DEVEM ser visíveis,
  finitos e respeitados pelo trabalho adicional, inclusive em loops infinitos.
- **FR-018:** O resultado DEVE permitir consultar e controlar a demonstração de
  movimento sem efeitos de negócio, com alternativa para movimento reduzido.
- **FR-019:** A validação offline DEVE distinguir reprodução, evidência visual,
  variabilidade temporal, recursos ausentes e partes não testadas.
- **FR-020:** Relatório e ZIP DEVEM incluir os artefatos novos com referências
  relativas, mantendo acesso posterior e compatibilidade com dados anteriores.
- **FR-021:** Status e evidências DEVEM continuar distinguindo parcial, erro,
  sucesso técnico e aceite humano; o novo escopo NÃO DEVE prometer clone universal.

### Key Entities

- **Capture Job:** identidade, opções, espera/execução, progresso e resultado.
- **Performance Evidence:** etapas, durações, escopo e condições da medição.
- **Motion Observation:** alvo/contexto, natureza do efeito e gatilho observado.
- **Motion Artifact:** reprodução local, clipe ou sequência, limites e proveniência.
- **Motion Validation:** o que foi reaberto/verificado e o que continua lacuna.

## Success Criteria

### Measurable Outcomes

- **SC-001:** Dois trabalhos iniciados em duas abas apresentam sobreposição,
  logs e destinos distintos; falha e espera de um não afetam o outro.
- **SC-002:** A mediana do tempo de captura no benchmark equivalente definido no
  planejamento é menor que a baseline da mesma máquina, sem perda de cobertura;
  reportar valores absolutos, variação e configuração, sem extrapolar para todo site.
- **SC-003:** A concorrência observada nunca supera a capacidade declarada; o
  tempo de fila não reduz o orçamento de coleta e vagas são liberadas após falha.
- **SC-004:** Cada classe controlada de efeito tem reprodução offline demonstrada
  ou evidência temporal válida com classificação correta; nenhuma classe é
  declarada suportada apenas por passar no caso de outra classe.
- **SC-005:** Shell/preloader sem conteúdo e canvas animado preservado só como
  imagem não são aprovados como preservação integral de movimento.
- **SC-006:** Resultados reabrem com rede bloqueada e exportam evidências sem
  perder contexto, com limitações e aceite humano pendente no relatório.

## Assumptions

- Uso local individual e duas abas da mesma instância; não há novo requisito de
  coordenação distribuída entre processos ou instalações diferentes.
- “Mais rápido” significa reduzir custo evitável com escopo equivalente. Captura
  temporal nova tem custo próprio que deve ser medido separadamente.
- A coleta original não altera o site nem exige serviços pagos. Sites públicos
  podem mudar ou falhar; testes controlados e provas públicas serão separados.
- Os dois links fornecidos são referências de investigação, sem promessa de
  aprovação automática de seus efeitos antes de observar o conteúdo real.

## Dependencies

- Features001 e002 e seus contratos existentes preservados.
- Acervo `sites/`, fontes originais e resultados compostos existentes preservados.
- Planejamento deve delimitar classes de movimento reproduzível e fallback,
  orçamento temporal e cenários equivalentes antes da implementação.

## References

- `.planning/memory/constitution.md`; `.planning/memory/website-downloader.md`.
- `.sdd/specs/001-website-downloader-captura-completa/spec.md` e `verification.md`.
- `.cache/extrator-diagnostico/result.json`: API e Chromium reais em dois jobs.
- `.cache/extrator-diagnostico/ui-result.json`: duas abas reais, logs e pastas.
- `.cache/extrator-diagnostico/examples/`: HTML original/renderizado, imagens e
  observações das URLs fornecidas, preservados separadamente de capturas antigas.
