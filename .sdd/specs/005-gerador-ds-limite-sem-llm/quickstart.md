# Quickstart — feature 005

## Pré-requisitos

`uv sync --locked` e Chromium do Playwright instalados. Porta 5001 só para a conferência pela interface; os testes não a usam. Os quatro originais ficam em `sites/` e não são alterados.

## Automático

```powershell
uv run --locked python -m unittest discover -s tests -p test_ds_limit_contract.py -v
npm.cmd test
uv run --locked python tests/smoke_design_system.py
uv run --locked python tests/smoke_component_capture.py
```

Travas: rode `check-contract-tests.ps1 -Slug <slug>` para as features 001 a 005. Lint, tipos e build não existem neste projeto.

## Revisão sem LLM (portão antes da US5)

1. `uv run --locked python tests/review_ds_limit.py` gera as quatro capturas em `.cache/ds-limit/review/` e monta a folha de comparação com o NeoReader e a linha de base. O acervo não muda.
2. Em cada catálogo, em 1440 e 390: tema e destaque iguais ao site; abertura sem textos sobrepostos; nenhuma amostra vazia ou ilegível; variantes sem repetição; selos corretos.
3. Só com teclado: abas, modal, dropdown, accordion, aviso e seletor de derivados.
4. Com menos movimento ativo: nenhum loop.
5. Copie uma pasta para outro local e abra `design-system.html` direto do disco.
6. Em Verdant e Visual-Collaborat, confirme que nada da casca de hospedagem aparece.
7. O usuário registra o aceite ou os ajustes. **A US5 não começa antes disso.**

## Camada LLM

1. Exporte, leia o aviso e confira que `request.json` não tem dados digitados, caminhos ou parâmetros de URL.
2. Use a skill `design-system-refine`, aplique e confira selos "LLM".
3. Desligue um tipo, depois remova a camada e compare os hashes com os anteriores.
4. Gere de novo com uma camada existente: ela aparece como desatualizada e não é aplicada.

Uso com LLM real é prova separada dos testes, que empregam respostas gravadas.
