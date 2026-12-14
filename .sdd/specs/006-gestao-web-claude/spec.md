# Feature Specification: Gestão completa pela aplicação web

**Feature Branch:** `006-gestao-web-claude`  
**Created:** 2026-12-12  
**Status:** Em execução — implementação técnica e testes aprovados; revisão interativa T052 e aceite pendentes

**Acceptance Owner:** Usuário solicitante

## Context

Hoje a interface web baixa sites e gera design systems, mas não permite excluir nem
recapturar, não lista os sites baixados como um acervo gerenciável, não mostra de
onde cada site veio e reúne todas as opções numa única tela longa. A camada de
LLM existente (feature005) só funciona pelo terminal ou por uma conversa com o
agente. O usuário quer administrar tudo pela aplicação web, com uma tela mais
minimalista, pedir ao Claude instalado na máquina uma versão melhorada de um design
system e reduzir o tempo de uma captura.

## Scope

### Included

- Baixar sites pela interface (fluxo existente, reorganizado).
- Lista de sites baixados, com origem, e ações: abrir, exportar, ver relatório,
  reprocessar, complementar, recapturar e excluir.
- Lista de design systems, com ações: abrir, gerar, regerar, gerar versão do Claude
  e excluir.
- Interface em abas: **Sites** (captura e acervo), **Design systems** e
  **Configurações**. Tela principal minimalista.
- Configurações persistentes de captura, geração e Claude.
- Versão melhorada de um design system, gerada pelo Claude Code instalado na
  máquina, acionado pela interface.
- Processamento paralelo dentro de uma mesma captura.
- Registro e exibição da URL de origem de cada site.
- Emenda da constitution (princípio II) para permitir exclusão e substituição por
  ação explícita do usuário — aprovada e aplicada em 2026-12-12 (versão 2.0.0).

### Out of Scope

- Uso hospedado, multiusuário, login ou acesso pela rede.
- Chamada direta à API da Anthropic, outros provedores ou armazenamento de chaves.
- Compor um design system novo a partir de várias referências pela interface (a
  skill `design-system-compose` continua sendo o caminho).
- Captura de várias URLs em lote.
- Acelerar a geração automática (determinística) do design system.
- Lixeira ou desfazer exclusão.
- Contornar login, bloqueios ou proteções de sites.
- Mudar o comportamento do CLI para exclusão ou substituição (o CLI continua
  criando uma pasta nova a cada captura).

## Clarifications

### Sessão 2026-12-12

- Q: Como o app web aciona o Claude? → A: Claude Code local, com o login atual,
  sem chave de API.
- Q: Onde fica a versão melhorada? → A: Versão separada; o design system gerado
  automaticamente continua intacto.
- Q: O que acontece na exclusão? → A: Apaga de vez.
- Q: O que acontece com a captura anterior na recaptura? → A: É substituída com
  segurança.
- Q: E quando a nova captura vier parcial? → A: Substituir sempre; só erro
  preserva a anterior.
- Q: Onde a lentidão incomoda? → A: Numa captura sozinha.
- Q: O Claude pode acessar o site original na internet? → A: Sim. “Também guarde a
  URL do site para eu poder saber o site original, que hoje não sei.”
- Q: O que o app gerencia em `design-system/`? → A: Todos os catálogos, inclusive os
  antigos feitos à mão e os compostos.
- Q: Posso emendar a regra II da constitution? → A: Sim.
- Q: O que a versão do Claude prioriza? → A: “Evoluir livre, fazer melhor, usando o
  que foi feito como referência.”
- Q: Excluir um site exclui os design systems dele? → A: Perguntar, mantendo por
  padrão.

### Sessão 2026-12-12 — resolução do Analyze

O usuário pediu “resolva todos itens do analyze”. As escolhas abaixo foram feitas no
planejamento para atender o pedido e podem ser revistas.

- A-01 → as metas de tempo passam a ter linha de base medida (SC-005, SC-006).
- A-02 → a estrutura das abas entra no teste de contrato.
- A-03 → “versão melhorada” ganha critérios verificáveis (FR-022, SC-007); o juízo
  final continua com o usuário.
- A-04 → a versão do Claude tem interações por um script autoral do app; o Claude
  não escreve JavaScript (FR-013).
- A-05 → as travas valem também para o CLI (FR-023).
- A-06 → o app executa as interações seguras no site ao vivo e entrega o antes e
  depois ao Claude (FR-012).
- A-07 → publicação interrompida aparece como incompleta e pode ser excluída (FR-004).

## User Scenarios & Testing

### User Story 1 - Gerenciar os sites baixados (Priority: P1)

Como usuário, quero ver os sites que baixei, saber de que endereço vieram e
excluir ou recapturar cada um, sem mexer em pastas.

**Independent Test:** Com capturas locais de teste (com e sem relatório), abrir a
aba Sites, conferir a lista e as URLs, recapturar uma e excluir outra; conferir o
disco.

**Acceptance Scenarios:**

1. A aba Sites lista todas as capturas salvas, com nome, URL de origem, data, modo,
   qualidade e tamanho, inclusive após reiniciar o servidor.
2. Capturas antigas sem origem registrada aparecem como “origem desconhecida” e
   permitem informar a URL, que fica salva sem alterar os arquivos capturados.
3. Excluir pede confirmação que nomeia o item, informa o tamanho e avisa que não há
   como desfazer. Confirmado, os arquivos são removidos e o item sai da lista.
4. Havendo design systems vinculados, a confirmação oferece excluí-los junto, com a
   opção desmarcada.
5. Recapturar usa a mesma URL e as mesmas opções da captura anterior. Se a nova
   captura tiver conteúdo útil (completa ou parcial), assume o lugar e o nome da
   anterior, que é apagada. Se der erro, for cancelada ou o servidor cair, a
   anterior permanece intacta.
6. Reprocessar e complementar continuam disponíveis por item e criam uma nova
   captura, preservando a original.

### User Story 2 - Gerenciar os design systems (Priority: P1)

Como usuário, quero ver todos os design systems, gerar a partir de um site baixado,
regerar e excluir pela interface.

**Independent Test:** Com um acervo de teste contendo um catálogo gerado, um antigo
e um composto, listar, abrir, gerar, regerar e excluir.

**Acceptance Scenarios:**

1. A aba lista catálogos gerados, antigos e compostos, identificando o tipo, a
   origem quando conhecida, a data e se há versão do Claude.
2. Qualquer site baixado oferece “Gerar design system” diretamente da sua linha.
3. Regerar aparece apenas quando há uma captura de origem; erro preserva o catálogo
   atual.
4. Excluir pede confirmação e apaga só aquele design system (e sua versão do
   Claude); a captura de origem permanece.
5. Excluir um catálogo antigo ou composto mostra um aviso adicional de que foi feito
   fora do gerador e não pode ser recriado pelo app.

### User Story 3 - Tela minimalista e configurações separadas (Priority: P1)

Como usuário, quero uma tela principal só com o essencial e as opções numa aba de
Configurações.

**Independent Test:** Abrir o app, capturar um site informando apenas a URL; mudar
um padrão em Configurações, reiniciar o servidor e conferir que foi aplicado.

**Acceptance Scenarios:**

1. A tela inicial mostra o campo de URL, o botão de baixar e o acervo, sem
   formulários de limites.
2. Modo, dispositivo, páginas internas, limites, movimento, paralelismo, limites de
   geração e opções do Claude ficam em Configurações, com valores salvos e opção de
   restaurar os padrões.
3. Logs e detalhes técnicos ficam recolhidos; o andamento resumido de cada operação
   permanece visível, mesmo ao trocar de aba ou recarregar a página.

### User Story 4 - Versão melhorada pelo Claude (Priority: P2)

Como usuário, quero pedir ao Claude uma versão melhor de um design system, usando o
site original, a captura e o catálogo existente como referência.

**Independent Test:** Com uma captura e um catálogo de teste, pedir a versão,
acompanhar o andamento, abrir e comparar; repetir com o Claude indisponível.

**Acceptance Scenarios:**

1. O botão está disponível para design systems que têm captura de origem. Sem
   catálogo automático, o app oferece gerá-lo antes.
2. Antes do primeiro uso, o app avisa que conteúdo do site e do catálogo será
   enviado ao Claude e consumirá o uso do plano, e pede confirmação.
3. O Claude usa a captura, o catálogo existente e, se acessível, o site ao vivo; se
   o site não responder, segue com o material local e registra isso.
4. A versão é uma evolução livre: pode modernizar cores, tipografia, composição e
   componentes, tendo o material como referência, e declara o que mudou.
5. O resultado é um catálogo separado, aberto ao lado do original. O original não é
   alterado.
6. É possível acompanhar o andamento e cancelar. Claude ausente, sem login, sem
   limite de uso, com erro ou resultado inválido gera mensagem clara e preserva a
   versão anterior.
7. Regerar substitui a versão do Claude somente quando a nova for válida; é possível
   excluir só a versão do Claude.

### User Story 5 - Captura mais rápida (Priority: P2)

Como usuário, quero que uma captura aproveite o processamento paralelo para
terminar antes.

**Independent Test:** Comparar antes e depois, na mesma máquina e com fixtures
locais: uma captura multipágina em desktop e mobile e uma de página única com
vários estados.

**Acceptance Scenarios:**

1. Trabalhos independentes de uma captura (páginas, modos e, quando seguro,
   estados e verificações) executam em paralelo.
2. A captura paralela entrega o mesmo conteúdo da sequencial no mesmo escopo.
3. O grau de paralelismo é configurável e o relatório informa o usado; o valor 1
   reproduz a execução sequencial.
4. Limites de páginas, estados e tempo continuam valendo para a captura inteira.

### Edge Cases

- Excluir ou recapturar um item com captura, geração ou execução do Claude em
  andamento é recusado com explicação.
- Duas abas agindo sobre o mesmo item; item já removido por outra aba ou por fora.
- Recaptura de item sem URL conhecida pede a URL antes; de captura antiga sem
  opções registradas usa as configurações atuais.
- Recaptura parcial muito menor que a anterior (site fora do ar, bloqueio, página de
  erro) substitui conforme a regra escolhida; a confirmação de recaptura avisa isso.
- Falha no meio da exclusão (arquivo em uso no Windows) é informada e o item
  continua visível.
- Acervo vazio; pastas sem relatório ou incompletas.
- Fechar o navegador não interrompe operações; reiniciar o servidor interrompe e
  o app informa o estado sem deixar resultado parcial no lugar do anterior.
- Site que limita requisições simultâneas ou máquina com pouca memória.
- Página capturada ou ao vivo com texto que tente dar instruções ao Claude.
- Captura feita com sessão ou dados pessoais enviada ao Claude.

## Requirements

### Functional Requirements

**Interface e configurações**

- **FR-001:** A interface DEVE ter as abas Sites, Design systems e Configurações, e
  a tela inicial DEVE permitir baixar um site apenas com a URL.
- **FR-002:** As configurações DEVEM persistir localmente entre reinícios, ser
  validadas, ter restauração de padrões e valer para as próximas operações.
- **FR-003:** Todas as operações de baixar, recapturar, reprocessar, complementar,
  gerar, regerar e excluir DEVEM estar disponíveis pela interface, com andamento e
  resultado consultáveis após recarregar a página.

**Sites**

- **FR-004:** O sistema DEVE listar todas as capturas salvas, inclusive antigas sem
  relatório, com os dados do cenário 1 da User Story 1. Uma publicação interrompida
  DEVE aparecer como incompleta e permitir somente a exclusão.
- **FR-005:** Toda nova captura DEVE guardar a URL solicitada e a URL final, e a
  interface DEVE exibi-las como link; para capturas antigas DEVE ser possível
  informar a URL manualmente.
- **FR-006:** Excluir DEVE exigir confirmação explícita, remover definitivamente
  apenas os arquivos do item escolhido e oferecer, desmarcada, a exclusão dos design
  systems vinculados.
- **FR-007:** Recapturar DEVE preservar a captura anterior até a nova estar salva e
  com conteúdo útil; então a nova DEVE assumir o lugar e o nome e a anterior DEVE
  ser apagada. Erro, cancelamento ou interrupção NÃO DEVEM alterar a anterior.

**Design systems**

- **FR-008:** O sistema DEVE listar catálogos gerados, antigos, compostos e versões
  do Claude, identificando tipo e vínculo com a captura quando conhecido.
- **FR-009:** Gerar e regerar DEVEM manter as regras atuais de um resultado por site
  e de preservação em caso de erro.
- **FR-010:** Excluir um design system DEVE exigir confirmação, apagar somente o
  escolhido e avisar adicionalmente quando for antigo ou composto.

**Versão melhorada pelo Claude**

- **FR-011:** A interface DEVE acionar o Claude Code instalado localmente, sem chave
  de API, e informar antes se ele está disponível.
- **FR-012:** A execução DEVE receber como referência o catálogo existente e a
  captura. Quando o site original responder, DEVE receber também o visual ao vivo,
  com antes e depois das interações seguras (menus, abas, acordeões, dropdowns,
  hover, foco), coletados pelo app; o Claude NÃO DEVE ter acesso próprio à rede.
  Indisponibilidade do site NÃO DEVE impedir o resultado.
- **FR-013:** O resultado DEVE ser um catálogo separado, autocontido e navegável
  offline, com tokens e componentes, identificado como criado pelo Claude e com um
  resumo das mudanças. O catálogo automático e a captura NÃO DEVEM ser alterados. O
  Claude NÃO DEVE escrever JavaScript; abas, diálogo, dropdown e aviso DEVEM
  funcionar por um script autoral do app.
- **FR-022:** A versão DEVE ter fundamentos, componentes e exemplo de composição,
  sem rolagem horizontal da página em 390 e 1440 px, ou não é publicada. Contraste
  de texto abaixo de 4,5:1 (3:1 para texto grande) e famílias do catálogo de origem
  ausentes DEVEM ser informados como avisos.
- **FR-014:** O conteúdo de páginas DEVE ser tratado como dado, nunca como
  instrução; a execução DEVE ficar impedida de alterar arquivos fora da sua própria
  saída, e o catálogo produzido NÃO DEVE ganhar acesso às ações do app.
- **FR-015:** O sistema DEVE pedir consentimento antes do primeiro envio, explicando
  o que é enviado.
- **FR-016:** A execução DEVE ter andamento, cancelamento, limite de tempo e
  publicação apenas de resultado válido.
- **FR-017:** Regerar o catálogo automático DEVE marcar a versão do Claude existente
  como baseada em uma geração anterior, sem apagá-la.

**Desempenho**

- **FR-018:** A captura DEVE executar em paralelo trabalhos independentes dentro da
  mesma captura, com grau configurável e um total limitado para a máquina.
- **FR-019:** O paralelismo NÃO DEVE reduzir cobertura, misturar estados entre
  páginas ou modos, ultrapassar os limites da captura nem depender de site
  específico.

**Segurança das ações**

- **FR-020:** Ações que apagam, substituem ou acionam o Claude DEVEM ser aceitas
  somente quando originadas da própria interface local; outras páginas abertas no
  navegador, inclusive conteúdo capturado, NÃO DEVEM conseguir acioná-las.
- **FR-021:** Exclusões DEVEM se limitar às pastas do acervo, resistindo a nomes ou
  atalhos que apontem para fora.
- **FR-023:** Exclusão e recaptura DEVEM ser recusadas enquanto a captura estiver em
  uso, tanto por operações da interface quanto do terminal.

### Key Entities

- **Site baixado:** pasta salva, URL solicitada/final, data, modo, opções,
  qualidade, tamanho e vínculo com design systems.
- **Design system:** tipo (gerado, antigo, composto), site, captura de origem,
  data e qualidade.
- **Versão do Claude:** design system de origem, referências usadas, resumo das
  mudanças, modelo, data e situação (atual ou baseada em geração anterior).
- **Configurações:** padrões de captura, geração, paralelismo e Claude.
- **Operação:** tipo, alvo, estado, andamento e resultado.

## Success Criteria

### Measurable Outcomes

- **SC-001:** Todas as operações listadas em FR-003 são concluídas sem usar
  terminal nem gerenciador de arquivos.
- **SC-002:** Para baixar um site com os padrões salvos bastam um campo preenchido e
  uma ação.
- **SC-003:** Em nenhum cenário de erro, cancelamento ou interrupção testado a
  captura, o catálogo ou a versão anterior são perdidos.
- **SC-004:** Exclusões removem exatamente os itens confirmados e nenhum outro
  arquivo do acervo.
- **SC-005:** Na fixture multipágina em desktop e mobile, a mediana do tempo cai ao
  menos 40% com o mesmo conteúdo capturado. Linha de base: 75,5 s (meta ≤ 45,3 s).
- **SC-006:** Na fixture de página única com vários estados, a mediana do tempo cai
  ao menos 20% com o mesmo conteúdo capturado. Linha de base: 19,4 s (meta ≤ 15,5 s).
- **SC-007:** A versão do Claude abre offline ao lado do original, cumpre FR-022,
  mostra os avisos de contraste e famílias, e a avaliação de que ficou melhor é
  registrada pelo usuário.

## Assumptions

- Uso individual e local, como hoje.
- Claude Code está instalado e autenticado na máquina; o modelo padrão é o
  configurado nele, com opção de escolher outro em Configurações.
- “Usando o modelo do Claude que estou usando” significa o Claude Code da máquina,
  não a conversa aberta no editor.
- Há uma versão do Claude por design system.
- Cada item da lista de sites é uma captura salva; versões antigas do mesmo site
  continuam como itens separados até serem excluídas.
- A recaptura reutiliza as opções registradas na captura, não as configurações
  atuais.
- O refinamento opcional da feature005 (nomes, ordem, componentes) continua
  disponível e independente da versão do Claude.
- As metas de 40% e 20% são propostas desta especificação, não pedidas pelo usuário.
  Valem como redução relativa na mesma máquina; os valores em segundos são os da
  medição de 2026-12-12.
- O ganho em página única só em desktop e com poucos estados pode ser pequeno.
- A feature altera a decisão anterior de o projeto não acionar LLM por conta própria
  (features 002 e 005): o acionamento continua sendo sempre a pedido do usuário.

## Dependencies

- Features 001 a 005 e seus contratos.
- Constitution 2.0.0.
- Claude Code local para a User Story 4; as demais histórias funcionam sem ele.

## References

- `.planning/memory/constitution.md`, `website-downloader.md`,
  `capture-motion.md`, `design-system-extraction.md`.
- `website_downloader/app.py`, `website_downloader/templates/`,
  `website_downloader/design_system/web.py`.
- `.sdd/specs/003-captura-paralela-e-motion/spec.md`.
- `.sdd/specs/005-gerador-ds-limite-sem-llm/spec.md`.
- `.agents/skills/design-system-refine/SKILL.md`.
