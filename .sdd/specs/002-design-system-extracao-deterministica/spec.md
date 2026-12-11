# Feature Specification: Geração determinística do design system original a partir de sites extraídos

**Feature Branch:** `002-design-system-extracao-deterministica`  
**Created:** 2026-12-06  
**Status:** Especificada — planejamento, implementação e aceite final pendentes  
**Source:** Segunda fase solicitada pelo usuário após a captura de sites  
**Acceptance Owner:** Usuário solicitante

## Context

O repositório reúne capturas em `sites/` e exemplos de design systems em `design-system/original/`, como Netflix, Prime Video e True Performa. Os exemplos organizam fundamentos, componentes e padrões de layout em uma página visual com a identidade do site. São referências de apresentação, não uma fonte de valores para outros sites nem prova de que todos os componentes foram extraídos.

A primeira fase fornece documentos, recursos, screenshots, estados por página/modo, estilos observados e agrupamentos inferidos. Capturas antigas podem conter somente HTML, CSS e assets. A análise atual já produz `analysis/styles.json` e `analysis/tokens.json`, mas esses arquivos não equivalem ao catálogo e à biblioteca reutilizável desta feature.

Esta fase transforma uma captura local selecionada em um design system de referência: catálogo HTML, tokens CSS/JSON e exemplos HTML/CSS dos componentes encontrados. O fluxo essencial deve funcionar sem LLM, credenciais ou acesso externo. Reconhecimento por regras e agrupamento de valores não permitem afirmar que se recuperou o design system oficial ou a intenção dos designers do site.

A regra expressa do usuário é um único resultado por site: novas gerações substituem o design system anterior no mesmo destino. Isso não muda a política de preservação das capturas e dos originais da fase 1.

## Scope

### Included

- Geração independente do download, iniciada por botão no resultado de uma captura ou pela seleção de uma captura já salva.
- Capturas novas e antigas, com identificação de sua origem e das informações disponíveis.
- Processamento local sem depender de LLM e sem buscar dados, fontes ou recursos no site externo.
- Saída estável em `design-system/original/<site>/`, com catálogo `design-system.html`, tokens CSS/JSON, exemplos HTML/CSS, recursos locais necessários e relatório da geração.
- Catálogo com a identidade visual extraída da captura, incluindo hero e padrões de layout reais quando disponíveis.
- Fundamentos encontrados: cores, superfícies, gradientes, tipografia, espaçamentos, bordas, raios, sombras, dimensões e organização de layout. Ícones, imagens, transições e animações somente quando sustentados pelo material local.
- Componentes encontrados e reconhecíveis, como botões, links, campos, cards, menus, abas e accordions; exemplos e estados visuais lado a lado quando houver evidência.
- Distinção entre valores observados, declarações em arquivos locais e inferências produzidas pela organização determinística.
- Contextos de páginas, frames, estados e modos desktop/mobile disponíveis na captura selecionada.
- Regeneração que substitui os artefatos anteriores do mesmo site, sem histórico automático de versões e sem deixar versões antigas ativas de componentes removidos.
- Progresso visível, resultado completo/parcial/erro, relatório rastreável e aceite final do usuário.

### Out of Scope

- Integração ou dependência de LLM, API de IA, serviço pago ou credencial para gerar o resultado desta fase.
- Novo download, visita ao site original, autenticação ou busca externa para completar lacunas.
- Recriação da lógica JavaScript original, interações de negócio, backend ou funcionamento interativo dos componentes.
- Redesign, fusão criativa de marcas, preenchimento de estados ausentes ou invenção de componentes e escalas.
- Gerar bibliotecas de componentes para frameworks, pacotes publicados ou um editor visual de tokens.
- Fundir automaticamente várias capturas do mesmo site; o resultado é derivado da captura selecionada, incluindo as páginas e modos presentes nela.
- Migrar em massa, renomear ou deduplicar o acervo manual existente, especialmente pastas com apelidos sem identidade verificável.
- Exigir clone integral do site ou cobertura de páginas, estados e dispositivos que não foram capturados.
- Aceite automático por uma nota global, quantidade de sites públicos ou rótulo de sucesso da execução.

## Clarifications

### Session 2026-12-06

- Q: O que deve ser entregue? → A: Catálogo visual em HTML + tokens em CSS/JSON + exemplos reutilizáveis em HTML/CSS dos componentes encontrados.
- Q: Como iniciar a geração? → A: Por um botão após o download ou selecionando uma captura já salva; geração independente do download.
- Q: Aceitar capturas antigas sem relatório? → A: Sim; aceitar capturas novas e antigas, indicando as limitações das antigas e sem acessar o site externo.
- Q: Os exemplos precisam funcionar interativamente? → A: Mostrar os estados encontrados lado a lado, com HTML/CSS reutilizável; não recriar a lógica JavaScript do site.
- Q: Como tratar novas gerações do mesmo site? → A: “Mesmo site sobrescreve sempre terá um apenas.” Esta decisão substitui a opção anteriormente recomendada de manter uma versão por captura.
- Q: Como será a aparência do catálogo? → A: Usar a identidade visual extraída do site, com hero e exemplos de layouts reais quando disponíveis, como nos exemplos do acervo.

A varredura das oito categorias foi concluída. Preservação das entradas, ausência de acesso externo, separação das responsabilidades, evidências e aceite humano seguem as decisões existentes e a constitution; não exigiram repetir perguntas. Convenções de identidade, substituição em falha e tratamento de lacunas estão explícitas em Requirements e Assumptions. Arquitetura, algoritmos e bibliotecas ficam para o planejamento.

## User Scenarios & Testing

### User Story 1 - Gerar um catálogo visual fiel sem LLM (Priority: P1)

Como usuário do acervo, quero escolher uma captura local e obter um catálogo com a identidade visual encontrada, para estudar a referência sem montar manualmente o design system.

**Independent Test:** Selecionar uma captura controlada com cores, tipografia, botões e hero conhecidos; gerar sem rede externa ou credenciais e abrir o catálogo. Esta entrega tem valor mesmo antes dos exports e da integração com o botão pós-download.

**Acceptance Scenarios:**

1. Dada uma captura válida, quando a geração termina, então o catálogo mostra fundamentos e amostras extraídos dessa captura, com navegação entre as seções disponíveis.
2. Dado um hero identificável e preservado, então o catálogo apresenta esse padrão visual e sua origem, sem inventar um hero para fontes que não o contenham.
3. Dado um fundamento ou componente ausente, então o catálogo não cria uma amostra fictícia e informa a ausência quando relevante à cobertura.
4. Dados os mesmos arquivos e a mesma versão/configuração do gerador, então a extração e os identificadores de itens permanecem equivalentes entre execuções, desconsiderando metadados de execução.

### User Story 2 - Reutilizar tokens e exemplos HTML/CSS (Priority: P1)

Como usuário, quero consultar e copiar tokens e exemplos com suas dependências, para reutilizar a referência sem reescrever seus valores ou depender da pasta original da captura.

**Independent Test:** Gerar os exports para uma captura controlada; copiar somente o diretório de saída para outro local e abrir um exemplo com seus assets locais. Conferir seus valores com as evidências de origem.

**Acceptance Scenarios:**

1. Dados tokens extraídos, então CSS e JSON representam os mesmos itens e valores e o catálogo permite localizar sua origem.
2. Dado um componente com variantes visuais encontradas, então seus exemplos identificam as variantes e entregam HTML/CSS e dependências necessárias.
3. Dado um componente dependente do contexto de layout, então o exemplo inclui esse contexto ou informa a limitação de isolamento.
4. Dado apenas um candidato em CSS sem uso comprovado, então ele não é apresentado como token observado nem componente confirmado.

### User Story 3 - Examinar estados e modos disponíveis (Priority: P2)

Como usuário, quero comparar as amostras por página, modo e estado, para distinguir variações reais sem inventar o comportamento original.

**Independent Test:** Gerar a partir de uma captura com desktop/mobile e estados conhecidos de menu e foco; verificar as amostras lado a lado e suas referências.

**Acceptance Scenarios:**

1. Dados dois estados capturados do mesmo componente, então ambos são identificados e exibidos separadamente, sem exigir interação para reproduzi-los.
2. Dado somente desktop capturado, então mobile não aparece como observado nem é inventado a partir de um viewport menor.
3. Dados valores diferentes entre páginas, frames ou estados, então a diferença continua rastreável e não é apagada por uma deduplicação indevida.
4. Dado um exemplo visual, então links, formulários e controles não executam ações do site de origem.

### User Story 4 - Aproveitar capturas antigas e parciais (Priority: P2)

Como usuário, quero gerar também a partir do acervo antigo ou incompleto, para aproveitar o material existente com clareza sobre o que não foi recuperado.

**Independent Test:** Usar uma pasta legada de HTML/CSS/assets sem relatório e uma captura nova parcial com fonte ausente. Gerar com acesso externo bloqueado e verificar a classificação e as lacunas.

**Acceptance Scenarios:**

1. Dada uma entrada legada com material útil, então o sistema gera o que é sustentado localmente e identifica a ausência de metadados, estilos ou estados da captura original.
2. Dada uma fonte não disponível localmente, então a dependência é relatada e qualquer fallback não é atribuído à aparência original.
3. Dada uma entrada sem material útil suficiente para fundamentos ou exemplos, então há erro explicado e nenhum catálogo vazio é publicado como sucesso.
4. Dado apenas CSS declarado ou um screenshot, então o sistema distingue o que pode verificar de uma observação original; screenshot sozinho não é tratado como HTML/CSS extraído.

### User Story 5 - Iniciar e acompanhar pela interface existente (Priority: P2)

Como usuário, quero gerar após um download ou a partir de uma captura salva, acompanhar as etapas e abrir o resultado, sem repetir a captura.

**Independent Test:** Usar a interface com uma captura útil concluída e outra legada já salva; verificar início, progresso, destino e acesso posterior ao resultado.

**Acceptance Scenarios:**

1. Dado um download completo ou parcial útil, então há uma ação “Gerar design system”; terminar o download não dispara a geração automaticamente.
2. Dado o acervo local, então posso selecionar uma captura existente e reconhecer qual entrada será usada.
3. Durante a execução, então vejo etapas e tempo decorrido; ausência de nova atividade ou perda de conexão não é apresentada como avanço comprovado.
4. Ao terminar, então vejo destino, qualidade, lacunas e acesso ao catálogo, aos exports e ao relatório.
5. Após reiniciar o serviço, então o resultado já publicado permanece localizável sem depender da sessão de geração.

### User Story 6 - Manter um único design system por site (Priority: P1)

Como usuário, quero substituir o design system do mesmo site a cada geração, para manter somente um resultado atual.

**Independent Test:** Gerar a partir da captura A e depois B do mesmo site, com componentes diferentes; verificar destino estável e saída atualizada. Simular falha durante outra geração e comparar o resultado anterior.

**Acceptance Scenarios:**

1. Dadas duas capturas do mesmo site, então a geração B substitui os artefatos do design system A no mesmo destino, sem criar sufixos de versão.
2. Dado um componente que existe em A e não em B, então ele não continua listado ou exportado como parte da saída atual de B.
3. Dada falha ou interrupção antes de a nova saída estar pronta, então o resultado anteriormente publicado permanece utilizável.
4. Dada uma nova saída útil porém parcial, então ela pode substituir a anterior, com a condição parcial e seus motivos explícitos; não há uma política implícita de manter a versão de maior cobertura.
5. Dadas as capturas, originais e arquivos não pertencentes ao design system substituído, então eles permanecem inalterados.
6. Dadas solicitações simultâneas para o mesmo site, então a interface impede ou ordena a concorrência de forma explícita; não publica mistura de gerações.

### Edge Cases

- Pasta sem HTML, ilegível ou vazia; relatório inválido ou incompatível; estilos observados ausentes ou sem associação verificável ao DOM.
- HTML minificado ou grande, CSS não utilizado, regras duplicadas, variáveis com mesmo nome e valores diferentes por escopo, mídia ou estado.
- Capturas de desktop/mobile com cobertura desigual, estados ausentes, frames com estilos próprios e nomes de componentes ambíguos.
- Elementos repetidos por estado ou página: frequência por contexto não equivale automaticamente a importância visual ou intenção semântica.
- Fontes, imagens ou folhas de estilo ausentes; URLs remotas ainda presentes; conteúdo dependente de JavaScript sem representação local.
- Canvas e Shadow DOM indisponíveis: usar somente representações já existentes, identificadas como tal, sem chamá-las de componentes editáveis.
- Pseudo-elementos, IDs duplicados e estilos de página que possam contaminar o catálogo ou outros exemplos.
- Animações que dependem de scripts: documentar as definições locais verificáveis sem prometer a execução do comportamento original.
- Captura legada sem URL identificável: solicitar a identificação do site antes de publicar, sem adivinhar por uma imagem ou por uma marca textual.
- Destino preexistente com arquivos de referência, aliases legados, falta de espaço/permissão, atualização interrompida e pedidos concorrentes.

## Requirements

### Functional Requirements

- **FR-001**: O sistema DEVE permitir gerar independentemente do download a partir de uma captura local selecionada, nova ou legada.
- **FR-002**: A interface DEVE oferecer geração após captura útil e seleção de capturas já salvas; a geração NÃO DEVE ocorrer automaticamente ao concluir o download.
- **FR-003**: O fluxo completo DEVE funcionar sem LLM, credencial, serviço de IA ou acesso externo, inclusive para fontes, assets e validação das amostras.
- **FR-004**: O sistema DEVE identificar a entrada usada, seus arquivos relevantes, origem conhecida, modos/estados disponíveis e lacunas, preservando os arquivos de entrada.
- **FR-005**: O resultado DEVE ser publicado em um destino estável `design-system/original/<site>/`, contendo `design-system.html`, tokens CSS/JSON, exemplos HTML/CSS, dependências locais e relatório de geração.
- **FR-006**: O catálogo DEVE usar a identidade visual comprovada pela captura; cores, fontes e estilos do acervo de exemplos NÃO DEVEM ser importados como se pertencessem ao site selecionado.
- **FR-007**: Hero e exemplos de layout DEVERÃO usar padrões presentes na fonte, com referência à origem; ausência ou identificação incerta DEVE ser indicada sem criar um padrão novo.
- **FR-008**: O catálogo DEVE organizar os fundamentos encontrados por categoria, apresentar amostras visuais e valores e permitir navegação entre seções.
- **FR-009**: A extração DEVE separar observações originais, declarações CSS locais, medições da cópia local e inferências determinísticas. Cada item DEVE declarar seu tipo de evidência.
- **FR-010**: Todo token e exemplo exportado DEVE possuir referência verificável à fonte local e ao contexto disponível; uma associação incerta DEVE ser declarada, nunca fabricada.
- **FR-011**: Os tokens DEVERÃO cobrir as famílias verificáveis no material: cores/superfícies/gradientes, tipografia, espaçamentos, bordas/raios, sombras e dimensões/layout; motion somente se sustentado por declarações locais.
- **FR-012**: Tokens CSS e JSON DEVEM ter correspondência de identificadores e valores. Nomes inferidos DEVEM ser distinguíveis de nomes explicitamente presentes no site, sem atribuir papéis como “primary” por suposição.
- **FR-013**: Normalização e agrupamento NÃO DEVEM alterar os valores da fonte, apagar variantes visuais relevantes nem fundir itens de escopos incompatíveis. O valor de origem DEVE continuar consultável.
- **FR-014**: Componentes DEVEM ser exemplares encontrados ou candidatos identificados como tais; rótulos por regras NÃO DEVEM ser apresentados como a nomenclatura oficial da marca.
- **FR-015**: Os exemplos DEVERÃO fornecer HTML/CSS utilizável com dependências e contexto necessários, identificando quando a aparência só pode ser preservada em um fragmento maior.
- **FR-016**: Os estados efetivamente encontrados DEVEM ser apresentados lado a lado e ligados à sua fonte. Estados não capturados ou não verificáveis NÃO DEVEM ser inventados.
- **FR-017**: A geração NÃO DEVE recriar a lógica JavaScript do site. Demonstrações NÃO DEVEM enviar formulários, navegar para a origem, executar scripts originais ou acionar serviços externos.
- **FR-018**: Desktop/mobile, páginas e frames da captura selecionada DEVEM manter suas identidades. Variações responsivas inferidas ou declaradas DEVEM ser diferenciadas das observadas.
- **FR-019**: Fontes, imagens e ícones usados DEVEM ser locais e rastreáveis; ausência, substituição visual ou representação estática DEVE constar do catálogo/relatório.
- **FR-020**: O catálogo e os exemplos DEVEM continuar utilizáveis ao mover o diretório de saída, com dependências locais resolvidas sem depender do caminho absoluto da captura.
- **FR-021**: O sistema DEVE aceitar entradas legadas sem exigir previamente o formato novo; DEVE informar quais informações não existem e como isso afeta a confiabilidade da saída.
- **FR-022**: Uma geração útil com lacunas DEVE ser entregue como parcial, com motivos; entrada sem evidência útil ou falha impeditiva DEVE resultar em erro explicado, sem publicar sucesso vazio.
- **FR-023**: O relatório DEVE distinguir status de execução de qualidade da extração e registrar entrada, identidade do site, configuração/versão do gerador, evidências, itens produzidos, exclusões, inferências, lacunas e verificações executadas.
- **FR-024**: A interface DEVE apresentar progresso real por etapa, tempo decorrido, último sinal de atividade e falhas de conexão, sem porcentagem ou atividade inventada.
- **FR-025**: O resultado DEVE permitir abrir o catálogo e acessar os tokens, exemplos e relatório, inclusive após reiniciar o serviço.
- **FR-026**: Para a mesma identidade de site, cada nova geração útil DEVE substituir o design system anteriormente publicado, no mesmo destino, sem manter versões ativas ou criar diretórios numerados.
- **FR-027**: A substituição DEVE ocorrer somente com a nova saída pronta; erro ou interrupção não DEVE apagar nem tornar inutilizável o resultado anterior.
- **FR-028**: A substituição DEVE remover da saída ativa os artefatos gerados obsoletos, sem apagar capturas, originais ou arquivos não pertencentes ao design system substituído. Arquivos existentes cuja função seja de referência, como um `index.html` original, DEVEM ser preservados.
- **FR-029**: A identidade do site e o destino DEVERÃO ser apresentados antes da geração e permanecer estáveis entre capturas do mesmo site; dados insuficientes para identificação DEVEM ser solicitados ao usuário.
- **FR-030**: O sistema DEVE impedir publicação concorrente que misture gerações do mesmo site, mantendo explícito qual solicitação será processada.
- **FR-031**: Para os mesmos insumos e versão/configuração, os itens e associações produzidos DEVEM ser reprodutíveis; datas e demais metadados de execução podem variar.
- **FR-032**: A apresentação DEVE oferecer títulos, navegação e controles de documentação acessíveis por teclado, mantendo as limitações de acessibilidade dos exemplos de origem identificadas, sem redesenhar silenciosamente os componentes.
- **FR-033**: A leitura e a publicação DEVEM permanecer dentro das raízes locais autorizadas; paths, referências e conteúdo capturado NÃO DEVEM permitir escrita fora do destino ou execução de conteúdo ativo na origem da interface.
- **FR-034**: O sistema DEVE registrar aceite final pendente do usuário; verificações locais aprovadas NÃO DEVEM declarar recuperação integral do design system oficial ou aceite humano.

### Key Entities

- **Source Capture**: Entrada local selecionada, moderna ou legada, com arquivos, identidade conhecida e cobertura disponível.
- **Site Identity**: Identidade estável que relaciona as capturas ao único destino atual de design system.
- **Evidence**: Arquivo/elemento ou regra e contexto de página, frame, modo, estado e tipo de observação que sustenta um item.
- **Design Token**: Valor ou agrupamento documentado, com identificador, categoria, evidências e natureza declarada/observada/inferida.
- **Component Example**: Fragmento HTML/CSS encontrado, dependências, contexto, variantes/estados e limitações de isolamento.
- **Generated Design System**: Catálogo, tokens, exemplos e dependências atuais associados a um site e à captura selecionada.
- **Generation Report**: Registro da execução, proveniência, cobertura, qualidade, verificações, lacunas e aceite.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Para uma fonte controlada com fundamentos, hero e componentes conhecidos, o resultado apresenta os itens esperados com valores e referências verificáveis, sem introduzir itens ausentes.
- **SC-002**: Uma geração completa e outra legada útil podem ser realizadas com zero solicitações externas bem-sucedidas e sem credenciais ou LLM; eventuais dependências recusadas são registradas.
- **SC-003**: 100% dos tokens e exemplos exportados possuem identificação de evidência e natureza da informação; CSS/JSON não divergem em identificadores e valores.
- **SC-004**: Em amostras controladas, estados e diferenças desktop/mobile encontrados permanecem distinguíveis; estados ausentes não aparecem como observados.
- **SC-005**: O catálogo e os exemplos selecionados abrem com recursos locais depois de mover somente o diretório gerado; diferenças ou dependências faltantes ficam explícitas.
- **SC-006**: Ao gerar B após A para o mesmo site, existe um único destino ativo, sua origem é B e itens exclusivos de A não são listados como atuais.
- **SC-007**: Em falha/interrupção controlada antes da substituição, o design system publicado anteriormente permanece utilizável; entradas e arquivos não relacionados conservam seu conteúdo.
- **SC-008**: Entradas vazias, legadas limitadas e modernas parciais produzem erro ou parcial coerente, com motivos consultáveis na interface e no relatório.
- **SC-009**: A interface demonstra geração pelos dois pontos de entrada, progresso antes do término e acesso persistente ao resultado após reinício; reexecução não dispara novo download.
- **SC-010**: Repetir a geração com os mesmos insumos/configuração produz o mesmo conjunto de tokens, exemplos, contextos e referências, exceto metadados de execução.
- **SC-011**: A implementação apresenta testes automatizados da área, contratos travados quando existirem e E2E com navegador real em servidor local, conforme a constitution; a avaliação visual final permanece com o usuário.

## Assumptions

- “Sem necessariamente usar LLM” é atendido por um fluxo completo determinístico sem integração com LLM nesta fase. Uma assistência futura por IA é uma feature separada.
- “Design system original” significa referência extraída do material local, não redesenho nem recuperação garantida da documentação oficial da marca.
- “Mesmo site” usa a identidade de hostname normalizado, sem distinguir HTTP/HTTPS, prefixo `www.`, caminho, query ou fragmento. Subdomínios diferentes e portas não padrão permanecem distintos. Uma entrada legada sem origem confiável exige identificação pelo usuário; marca e apelido de pasta não são identidade suficiente.
- A seleção usa uma única captura como fonte. Se ela reúne páginas e ambos os modos, eles compõem o mesmo resultado. Selecionar outra captura do mesmo site substitui a saída anterior, sem fusão implícita.
- A regra de sobrescrita foi autorizada expressamente para o design system derivado. Ela não autoriza sobrescrever capturas ou originais e não altera a constitution. Arquivos do acervo sem associação verificável ao site não serão migrados ou apagados automaticamente.
- O destino pode conter referências preexistentes. A publicação atualiza o conjunto de artefatos do design system e preserva arquivos alheios a esse conjunto; o catálogo usa `design-system.html`, sem precisar substituir o `index.html` de referência.
- Um resultado parcial útil também substitui o resultado anterior, conforme a escolha de manter somente a geração atual. Falha sem saída útil conserva o resultado publicado.
- Seções, componentes ou estados não sustentados pela captura podem estar ausentes. O relatório explicita o inventário examinado e as limitações; não se promete cobertura de todo o site.
- A interface de documentação pode usar controles próprios de navegação e consulta. Eles não recriam a lógica dos componentes do site.
- Métricas de desempenho, limites de processamento e seu efeito em resultados parciais serão dimensionados no plano com base no acervo e em evidências locais; não será introduzida execução ilimitada silenciosa.
- Não há amostra obrigatória de sites públicos nem nota automática de fidelidade. Evidências sintéticas/locais e avaliação de capturas reais existentes permanecem identificadas separadamente.

## Dependencies

- Capturas locais em `sites/` e artefatos disponíveis da feature `001-website-downloader-captura-completa`; suporte legado não depende da presença do relatório novo.
- Constitution 1.0.0 e fluxo de interface local existente, incluindo as correções de observabilidade.
- Exemplos do acervo como referência de organização visual, sem modificá-los nesta etapa de especificação.
- Planejamento posterior deve definir contratos de entrada/saída, identidade/destino, associação de evidências, substituição segura, limites e critérios de verificação. Esta spec não escolhe stack, bibliotecas ou algoritmo de reconhecimento.

## References

- [Backlog](../../../.planning/backlog.md).
- [Constitution](../../../.planning/memory/constitution.md).
- [Feature de captura](../001-website-downloader-captura-completa/spec.md).
- [Exemplo Netflix](../../../design-system/original/netflix/design-system.html).
- [Exemplo Prime Video](../../../design-system/original/prime-video/design-system.html).
- [Exemplo True Performa](../../../design-system/original/trueperforma.com.br/design-system.html).
- [Prompt existente de extração](../../../prompts/Extract%20HTML%20Design%20System.md), referência histórica de organização, subordinada às decisões desta spec.
