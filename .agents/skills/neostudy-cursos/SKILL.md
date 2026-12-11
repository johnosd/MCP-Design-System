---
name: neostudy-cursos
description: Inicia ou retoma projetos de curso no NeoStudy, pesquisa programas de referência e preserva seus conteúdos programáticos com proveniência. Use para pesquisar cursos existentes e obter suas ementas; pesquisa de vagas e criação do currículo novo ficam fora deste fluxo.
---

# Cursos de referência

Trabalhe a partir da raiz do NeoStudy. Leia [o contrato de entradas e comandos](../../../.sdd/specs/001-pesquisa-cursos-referencia/contracts/core.md) ao montar JSON; consulte [o modelo](../../../.sdd/specs/001-pesquisa-cursos-referencia/data-model.md) para estados e cobertura. Núcleo em lib/cursos; CLI em scripts/cursos.cjs. Node.js >=22, sem instalação npm na raiz.

## Projeto e pesquisa

- Para um projeto novo, execute `node scripts/cursos.cjs create --root . --name 'nome do curso'`. Apresente o GUID e a pasta retornados. Para continuar, use `resume --root . --id GUID`. Não selecione pelo nome nem migre dados legados.
- Pesquise programas do mundo todo em qualquer idioma com as ferramentas de busca/navegação disponíveis. Registre consultas reais e consulte as páginas das instituições. Se faltarem ferramentas, declare a limitação e use somente fontes fornecidas, sem dizer que houve pesquisa externa.
- Liste resultados em português: nome, instituição/provedor, link, idioma, data, relação direta/adjacente com o tema e justificativas de relevância/reputação. Não invente credenciais ou consenso de reputação. Sinal insuficiente deve ser declarado como tal.
- Ordene por relação temática e força das evidências disponíveis. Não atribua superioridade reputacional quando a comparação não for sustentada. Marque prioritized com justificativa derivável de relevance e reputation.explanation.
- Salve a entrada estruturada em um arquivo de trabalho identificado e registre com `node scripts/cursos.cjs search --root . --id GUID --input pesquisa.json`. O campo markdown do retorno apresenta a lista em português.
- A seleção explícita do usuário prevalece. Sem seleção específica, prossiga com a lista priorizada apresentada. Para todas, passe todos os IDs; seleção vazia significa nenhuma.

## Coleta e limites

Coleta de arquivos/capturas e importação manual seguem o contrato acima. Preserve originais e suas URLs; traduções e resumos são derivados. E-mail, cadastro ou login geram pendência com link para download pelo usuário. Não submeta dados pessoais nem compre acesso. Ao concluir, exponha materiais preservados, cobertura conhecida e pendências; sucesso local não comprova acesso externo real.

## Obter materiais e relatar

Use `collect --root . --id GUID --input aquisicoes.json`: associe cada referenceId a mode=http (URL pública) ou mode=capture (arquivo local e metadata). A ausência de referenceIds usa a lista priorizada; um array vazio não coleta nada. Limites padrão HTTP: 60 s, cinco redirecionamentos e 100 MiB; o comando não trunca arquivos para caber.

Para páginas dinâmicas, navegue com uma ferramenta disponível e siga as instruções dela. Abra abas do programa, expanda seções e examine links de syllabus/brochure. Exporte HTML/DOM completo para arquivo: registre captureMode=rendered_dom, a URL e a data. Isso preserva o DOM entregue, não os bytes originais da resposta HTTP. Saída textual truncada de uma ferramenta não constitui arquivo original. Sem exportação integral, declare a limitação e registre a pendência.

Ao obter uma página/arquivo, confira módulos inicial e final, partes vinculadas e a natureza da publicação. Uma página de marketing com tópicos resumidos continua parcial. assessment registra reason, checkedParts, missingParts, isSummary e completeness; não declare integral apenas porque o download terminou. Se gerar texto/Markdown extraído, registre derivedFrom com o ID do original; ele não o substitui.

Download entregue pelo usuário usa `import-manual --root . --id GUID --reference REF --file ARQUIVO --source-url URL --assessment avaliacao.json`. Só declare verified=true após conferir origem e conteúdo. A entrega não verificada mantém pendências; novas versões conservam as anteriores.

Finalize com `report --root . --id GUID --format markdown`. Informe os materiais, origens, cobertura, fontes não selecionadas e ações pendentes. Códigos da CLI: 0 sucesso operacional, 2 coleta/importação com lacunas, 1 erro de entrada/persistência. Relatório gerado com sucesso retorna 0 mesmo se complete=false. Resultados locais/simulados devem ser diferenciados de acesso externo real.

Se a página contém currículo público e uma brochure exige cadastro, preserve o conteúdo público e mantenha a brochure como pendência separada. Um formulário de newsletter ou login auxiliar não comprova que a ementa esteja bloqueada. Reavalie o acesso com base na fonte efetivamente obtida; a cobertura ainda pode ser parcial.

## Critério obrigatório de conteúdo programático

Use [o contrato curricular](../../../.sdd/specs/002-coleta-curricular-confiavel/contracts/curriculum.md) ao coletar ementas. collect salva arquivos; sua conclusão não prova conteúdo útil.

1. Execute curriculum --root . --id GUID --reference REF --input configuracao.json para fontes públicas, ou forneça ao núcleo um acquirePage equivalente com capturas completas e proveniência. O adaptador de navegador usa Playwright configurado explicitamente.
2. Examine links no corpo principal: trilha, Saiba mais, ementa, syllabus, componentes e PDFs. Permita somente hosts oficiais verificados; não confunda menu, recomendação ou bônus com componente obrigatório.
3. Confira módulos e tópicos, incluindo primeira/última seção e todas as partes esperadas. O adaptador preserva painéis separados quando um acordeão fecha os anteriores. Layout não suportado e limites atingidos exigem diagnóstico e próxima ação.
4. Gere curriculum-report e apresente o Markdown curricular, as fontes e lacunas. verified exige evidência por item, enumeração das seções e total conhecido de componentes. Não complete o que não encontrou.
5. Material legado sem avaliação deve ser apresentado como not_evaluated. Não reutilize classificação de arquivo integral para atestar ementa. Não confunda número de arquivos, palavras ou nomes de cursos no menu com utilidade.

Quando o adaptador não consegue extrair um PDF ou imagem, conserve o original e registre revisão/extração/OCR pendente. É possível usar ferramentas públicas de leitura e um adaptador de captura com evidências; nunca invente tópicos ou use só o título Ementa como prova.

Cadastros, bloqueios e downloads restritos seguem a pendência manual já definida. Consultas públicas de leitura usadas pelo site podem ser necessárias; o perfil LearnWorlds restringe POST ao catálogo com schema validado, sem campos pessoais. Qualquer outro formulário continua bloqueado.
