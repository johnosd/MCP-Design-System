# Bug Assessment: Design system FIAP com catálogo preto

- **Veredito**: valid
- **Severidade**: high
- **Data**: 2026-12-06
- **Origem**: screenshot do usuário e abertura local de design-system/original/fiap.com.br/design-system.html.

## Sintoma e evidências
Chromium reproduziu o problema: body com background e color iguais a rgb(0, 0, 0), apesar de 83.569 caracteres de texto presentes. before.png registra a reprodução em file://. O gerador aplica ao catálogo o color do body da fonte, embora os textos reais usem estilos descendentes. A cópia do par do body não garante legibilidade da documentação.

Também há @font-face no catálogo com URLs relativas sem ds-assets/: regras foram copiadas de HTML/CSS dentro de ds-assets para a raiz sem rebase. Fontes locais de extensão .bin não foram embutidas no catálogo. Isso é verificável no HTML e afeta o mesmo caminho de apresentação.

## Proposed Remediation
Selecionar par legível para a documentação: preservar fundo e texto da fonte quando compatíveis; caso contrário usar uma cor de texto observada no mesmo contexto que contraste com o fundo. Na ausência, usar fallback neutro explícito somente na documentação. Registrar a decisão no relatório, preservando tokens e exemplos originais.
Resolver e embutir somente arquivos locais referidos por @font-face, com paths confinados e MIME identificado por assinatura; não acessar o site.
Reparar o catálogo publicado a partir de tokens/relatório/assets já salvos, sob lock e publisher existente, sem refazer captura/inspeção nem alterar os exemplos.

## Files likely to change
- website_downloader/design_system/render.py
- tests/test_ds_catalog.py (novo)
- .sdd/bugs/design-system-fiap-catalogo-preto/repair_catalog.py (script local reproduzível da correção)
- design-system/original/fiap.com.br/design-system.html, generation-report.json e .design-system-manifest.json (republicação dos mesmos artefatos; demais hashes preservados)
- .sdd/bugs/design-system-fiap-catalogo-preto/ (registros/evidências)
- .planning/backlog.md e .planning/memory/design-system-extraction.md (status/nota verificada)

## Tests to add or update
Regressão sintética black-on-black com texto descendente branco; par já legível preservado; fallback neutro quando não houver alternativa. Chromium real com fonte TTF renomeada .bin, catálogo gerado HTTP/file:// e scripts externos bloqueados. Reabrir o catálogo FIAP real em file:// e HTTP local; confirmar cores diferentes/legíveis, título visível, fonte local carregada e zero requests externos bem-sucedidos.
Contratos002 e travas001/002 preservados. Comparar hashes de todos os artefatos publicados, permitindo mudanças apenas nos três arquivos citados.

## Risks & Considerations
Não mascarar limitações dos exemplos nem alterar os tokens/cores da fonte. A alteração cromática é da documentação e deve ser identificada. Fonte ausente continua ausente. O resultado existente tem 62 contextos, 200 componentes e qualidade partial; a correção não declara extração completa.
Usar raízes autorizadas e publicação recuperável. Não reiniciar servidor durante geração/captura ativa.
Templates bug-*-template.md ausentes; campos seguem os relatórios existentes e o script de status.
