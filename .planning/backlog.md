# Backlog
Painel único de ideias futuras e status de features/bugs geridas pelo
sistema sdd-*.

## Features

| Slug | Feature | Status | Spec | Progresso |
| --- | --- | --- | --- | --- |
| 001-website-downloader-captura-completa | Captura completa e fiel de sites para extração de design systems | Implementada | [spec](../.sdd/specs/001-website-downloader-captura-completa/spec.md) | 40/40 (100%) |
| 002-design-system-extracao-deterministica | Geração determinística do design system original | Implementada | [spec](../.sdd/specs/002-design-system-extracao-deterministica/spec.md) | 52/52 (100%) |
| 003-captura-paralela-e-motion | Captura mais rápida, concorrência controlada e movimento offline | Implementada | [spec](../.sdd/specs/003-captura-paralela-e-motion/spec.md) | 29/29 (100%) |
| 004-captura-componentes-estados-motion | Captura orientada a componentes, estados e movimento para design systems | Implementada | [spec](../.sdd/specs/004-captura-componentes-estados-motion/spec.md) | 66/66 (100%) |
| 005-gerador-ds-limite-sem-llm | Gerador de design system no limite sem LLM, com camada opcional de LLM | Convergida | [spec](../.sdd/specs/005-gerador-ds-limite-sem-llm/spec.md) | 68/68 (100%) |
| 006-gestao-web-claude | Gestão completa pela web, versão do design system pelo Claude e captura paralela | Em Execução | [spec](../.sdd/specs/006-gestao-web-claude/spec.md) | 62/63 (98.41%) |

### 001-website-downloader-captura-completa — Captura completa e fiel de sites

- **Registrada em:** 2026-12-06.
- **Objetivo:** ampliar o conteúdo e os estados capturados pelo Website Downloader, preservar a fidelidade visual e produzir evidências úteis à extração de design systems.
- **Agrupamento:** uma única feature com os dez itens abaixo, executáveis em etapas. Inclui todas as oportunidades discutidas e as duas correções identificadas na revisão do motor.
- **Status:** implementada; 40/40 tarefas e verificações locais aprovadas. Aceite final do usuário pendente; constitution e decisões da spec preservadas.
- **Plano e tarefas:** [plan.md](../.sdd/specs/001-website-downloader-captura-completa/plan.md) · [tasks.md](../.sdd/specs/001-website-downloader-captura-completa/tasks.md) · [handoff.md](../.sdd/specs/001-website-downloader-captura-completa/handoff.md). Os dez itens possuem implementação e evidências em [verification.md](../.sdd/specs/001-website-downloader-captura-completa/verification.md).
- **Origem:** revisão de `website_downloader/downloader.py` e discussão sobre ampliar a extração. Os riscos de colisão de tokens e captura incompleta de iframes foram fundamentados no código; as correções possuem contratos e testes Chromium locais, descritos na verificação.

#### Itens da feature

| Item | Etapa | Entrega esperada |
| --- | --- | --- |
| WD-01 | Fidelidade e preservação | Preservar os documentos e recursos originais recebidos e um DOM renderizado de referência, além da versão adaptada para uso offline. Manter os originais disponíveis para comparação e recuperação. |
| WD-02 | Fidelidade e preservação | Corrigir a possível colisão de tokens entre arquivos CSS, separando a análise/geração de tokens dos estilos originais. Revisar as correções de scroll, visibilidade e remoção de scripts para evitar alterações visuais indevidas e registrar as transformações aplicadas. |
| WD-03 | Conteúdo e carregamento | Capturar o DOM renderizado do iframe correto, incluindo `srcdoc` e frames aninhados quando acessíveis. Aplicar espera, rolagem e coleta de recursos dentro do frame, preservando a base correta para resolver suas URLs. |
| WD-04 | Conteúdo e carregamento | Substituir a dependência exclusiva de pausas fixas por critérios de prontidão e estabilidade de conteúdo, fontes e imagens. Melhorar a rolagem de páginas e containers, com limites configuráveis e registro do que ficou pendente. |
| WD-05 | Estados da interface | Capturar estados relevantes em desktop e mobile: menus abertos, abas, accordions, dropdowns, hover e foco. Salvar HTML e screenshots por estado, preservando também o estado inicial e identificando as interações realizadas. |
| WD-06 | Extração para design systems | Extrair estilos efetivamente aplicados: tipografia, cores, espaçamentos, bordas, sombras, dimensões e pseudo-elementos `::before`/`::after`. Relacionar os resultados aos elementos, estados e recursos de origem, distinguindo valores observados de tokens inferidos. |
| WD-07 | Recursos e componentes modernos | Ampliar o tratamento de dependências CSS, estilos inseridos durante a execução, fontes, imagens responsivas e Shadow DOM. Produzir representações visuais de canvas quando possível e indicar explicitamente o que não puder ser extraído ou preservado como conteúdo editável. |
| WD-08 | Validação da captura | Abrir a réplica com acesso externo bloqueado, verificar recursos ausentes e erros de execução e comparar screenshots com a origem no mesmo viewport e estado. Distinguir processo finalizado de captura efetivamente validada. |
| WD-09 | Múltiplas páginas | Permitir captura de páginas internas com escopo e limites definidos de domínio, quantidade, profundidade e duração. Preservar a navegação entre páginas baixadas, tratar duplicatas e manter a captura de uma única URL disponível. |
| WD-10 | Evidências e diagnóstico | Gerar `capture-report.json` com URLs de origem e finais, configuração de captura, páginas/frames/estados visitados, recursos encontrados/salvos/ausentes, falhas, transformações, limitações e resultados da validação offline. Expor um resumo compreensível na interface e no terminal. |

#### Ordem recomendada

1. **Base fiel:** WD-01 e WD-02.
2. **Mais conteúdo renderizado:** WD-03 e WD-04.
3. **Mais informação para o design system:** WD-05, WD-06 e WD-07.
4. **Comprovação de qualidade:** WD-08, consolidando WD-10.
5. **Expansão para páginas internas:** WD-09, reutilizando a captura e a validação anteriores.

O registro de evidências de WD-10 acompanha todas as etapas; não deve ser adiado até o fim. Todas as etapas pertencem à mesma feature, sem criar uma feature separada por item.

#### Critérios de implementação verificados

- [X] Os dez itens possuem implementação e evidências de validação vinculadas, ou limitações explicitamente aceitas na especificação; ausência de conteúdo não é apresentada como sucesso completo.
- [X] As capturas originais e existentes são preservadas; gerar tokens ou a versão offline não modifica os arquivos originais nem sobrescreve capturas anteriores.
- [X] Há verificações reproduzíveis para colisões de tokens, iframes dinâmicos, carregamento tardio, estados da interface, componentes modernos e navegação entre páginas.
- [X] A réplica é verificada com rede externa bloqueada e registra diferenças visuais, dependências remotas remanescentes e falhas, sem confundir existência de `index.html` com fidelidade comprovada.
- [X] Os resultados permanecem organizados em `sites/`, com origem, estados, screenshots, estilos extraídos e relatório rastreáveis pela interface e pelo terminal.
- [X] A spec define limites e critérios mensuráveis; não há amostra pública obrigatória. Evidências locais estão identificadas e testes em sites reais permanecem separados, para avaliação do usuário.

**Próximo passo:** `sdd-converge 001-website-downloader-captura-completa`. Suíte: 55/55; contratos: 5/5 com trava íntegra; E2E Chromium local aprovado. Aceite final continua com o usuário.



### 002-design-system-extracao-deterministica — Design system original a partir da captura

- **Registrada em:** 2026-12-06.
- **Status:** implementada; 45/45 tarefas, incluindo reformulação visual após avaliação do usuário. Verificações locais aprovadas; aceite final pendente.
- **Objetivo:** gerar localmente, sem depender de LLM ou rede externa, um catálogo com a identidade visual do site, tokens CSS/JSON e exemplos reutilizáveis HTML/CSS.
- **Entrada:** uma captura local selecionada, moderna ou legada; páginas, modos e estados disponíveis permanecem identificados.
- **Saída:** `design-system/original/<site>/`; catálogo `design-system.html`, tokens, exemplos, dependências locais e relatório.
- **Decisão explícita do usuário:** mesmo site sobrescreve; um único design system atual, sem versões numeradas. Substituir somente com nova saída útil pronta; falha preserva o resultado anterior. Capturas, originais e arquivos alheios ao design system não são sobrescritos.
- **Spec:** [spec.md](../.sdd/specs/002-design-system-extracao-deterministica/spec.md).
- **Plano:** [plan.md](../.sdd/specs/002-design-system-extracao-deterministica/plan.md), [tasks.md](../.sdd/specs/002-design-system-extracao-deterministica/tasks.md) e [handoff.md](../.sdd/specs/002-design-system-extracao-deterministica/handoff.md). Constitution preservada; contratos002 5/5 verdes e travas001/002 íntegras; suíte atual109/109, contratos5/5 e smoke E2E de geração aprovados. Fase 10: catálogo aproximado de Netflix/Prime Video/NeoReader e FIAP regenerada. [Evidências](../.sdd/specs/002-design-system-extracao-deterministica/verification.md).

| Item | Entrega |
| --- | --- |
| DS-01 | Catálogo visual com identidade extraída, fundamentos, hero e layouts reais quando disponíveis. |
| DS-02 | Tokens CSS/JSON coerentes, valores rastreáveis e distinção entre observação, declaração e inferência. |
| DS-03 | Exemplos HTML/CSS e estados lado a lado; não recriar a lógica JavaScript do site. |
| DS-04 | Suporte a capturas novas, antigas e parciais, sem acesso ao site externo e com limitações explícitas. |
| DS-05 | Geração independente por botão após download ou seleção de captura salva, com progresso e acesso posterior. |
| DS-06 | Relatório de entrada, contextos, itens, dependências, exclusões, lacunas e verificações. |
| DS-07 | Destino estável por site, sobrescrita segura, remoção de artefatos gerados obsoletos e preservação das fontes. |
| DS-08 | Verificação determinística, isolamento das amostras, portabilidade local, testes e aceite final do usuário. |

Todos os itens pertencem à mesma feature. A geração não ocorre automaticamente após o download. Não inclui redesenho, fusão entre capturas, frameworks de componentes ou migração em massa do acervo manual.

**Próximo passo sugerido:** `sdd-converge 002-design-system-extracao-deterministica`. Avaliação e aceite final continuam com o usuário.

### 004-captura-componentes-estados-motion — Captura para design systems com estados e animações

- **Registrada em:** 2026-12-10.
- **Status:** implementada; 66/66 tarefas em modo contínuo. Aceite final pendente do usuário; Constitution Check pré/pós-design preservado.
- **Pedido:** atuar no maior número possível dos itens do [relatório de oportunidades](../.docs/roadmap-2026-12-10.md), com foco em gerar design systems completos a partir das evidências locais.
- **Escopo:** O01–O10, em uma feature com entregas graduais: restauração; identidade e proveniência; gatilhos e sequências por interação; descoberta diversa; reutilização de recursos; prontidão/coleta incremental; validação regional e temporal; estrutura/responsividade; movimento avançado com limites; reprocessamento/complementação e capacidade controlada.
- **Decisão explícita:** catálogo com exemplos animados e controles, estados estáticos ao lado e evidências identificadas para efeitos incompatíveis. Geração continua manual, local e independente, sem scripts originais ou serviços externos.
- **Spec:** [spec.md](../.sdd/specs/004-captura-componentes-estados-motion/spec.md), com nove histórias, 73 requisitos funcionais, 20 critérios de sucesso e rastreabilidade às dez oportunidades.
- **Limites:** originais/acervos preservados; sem ampliação automática de limites, promessa de replay universal ou ganho percentual inventado. Paralelismo interno depende de decisão/medição no planejamento; não é condição para trocar a arquitetura. O09 exige os novos casos mínimos e fallback honesto, não suporte universal.
- **Plano e tarefas:** [plan.md](../.sdd/specs/004-captura-componentes-estados-motion/plan.md), [tasks.md](../.sdd/specs/004-captura-componentes-estados-motion/tasks.md) e [handoff.md](../.sdd/specs/004-captura-componentes-estados-motion/handoff.md); 12 fases com rastreabilidade dos 73FR/20SC, cinco contratos executáveis vermelhos travados, modelos/contratos/lógicas e quickstart.
- **Evidências do planejamento:** 134 testes existentes verdes em209,315s; locks001–004 íntegros; contratos004 falham por funcionalidade ausente, sem erro de import/sintaxe. Baseline nova imutável: mediana30,906s,2 páginas/4 modos/12 estados/12 recursos/12 documentos, motion off; não é ganho004. Probe local comprovou viabilidade de CSP isolada e animações SVG/pseudo. Fontes/specs antigas preservadas; stubs004 novos não integrados.
- **Entrega:** evidências versionadas de componentes/estados/estrutura, catálogo com controles autorais e estáticos, SVG/pseudo mínimos, validação regional/temporal e operações locais/complementação isoladas.
- **Verificação:** 178 testes e20 contratos verdes, quatro locks íntegros e E2Es Chromium locais; UI/API/CLI, ZIP/HTTP e fontes preservadas. Último benchmark equivalente:28,234s contra30,906s, redução local observada de8,65%, com variação e custo incremental documentados.
- **Relatório:** [verification.md](../.sdd/specs/004-captura-componentes-estados-motion/verification.md). Corpus integrado com qualidade parcial declarada; oito exemplos de motion verificados temporalmente, sem aceite humano automático.
- **Próximo passo:** revisão do usuário e, quando solicitado, `sdd-converge 004-captura-componentes-estados-motion`.

### 005-gerador-ds-limite-sem-llm — Gerador no limite sem LLM, com camada opcional

- **Registrada em:** 2026-12-10.
- **Pedido:** levar o gerador sem LLM ao limite, tendo `design-system/new/NeoReader` como referência de qualidade, e só depois acrescentar um toque opcional de LLM.
- **Escopo:** extração de um único site. Tema e tokens por uso real, componentes vivos por variante e estado, conjunto base derivado com selo, evidências em página separada e camada LLM reversível pelo agente em uso, sem chave de API.
- **Fora do escopo:** combinar sites, mudar a captura e regenerar o acervo em massa.
- **Aceite:** Verdant, Visual-Collaborat, Netflix Media e portfólio minimalista, avaliados pelo usuário.
- **Spec:** [spec.md](../.sdd/specs/005-gerador-ds-limite-sem-llm/spec.md), com 5 histórias, 52 requisitos e 16 critérios de sucesso.
- **Plano:** [plan.md](../.sdd/specs/005-gerador-ds-limite-sem-llm/plan.md), [tasks.md](../.sdd/specs/005-gerador-ds-limite-sem-llm/tasks.md) (66 tarefas, 8 fases) e [handoff.md](../.sdd/specs/005-gerador-ds-limite-sem-llm/handoff.md).
- **Execução (2026-12-11):** as oito fases foram implementadas. O usuário aceitou o limite sem LLM (T053) mantendo a limitação R-016 do portfólio (links e cards viram imagem por fidelidade). Verificação, medições e rastreabilidade: [verification.md](../.sdd/specs/005-gerador-ds-limite-sem-llm/verification.md). Aceite final do usuário pendente.
- **Próximo passo:** `sdd-converge 005-gerador-ds-limite-sem-llm`.

## Melhorias Ad-hoc

| Data | Área | Resumo |
| --- | --- | --- |
| 2026-12-07 | Composição de design systems | Comparação independente NeoStudy × NeoReader e revisão da skill: direção de arte, cobertura de variantes/estados, amostras comparáveis, documentação progressiva, layout demonstrável e avaliação visual separada de testes. Sincronização local/Claude/global e validação estrutural; HTMLs preservados. [Relatório](../.docs/avaliacao-gerador-design-system-2026-12-07.md). |
| 2026-12-13 | Ações dos sites e andamento | Abrir URL/site baixado, baixar novamente e gerar/recriar design system diretamente no item; spinner por operação com abertura dos logs, retomada após recarga e correspondência por ID para URLs repetidas. Mantidas confirmações e acervo.23 testes da área, seis travas e dois smokes Chromium locais verdes; revisão de leitura do acervo real em390/1440px e serviço5001 atualizado. [Evidências](../.sdd/specs/006-gestao-web-claude/verification.md). Aceite visual do usuário pendente. |
| 2026-12-13 | Testes críticos | 356 → 255 testes; 101 casos líquidos retirados/mesclados e nove módulos removidos. Fixtures sequenciais para dados sintéticos, referência imutável de motion por classe e runner com encerramento dos próprios workers, sem filtros/skips novos.30 contratos e seis travas preservados. `npm.cmd test`: 255 verdes, 0 skips, 1045,015 → 461,005 s incluindo limpeza, redução local de55,9%, exit0 e zero workers restantes. [Relatório](../.docs/testes-criticos-2026-12-13.md). |


## Bugs

| Slug | Título | Fase Atual | Veredito/Status | Próximo Passo | Última Atualização |
| --- | --- | --- | --- | --- | --- |
| website-downloader-sem-logs-progresso | Website downloader sem logs de progresso | Test | verified | Concluído | 2026-12-06 |
| design-system-fiap-catalogo-preto | Design system FIAP com catálogo preto | Test | verified | Concluído | 2026-12-06 |
| captura-verdant-falha-na-instncia-local | Captura Verdant falha na instância local | Test | verified | Concluído | 2026-12-07 |
| replay-motion-bloqueia-hover-transicoes-nativas | Replay de motion bloqueia hover e transições nativas | Test | verified (defeito genérico reproduzido no assessment) | Concluído | 2026-12-08 |
| fontes-corrompidas-na-captura-mime-textual | Fontes corrompidas na captura com MIME textual | Test | verified | Concluído | 2026-12-08 |
| captura-oculta-conteudo-revelado-por-rolagem | Captura oculta conteúdo revelado por rolagem | Test | verified | Concluído | 2026-12-08 |
| captura-serializa-carrossel-no-meio-fade | Captura serializa conteúdo rotativo no meio do fade | Test | verified | Concluído | 2026-12-08 |
