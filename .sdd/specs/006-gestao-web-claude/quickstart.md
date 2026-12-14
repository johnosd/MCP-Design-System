# Quickstart — verificação da 006

## Pré-requisitos

```powershell
cd "J:\MCP Design System"
uv sync --locked
uv run --locked python -m playwright install chromium
claude --version          # 2.1.248 ou mais novo (User Story 4)
claude auth status --text # logado
```

Não usar o acervo real para testar exclusão ou recaptura: os smokes usam raiz
temporária.

## Checagens automatizadas

```powershell
npm.cmd test
uv run --locked python .tools/check_contract_tests.py --slug 006-gestao-web-claude
uv run --locked python tests/smoke_web_management.py
uv run --locked python tests/smoke_download.py
uv run --locked python tests/smoke_design_system.py
uv run --locked python tests/smoke_component_capture.py
uv run --locked python tests/smoke_capture_motion.py
uv run --locked python tests/smoke_ui_clarity.py
uv run --locked python tests/benchmark_parallel.py
```

Lint, tipos e build: não existem no projeto (não aplicável).

## Cenário ponta a ponta (manual, no navegador)

1. `npm.cmd start`; abrir `http://127.0.0.1:5001`. Encerrar antes qualquer
   instância antiga na porta (o servidor recusa a segunda).
2. Aba Sites: colar uma URL e baixar sem abrir Configurações. Recarregar a página no
   meio: o andamento volta.
3. Ver a URL de origem; numa pasta antiga, abrir Ações e informar a URL. Usar a busca e Mostrar mais para encontrar itens além dos seis iniciais.
4. Em Ações, recapturar um site e conferir que a lista continua com um item. Excluir um site
   descartável e conferir a pasta.
5. Aba Design systems: abrir Gerar novo design system; gerar, abrir e usar Ações para regerar/excluir um descartável; abrir um
   catálogo antigo e o NeoReader (fontes e scripts).
6. Configurações: mudar um limite, reiniciar o servidor, conferir; restaurar padrões.
7. **Claude real (consome o plano):** em Ações, pedir a versão de um catálogo, ler o aviso,
   acompanhar, abrir ao lado do original, usar abas, diálogo e dropdown, ler
   `changes.md` e os avisos de contraste. Conferir em `live/index.md` que houve
   estados de interação. Cancelar uma segunda execução e conferir que a versão
   anterior permanece.
8. Conferir a área de atividade ao mudar de aba: início imediato, fila, execução,
   etapa e tempo, conclusão/limitações ou falha. Desconexão deve indicar reconexão,
   sem anunciar sucesso antes de consultar o resultado. Logs em Ver detalhes.

## Itens transversais antes do aceite

- Chromium instalado, porta 5001 livre e uma única instância.
- Captura: solução genérica, fixture local e riscos registrados (constitution VI).
- Evidências locais, Claude real e sites reais relatados separadamente.
- README e backlog coerentes. Aceite final é do usuário (SC-007).
