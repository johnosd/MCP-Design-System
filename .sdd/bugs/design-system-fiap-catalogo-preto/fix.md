# Bug Fix: Design system FIAP com catálogo preto

- **Status**: applied
- **Data**: 2026-12-06

## Changes
render.py agora valida legibilidade das cores da documentação. Mantém pares já legíveis; caso necessário seleciona texto observado no contexto, ou fallback neutro explícito. Registra presentation.catalog no relatório e nota no catálogo sem alterar tokens/exemplos.
@font-face é resolvido na base do asset original e embutido a partir de arquivo local por assinatura de fonte; caminhos não escapam do pacote, não há rede e arquivos ausentes continuam ausentes.

repair_catalog.py republicou o catálogo FIAP a partir do material já salvo, sob lock/publisher recuperável. Somente design-system.html, generation-report.json e manifesto mudaram; 1.194 arquivos conservaram hashes, incluindo os dois tokens e todos os exemplos. Fundo preto e texto branco encontrado na fonte: relação calculada 21.0. A qualidade partial e as lacunas existentes foram mantidas.

## Tests run during Fix
- uv run --locked python -m unittest discover -s tests -p test_ds_catalog.py -v: 4/4, incluindo Chromium HTTP/file:// com fonte TTF nomeada .bin.
- uv run --locked python -m unittest discover -s tests -p test_design_system_contract.py -v: 5/5.
- repair-result.json registra caminhos alterados/hashes e par cromático final.

## Deviations from Assessment
Nenhuma ampliação. O script de reparo teve duas correções locais durante a execução: safe_path(must_exist) valida arquivo, não pasta; e o CSS publicado usa background abreviado, que foi convertido para background-color ao recuperar o tema original. A republicação final usou o HTML anterior preservado como evidência.

## Risks and next step
Reabrir a FIAP real em Chromium file:// e HTTP local; rerrodar regressão da geração e travas. O catálogo corrigido não implica aceite humano, qualidade completa ou correção visual dos exemplos originais. Sem commit.
