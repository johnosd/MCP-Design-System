# Bug Test: Design system FIAP com catálogo preto

- **Resultado**: verified
- **Data**: 2026-12-06

## Reproduction
Antes: Chromium file:// confirmou color e background rgb(0,0,0), com título presente e 83.569 caracteres invisíveis. before.png registra o problema.
Depois: arquivo FIAP real aberto em Chromium tanto file:// quanto HTTP5001, com requests limitados ao resultado local. Texto branco/fundo preto, contraste calculado 21.0, título visível e fontes Gotham HTF 400/700 carregadas. browser-result.json e after-file.png/after-http.png registram as verificações. Nenhuma solicitação externa foi realizada.

## Checks
- uv run --locked python -m unittest discover -s tests -p test_ds_catalog.py -v: 4/4 na fase Fix, incluindo E2E HTTP/file com fonte .bin.
- uv run --locked python -m unittest discover -s tests -p 'test_ds_*.py' -v: 37/37 em 36,905s na fase Test; log regression.log.
- uv run --locked python -m unittest discover -s tests -p test_design_system_contract.py -v: 5/5 na fase Fix.
- check-contract-tests.ps1 -Slug 001-website-downloader-captura-completa e -Slug 002-design-system-extracao-deterministica: ambas íntegras, 5/5 casos e SHA256.
- repair-result.json: somente catálogo, relatório e manifesto alterados; 1.194 arquivos preservados por hash. Tokens CSS/JSON e exemplos intactos; captura original não foi modificada.
- Runtime5001 recarregado após conferir ausência de filhos de captura e locks de geração ocupados. Endpoint do catálogo corrigido respondeu com texto branco e fontes embutidas. Gerações futuras usam o gerador corrigido.

## Scope and limitations
Sem novo download ou reextração da FIAP. A origem continua partial e os exemplos mantêm suas limitações; a correção não declara recuperação integral, qualidade complete nem aceite humano.
Suíte de captura completa não repetida: mudanças limitadas ao renderizador do catálogo, com regressão da geração, contratos e navegador real executados. Lint/tsc/build não aplicáveis.

## Recommendation
Fechar o bug. Reabrir o mesmo arquivo e atualizar a página; não é necessário gerar novamente.

- **Result**: verified
