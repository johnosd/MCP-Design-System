# Feature Specification: Gerador de design system no limite sem LLM, com camada opcional de LLM

**Feature Branch:** `005-gerador-ds-limite-sem-llm`  
**Created:** 2026-12-10  
**Status:** Convergida  
**Acceptance Owner:** Usuário solicitante

## Context

O melhor design system do acervo, na avaliação do usuário, é `design-system/new/NeoReader`. Ele foi feito com LLM, combinando várias referências. O gerador sem LLM (features 002 e 004) extrai o design system de um único site capturado e preserva bem as evidências, mas o catálogo que produz está distante dessa qualidade de apresentação.

O pedido é levar ao limite o que regras determinísticas conseguem fazer e só então acrescentar um toque de LLM, sempre opcional.

O NeoReader é a referência de **organização, cobertura e acabamento**. Suas cores, fontes, textos e imagens não são copiados: cada catálogo mantém a identidade do site de onde saiu. Os defeitos conhecidos do NeoReader também não são herdados (corte em tela estreita, modal sem controle de foco, campos sem rótulo associado, problemas de contraste e dependências externas).

### Diagnóstico do estado atual

Comparação de 2026-12-10 entre o NeoReader e os cinco catálogos gerados sem LLM (Verdant, Visual-Collaborat, FIAP, DataCamp e Prime Video):

| # | NeoReader | Gerador atual |
| --- | --- | --- |
| D1 | Poucas dezenas de tokens, com nome e papel | 10.000 tokens nos cinco casos, o limite configurado, com nomes em código. Na FIAP eles representam só 344 pares distintos de propriedade e valor |
| D2 | Tema coerente com a identidade | Verdant é escuro com verde-limão, mas o catálogo saiu branco com destaque azul, cor declarada no CSS que não caracteriza a página |
| D3 | Toda amostra legível | Textos claros sobre palco branco: links do Verdant ficam invisíveis |
| D4 | Botões por hierarquia, tamanho e estado, lado a lado | Exemplares repetidos e nomeados pela classe CSS ("Botão .w-full") |
| D5 | Componentes em HTML/CSS | Cards, grades e navegação aparecem como imagens; botões e campos simples já são vivos |
| D6 | Badges, campos, seleção, abas, modal, vazio, loaders etc. | Famílias não reconhecidas; ícones isolados aparecem como "componente encapsulado" |
| D7 | Estados comparáveis | Em quatro dos cinco catálogos só existe o estado inicial, embora o CSS local declare regras de hover e foco |
| D8 | Hero limpo | Texto do catálogo sobreposto ao texto do hero original |
| D9 | Escala de espaçamento, grid e breakpoints com nome | Listas de valores com contagem de referências |
| D10 | Amostras dominam a leitura | Seletores, contagens, contextos e limitações competem com as amostras |
| D11 | Recortes corretos | Na FIAP, recortes com aviso de cookies, botão flutuante e imagens quebradas no lugar do componente |

As prévias por imagem existem e carregam; o problema de D5 é não serem componentes reutilizáveis na leitura principal.

## Scope

### Included

- Catálogo de um único site capturado, com identidade própria e qualidade de apresentação comparável à do NeoReader, gerado somente por regras.
- Identificação do tema, da paleta, da tipografia e das escalas realmente usadas na página.
- Conjunto enxuto de tokens com nomes por papel, e inventário completo em arquivo separado.
- Componentes vivos em HTML/CSS, agrupados em famílias, variantes, tamanhos e estados, com interações simples próprias do catálogo.
- Derivação de um conjunto base fixo de famílias e estados ausentes, sempre identificados como derivados.
- Layout, espaçamento, grid, breakpoints, ícones, marca e movimento apresentados visualmente.
- Página de evidências separada, ligada a cada item do catálogo.
- Camada opcional de LLM por meio do agente que o usuário já utiliza, reversível e desligável por tipo: nomes e textos, curadoria, crítica visual e componentes derivados.

### Out of Scope

- Combinar dois ou mais sites em um design system novo; isso continua na skill de composição.
- Alterar, regenerar ou redesenhar `design-system/new/NeoReader`, `design-system/new/NeoStudy` e os catálogos feitos manualmente ou por LLM.
- Exigir LLM, credencial, serviço pago ou rede para gerar o catálogo completo.
- Chamar provedores de LLM diretamente, guardar chaves de API ou executar um modelo local.
- Baixar sites novamente, acessar a origem ou mudar o motor de captura para completar lacunas.
- Executar scripts do site capturado ou recriar sua lógica de negócio.
- Gerar componentes para frameworks, pacotes publicados ou um editor visual de tokens.
- Afirmar que o resultado é o design system oficial da marca.
- Regenerar o acervo em massa; cada geração continua sendo pedida pelo usuário.
- Regras específicas para um domínio, template ou site.

## Clarifications

### Sessão 2026-12-10

- Q: Melhorar a extração de um site, a combinação de sites ou ambas? → A: Extração de um site. A combinação fica para outra feature.
- Q: O que fazer com o que não existe na captura? → A: Derivar com os tokens do próprio site e identificar com selo "derivado", separado do "extraído".
- Q: Onde a LLM opcional atua? → A: Nomes e textos, curadoria, crítica visual e derivação de componentes.
- Q: De onde vem a LLM? → A: Do agente já em uso (Claude Code/Codex), por uma skill. O gerador exporta um pacote pequeno, valida a resposta e aplica. Sem chave de API no projeto.
- Q: Quais famílias ausentes derivar? → A: Conjunto base fixo, igual em todo catálogo: botões, badges, campos, checkbox/radio/switch, abas, card, lista, tabela, modal, aviso, dropdown, vazio e loaders.
- Q: Como são os componentes? → A: Vivos, com hover e foco reais, e interação simples por script próprio do gerador em abas, modal, dropdown, accordion e aviso. Estados também aparecem lado a lado.
- Q: O que acontece com o catálogo ao usar a LLM? → A: Camada reversível sobre um único catálogo por site, que pode ser ligada, desligada ou removida sem gerar tudo de novo.
- Q: Com quais sites avaliar? → A: Com as quatro capturas locais: Verdant, Visual-Collaborat, Netflix Media e o portfólio minimalista.
- Q: Como ficam os arquivos de tokens? → A: `tokens.css` e `tokens.json` passam a ter só o conjunto enxuto, com nomes em inglês por papel. O inventário completo vai para um arquivo separado.
- Q: Onde ficam os dados técnicos? → A: Em uma página separada de evidências, com link a partir de cada item.
- Q: Como entram as sugestões da LLM? → A: As válidas são aplicadas direto, marcadas como LLM, e podem ser desligadas por tipo.

### Decisões anteriores alteradas por esta feature

| Decisão das features 002/004 | Nova decisão |
| --- | --- |
| Não criar componentes ou estados ausentes | Criar o conjunto base por regras, sempre com selo "derivado" |
| Componentes somente como estados estáticos | Componentes vivos com interação simples do próprio catálogo; scripts do site continuam proibidos |
| Arquivos de tokens com todos os valores encontrados | Arquivos de tokens enxutos e inventário separado |
| Não atribuir papéis como "cor primária" | Atribuir papéis por regras de uso observável, identificados como inferência |

Continuam válidas: geração manual e local, um único resultado por site, preservação das capturas, falha que mantém o resultado anterior, resultado parcial explícito e aceite final do usuário.

### Varredura de ambiguidade

| Categoria | Resolução |
| --- | --- |
| Escopo funcional | Perguntada: alvo, derivação e papel da LLM. |
| Domínio e dados | Perguntada: contrato dos tokens e conjunto base de famílias. |
| Interação e UX | Perguntada: interatividade, evidências e aplicação das sugestões. |
| Não funcional | Sem pergunta: limites atuais, acessibilidade e operação local já decididos. |
| Integração | Perguntada: origem da LLM. Skill de composição tratada em Dependencies. |
| Casos extremos | Sem pergunta: tratados em Edge Cases. |
| Restrições e terminologia | Sem pergunta: selos definidos em FR-029. |
| Sinais de conclusão | Perguntada: sites do aceite. |

## User Scenarios & Testing

### User Story 1 - Catálogo com a identidade e os fundamentos do site (Priority: P1)

Como usuário, quero abrir o catálogo e reconhecer o site pelo tema, cores, tipografia e abertura, com poucos tokens bem nomeados, para entender e reutilizar a linguagem visual sem decifrar um inventário.

**Why this priority:** tema errado e tokens ilegíveis comprometem todo o restante do catálogo.

**Independent Test:** gerar o catálogo de uma captura escura e de uma clara, sem LLM e sem rede, e conferir tema, paleta, escala tipográfica, abertura, arquivos de tokens e página de evidências.

**Acceptance Scenarios:**

1. **Given** uma captura cuja página é predominantemente escura, **When** o catálogo é gerado, **Then** ele usa tema escuro e a cor de destaque efetivamente visível na página.
2. **Given** um CSS com cores declaradas e nunca aplicadas, **When** a paleta é montada, **Then** essas cores não aparecem como destaque e continuam consultáveis no inventário.
3. **Given** uma captura com milhares de declarações, **When** os tokens são exportados, **Then** os arquivos principais trazem só o conjunto enxuto, com nomes por papel, e o inventário completo fica em arquivo separado.
4. **Given** uma página com hero, **When** o catálogo é aberto, **Then** a abertura usa a composição visual do site sem sobrepor textos.
5. **Given** qualquer item do catálogo, **When** o usuário segue o link de evidências, **Then** encontra origem, contexto, valores e limitações daquele item.

### User Story 2 - Componentes reais organizados por variantes e estados (Priority: P1)

Como usuário, quero ver os componentes do site vivos, agrupados por hierarquia, tamanho e estado, para comparar e copiar o que preciso.

**Why this priority:** é a principal diferença percebida em relação ao NeoReader.

**Independent Test:** gerar o catálogo de uma captura com botões, links, campos, navegação e cards, sem derivação nem LLM, e conferir agrupamento, ausência de duplicatas, estados e reutilização do código.

**Acceptance Scenarios:**

1. **Given** vários botões visualmente equivalentes com classes diferentes, **When** a família é montada, **Then** aparece uma única variante, com as ocorrências registradas nas evidências.
2. **Given** regras locais de hover e foco para um componente capturado só no estado inicial, **When** o catálogo é gerado, **Then** esses estados aparecem como extraídos de declaração, lado a lado e ao interagir.
3. **Given** um componente com texto claro feito para fundo escuro, **When** ele é exibido, **Then** o palco usa uma superfície compatível do próprio site e o texto permanece legível.
4. **Given** um card, uma navegação ou uma grade, **When** aparece no catálogo, **Then** é HTML/CSS reutilizável; imagem só é usada quando a reprodução viva não for fiel, com o motivo nas evidências.
5. **Given** um componente coberto por aviso de cookies ou botão flutuante, **When** a amostra é produzida, **Then** esses elementos não aparecem no recorte.

### User Story 3 - Cobertura completa com derivados identificados (Priority: P2)

Como usuário, quero que todo catálogo cubra o mesmo conjunto base, com o que faltou no site derivado dos seus tokens, para ter um sistema utilizável sem confundir invenção com evidência.

**Why this priority:** aproxima a completude do NeoReader, mas depende dos fundamentos e das variantes extraídas.

**Independent Test:** gerar o catálogo de uma página simples, sem campos, tabela ou modal, e conferir que as famílias ausentes existem, usam só tokens do site, funcionam e têm selo.

**Acceptance Scenarios:**

1. **Given** um site sem tabela nem modal, **When** o catálogo é gerado, **Then** ambos aparecem derivados e com selo visível.
2. **Given** uma família extraída sem estado desabilitado, **When** ela é exibida, **Then** só o estado que falta é derivado, e as variantes extraídas continuam como extraídas.
3. **Given** um site de cantos retos e sem sombra, **When** uma família é derivada, **Then** ela segue essa linguagem em vez de um estilo genérico.
4. **Given** abas, modal, dropdown, accordion e aviso, **When** o usuário interage por mouse ou teclado, **Then** eles funcionam sem nenhum script do site.
5. **Given** um catálogo com derivados, **When** o usuário escolhe ver só o extraído, **Then** os derivados são ocultados.

### User Story 4 - Layout, ícones e movimento demonstrados (Priority: P2)

Como usuário, quero ver grid, espaçamentos, breakpoints, ícones, marca e movimento como demonstrações visuais, para entender como as partes se organizam.

**Why this priority:** completa o catálogo, mas os fundamentos e componentes já têm valor sem essa parte.

**Independent Test:** gerar o catálogo de uma captura com grade, media queries, ícones e transições, e conferir cada demonstração contra as evidências.

**Acceptance Scenarios:**

1. **Given** espaçamentos recorrentes, **When** a escala é montada, **Then** ela mostra uma progressão visual enxuta e informa a base quando houver uma base consistente.
2. **Given** breakpoints repetidos ou quase iguais, **When** são apresentados, **Then** aparecem consolidados, nomeados e em ordem.
3. **Given** composições recorrentes, **When** a seção de layout é gerada, **Then** mostra esquemas como grade, divisão em duas colunas e rodapé, ligados ao exemplo real.
4. **Given** ícones encontrados, **When** são exibidos, **Then** formam uma galeria de ícones, sem repetição e fora das famílias de componentes.
5. **Given** movimentos compatíveis, **When** o usuário interage, **Then** vê a demonstração no próprio componente ou em uma amostra, com opção de menos movimento.

### User Story 5 - Toque opcional de LLM pelo agente (Priority: P3)

Como usuário, quero pedir ao agente que já uso um refinamento do catálogo e poder desligá-lo, para ganhar acabamento sem depender de LLM nem perder a versão determinística.

**Why this priority:** por decisão do usuário, só entra depois do limite sem LLM.

**Independent Test:** partir de um catálogo pronto, aplicar uma resposta gravada, ligar e desligar cada tipo, remover a camada e conferir o retorno exato ao catálogo original. O teste não precisa de LLM real.

**Acceptance Scenarios:**

1. **Given** um catálogo pronto, **When** o usuário aciona a skill, **Then** o gerador fornece um pacote pequeno, valida a resposta e aplica as sugestões válidas com selo "LLM".
2. **Given** sugestões aplicadas, **When** o usuário desliga só os nomes, **Then** os nomes determinísticos voltam e os demais tipos permanecem.
3. **Given** uma resposta com cor inexistente, script ou referência externa, **When** é validada, **Then** esse item é recusado com motivo e os itens válidos continuam.
4. **Given** uma crítica visual do catálogo, **When** é aplicada, **Then** somente correções que o gerador conhece são executadas; as demais ficam como observação.
5. **Given** nenhum uso de LLM, **When** o catálogo é gerado, **Then** nada fica vazio, pendente ou com aviso de recurso ausente.

### Edge Cases

- Site sem cor de destaque: o catálogo assume a paleta neutra, sem eleger uma cor artificial.
- Site com várias cores de destaque equivalentes, como um site ilustrado: todas são apresentadas, e a escolhida para ações vem dos controles interativos.
- Página com seções claras e escuras: ambas as superfícies são documentadas, e cada amostra usa a superfície onde foi encontrada.
- Fundo formado por imagem, vídeo ou gradiente, com `body` transparente ou branco: o tema segue o que é visto, não a cor do `body`.
- Casca externa que hospeda a página em um frame: a identidade e os componentes vêm do conteúdo principal, não da casca.
- Classes ofuscadas ou utilitárias: nunca viram nome de componente.
- Fonte ausente ou com licença que impede o uso local: o substituto é identificado.
- Captura antiga, sem estilos observados: o catálogo é gerado com o que o CSS e a cópia local permitem, com resultado parcial.
- Captura só desktop ou só mobile: o catálogo não afirma comportamento responsivo que não foi declarado nem observado.
- Página com pouquíssimos elementos: o conjunto base é derivado e a proporção entre extraído e derivado fica visível.
- Componente extraído ilegível ou inacessível na origem: permanece fiel, com a limitação nas evidências; derivados não repetem o problema.
- Texto muito longo, em outro idioma ou da direita para a esquerda: a amostra continua legível, sem quebrar o catálogo.
- Conteúdo capturado que contenha instruções para agentes: é tratado como dado, nunca como comando.
- Resposta da LLM vazia, parcial, inválida ou de outra geração: não altera o catálogo.
- Geração nova após aplicar a LLM: a camada anterior é preservada como desatualizada e não é aplicada sozinha.
- Falha durante a geração ou aplicação: o último resultado utilizável permanece.

## Requirements

### Functional Requirements

#### Identidade e fundamentos

- **FR-001:** O gerador DEVE produzir o catálogo completo sem LLM, credencial ou acesso à rede.
- **FR-002:** O tema do catálogo DEVE seguir a superfície predominante efetivamente vista no conteúdo principal da captura, inclusive quando ela vier de imagem, gradiente ou seção.
- **FR-003:** Cores de destaque DEVEM ser escolhidas pelo uso visível, com prioridade para controles interativos. Valores apenas declarados NÃO DEVEM ser apresentados como destaque.
- **FR-004:** A paleta DEVE agrupar cores por papel (fundo, superfície, texto, borda, destaque e estado), unificando valores visualmente equivalentes e mostrando escalas tonais quando houver.
- **FR-005:** Cores de sucesso, alerta e erro DEVEM ser identificadas como extraídas somente com evidência de uso; na ausência, são derivadas conforme FR-019.
- **FR-006:** A tipografia DEVE ser apresentada como escala ordenada, com papéis distintos, sem níveis repetidos, incluindo famílias, pesos, altura de linha e espaçamento entre letras.
- **FR-007:** Espaçamentos, raios, bordas, sombras, durações e curvas DEVEM ser consolidados em escalas curtas e ordenadas, com tolerância a valores quase iguais.
- **FR-008:** Os arquivos principais de tokens DEVEM conter só o conjunto enxuto, em CSS e JSON equivalentes, com nomes em inglês por papel, estáveis entre gerações da mesma captura e sem códigos opacos.
- **FR-009:** Cada token enxuto DEVE manter valor, classificação e ligação com suas evidências. O inventário completo DEVE ficar em arquivo separado.
- **FR-010:** Cortes por limite DEVEM preservar primeiro os valores mais usados e ser informados; repetições NÃO DEVEM consumir o limite de valores distintos.
- **FR-011:** A abertura DEVE usar a composição e a identidade do site, sem sobrepor o texto do catálogo ao texto original.

#### Componentes extraídos

- **FR-012:** Componentes DEVEM ser reconhecidos por função, estrutura e aparência, sem depender de domínio, template, texto, classe ou identificador específico.
- **FR-013:** Elementos visualmente equivalentes DEVEM formar uma única variante, e variantes DEVEM ser organizadas por família, hierarquia, tamanho e estado.
- **FR-014:** Nomes exibidos DEVEM descrever função e variante em português. Seletores, classes e identificadores ficam só nas evidências.
- **FR-015:** Botões, links, campos, navegação, cards, listas, grades e badges extraídos DEVEM ser HTML/CSS vivo e copiável. Imagem só é admitida quando a reprodução viva não for fiel, com motivo registrado.
- **FR-016:** Estados DEVEM reunir os capturados e os declarados nas regras locais, distinguindo as duas origens, e aparecer lado a lado.
- **FR-017:** Cada amostra DEVE ser exibida sobre uma superfície compatível do próprio site. Amostras vazias, cortadas, com recurso quebrado ou ilegíveis por erro do catálogo NÃO DEVEM aparecer na leitura principal.
- **FR-018:** Avisos de cookies, botões flutuantes, cascas de hospedagem e outros elementos alheios ao componente NÃO DEVEM aparecer nos recortes.

#### Derivação

- **FR-019:** Todo catálogo DEVE cobrir o conjunto base: botões, badges, campos, checkbox/radio/switch, abas, card, lista, tabela, modal, aviso, dropdown, vazio e loaders. O que faltar é derivado por regras.
- **FR-020:** O que foi extraído DEVE prevalecer. A derivação completa só famílias, variantes ou estados ausentes.
- **FR-021:** Derivados DEVEM usar somente os tokens do site e seguir sua linguagem de cantos, bordas, sombras, densidade, tipografia e movimento.
- **FR-022:** Quando faltar um valor indispensável, como a cor de erro, ele DEVE ser calculado a partir da paleta do site e identificado como derivado também nos tokens.
- **FR-023:** Derivados DEVEM ter selo visível junto da amostra, nos tokens e na página de evidências, com a regra usada.
- **FR-024:** O usuário DEVE poder ocultar e exibir os derivados no catálogo.

#### Interação e acessibilidade

- **FR-025:** Abas, modal, dropdown, accordion e aviso DEVEM funcionar com comportamento próprio do catálogo. Scripts do site NÃO DEVEM ser executados.
- **FR-026:** Todas as interações do catálogo DEVEM funcionar por teclado, com foco visível, rótulos associados, fechamento por Escape e retorno de foco no modal.
- **FR-027:** A interface do catálogo e os componentes derivados DEVEM atender ao contraste mínimo WCAG 2.1 AA e à preferência por menos movimento. Componentes extraídos permanecem fiéis, com falhas registradas.
- **FR-028:** O catálogo DEVE ser utilizável em tela larga e estreita, sem corte de conteúdo nem rolagem horizontal da página.

#### Layout, ícones, movimento e evidências

- **FR-029:** Cada item DEVE indicar uma única classificação: **extraído** (visto ou declarado na captura), **derivado** (criado por regra) ou **LLM** (alterado ou criado pela camada opcional).
- **FR-030:** A seção de layout DEVE demonstrar contêiner, grade, escala de espaçamento, breakpoints consolidados e composições recorrentes encontradas.
- **FR-031:** Ícones e marca DEVEM ter galeria própria, sem repetição e fora das famílias de componentes.
- **FR-032:** Movimentos compatíveis DEVEM ser demonstrados nos componentes ou em amostras comparáveis, preservando os controles e as evidências da feature 004.
- **FR-033:** O catálogo principal DEVE mostrar amostra, nome, valor e selo. Seletores, contextos, contagens, medições e limitações DEVEM ficar na página de evidências, com link por item.
- **FR-034:** Resultado parcial DEVE ser informado no catálogo de forma curta, com acesso aos motivos na página de evidências.
- **FR-035:** Catálogo, evidências, tokens, inventário e exemplos DEVEM funcionar ao copiar a pasta inteira, sem recursos externos.

#### Geração e compatibilidade

- **FR-036:** A mesma captura com a mesma configuração DEVE gerar o mesmo conteúdo, exceto identificadores e datas da execução.
- **FR-037:** A geração DEVE manter pontos de entrada, progresso, limites, identidade por site, substituição única e recuperação de falha existentes.
- **FR-038:** Capturas, originais, catálogos manuais e arquivos alheios à geração DEVEM permanecer intactos.
- **FR-039:** Capturas modernas e antigas DEVEM continuar aceitas, com resultado parcial quando faltarem evidências.
- **FR-040:** Antes de publicar, o gerador DEVE verificar o próprio catálogo quanto a amostras vazias, recursos quebrados, duplicatas, contraste, sobreposição e corte, corrigindo por regra ou registrando o que restou.

#### Camada opcional de LLM

- **FR-041:** A LLM DEVE ser acionada só por pedido explícito do usuário, pelo agente que ele já utiliza, sobre um catálogo pronto. O projeto NÃO DEVE exigir nem armazenar chave de provedor.
- **FR-042:** O gerador DEVE exportar um pacote com o mínimo necessário para os tipos escolhidos. O usuário DEVE saber, antes do uso, quais textos e imagens da captura serão lidos pelo agente.
- **FR-043:** O pacote NÃO DEVE incluir a captura completa, valores preenchidos em formulários, credenciais, cookies ou parâmetros de URL.
- **FR-044:** O usuário DEVE poder escolher um ou mais tipos: nomes e textos, curadoria, crítica visual e componentes derivados.
- **FR-045:** Nomes e textos PODEM mudar só a apresentação; identificadores e valores dos tokens NÃO DEVEM mudar.
- **FR-046:** Curadoria PODE escolher, ordenar e agrupar só itens já encontrados pelas regras. Nada é apagado das evidências.
- **FR-047:** Crítica visual DEVE resultar em correções de uma lista conhecida pelo gerador ou em observações sem efeito automático.
- **FR-048:** Componentes criados pela LLM DEVEM usar só tokens do site, sem script, recurso externo ou conteúdo executável, e passar pelas mesmas verificações dos derivados.
- **FR-049:** Toda resposta DEVE ser validada item a item. Itens inválidos são recusados com motivo, sem impedir os válidos.
- **FR-050:** Sugestões válidas DEVEM ser aplicadas diretamente, com selo "LLM", e poder ser desligadas por tipo ou removidas por completo, sem nova geração.
- **FR-051:** A camada DEVE ficar separada do resultado determinístico e vinculada à geração que a originou. Uma nova geração a marca como desatualizada e não a aplica.
- **FR-052:** Conteúdo da captura e resposta do agente DEVEM ser tratados como dados não confiáveis, sem autoridade para executar comandos ou alterar arquivos fora da camada.

### Key Entities

- **Identidade visual:** tema, superfícies, destaque, tipografia e linguagem formal do site, com suas evidências.
- **Token enxuto:** nome por papel, valor, classificação e evidências.
- **Inventário:** todos os valores encontrados, com origem e escopo.
- **Família, variante e estado:** agrupamento dos componentes por função, aparência e condição.
- **Amostra:** componente vivo, superfície em que aparece, classificação e ligação com as evidências.
- **Regra de derivação:** família ou estado criado, tokens usados e motivo.
- **Página de evidências:** origem, contextos, ocorrências, limitações e verificações por item.
- **Pacote para o agente:** recorte do catálogo enviado para refinamento, por tipo.
- **Camada LLM:** sugestões aceitas, recusadas e desligadas, vinculadas a uma geração.

## Success Criteria

### Measurable Outcomes

As quatro capturas do aceite são Verdant, Visual-Collaborat, Netflix Media e o portfólio minimalista.

- **SC-001:** As quatro capturas geram catálogo utilizável sem LLM, credencial ou solicitação de rede externa, dentro do limite de tempo padrão atual.
- **SC-002:** Cada arquivo principal de tokens tem no máximo 150 tokens, sem valores repetidos no mesmo papel e sem nomes opacos.
- **SC-003:** Nas quatro capturas, o tema claro ou escuro e a cor de destaque correspondem aos screenshots de referência, em conferência visual registrada.
- **SC-004:** Nenhuma amostra da leitura principal está vazia, com recurso quebrado, cortada ou ilegível por erro do catálogo.
- **SC-005:** Nenhuma família mostra duas variantes extraídas visualmente equivalentes.
- **SC-006:** 100% das famílias do conjunto base estão presentes em cada catálogo, com classificação visível.
- **SC-007:** 100% dos botões, links e campos extraídos e ao menos 90% dos cards, navegações, listas e grades são componentes vivos; cada exceção tem motivo registrado.
- **SC-008:** Nenhum seletor, classe, identificador ou contagem de referências aparece no catálogo principal, e todo item leva às suas evidências.
- **SC-009:** Famílias com regras locais de hover ou foco mostram esses estados, mesmo quando a captura só tem o estado inicial.
- **SC-010:** Duas gerações da mesma captura produzem conteúdo idêntico, desconsiderando identificadores e datas da execução.
- **SC-011:** Em 1440 e 390 pixels de largura, o catálogo não tem corte de conteúdo, rolagem horizontal da página ou sobreposição de textos.
- **SC-012:** Todas as interações do catálogo são concluídas só com teclado, e a interface e os derivados não têm violação de contraste AA.
- **SC-013:** Desligar ou remover a camada LLM restaura exatamente o catálogo determinístico, e desligar um tipo não altera os demais.
- **SC-014:** Respostas com valor inexistente, script, recurso externo ou geração incorreta têm 100% dos itens inválidos recusados e nenhum efeito no catálogo.
- **SC-015:** Os arquivos das capturas e os catálogos manuais permanecem idênticos após as gerações e testes.
- **SC-016:** O usuário compara os catálogos sem LLM das quatro capturas com o NeoReader e registra o aceite da qualidade. Testes automatizados não substituem esse aceite.

## Assumptions

- O limite de 150 tokens é um teto de apresentação, não uma meta a preencher.
- O idioma da interface do catálogo é português; os textos das amostras extraídas ficam no idioma do site.
- "Vivo" significa HTML/CSS real e interativo no nível visual. Links e formulários das amostras não navegam nem enviam dados.
- Textos de exemplo dos derivados são neutros ou aproveitam textos da captura, sem inventar dados da marca.
- O conjunto base é o mínimo. Famílias adicionais encontradas no site, como carrossel, accordion ou progresso, também são exibidas; accordion não é derivado quando ausente.
- As quatro capturas do aceite têm só o estado inicial e não têm a extensão de evidências da feature 004. O gerador precisa funcionar bem nessa condição; capturas mais ricas podem render mais estados e movimentos.
- As capturas de FIAP, DataCamp e Prime Video não estão em `sites/`. Seus catálogos atuais permanecem como estão até nova captura pedida pelo usuário.
- Ao usar a camada LLM, o agente escolhido pelo usuário pode enviar o pacote ao provedor dele. É uma escolha do usuário a cada uso, informada antes.
- "No limite sem LLM" é avaliado pelos critérios acima e pelo aceite do usuário, sem promessa de igualar a criatividade de uma composição original.

## Dependencies

- Capturas, evidências e validações das features 001 a 004.
- Contratos travados da feature 002: exigem que cada token exportado tenha nome, valor, classificação e evidências, com CSS e JSON equivalentes. O conjunto enxuto precisa respeitá-los.
- Skill de composição, que lê os arquivos de tokens, componentes e relatório: deve continuar funcionando com o novo formato e conhecer o inventário e os selos.
- Constitution vigente, em especial preservação de originais (II), honestidade das limitações (IV), simplicidade (V) e soluções gerais, sem regra por site (VI).
- Histórias 1 a 4 entregues e avaliadas antes da história 5, conforme a ordem pedida pelo usuário.

## References

- `design-system/new/NeoReader/design_system.html` — referência de organização, cobertura e acabamento.
- `.docs/avaliacao-gerador-design-system-2026-12-07.md` — forças e defeitos do NeoReader.
- `.sdd/specs/002-design-system-extracao-deterministica/spec.md` — geração determinística original.
- `.sdd/specs/004-captura-componentes-estados-motion/spec.md` — evidências de componentes, estados e movimento.
- `.planning/memory/design-system-extraction.md` e `.planning/memory/constitution.md`.
