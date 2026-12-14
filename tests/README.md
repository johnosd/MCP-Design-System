# Testes críticos

`npm.cmd test` executa os255 testes restantes por descoberta normal do unittest,
usando `scripts/run_tests.py`. Não há lista oculta, filtro de nomes ou nova marcação
de skip. A seleção cobre preservação de arquivos, publicação/recuperação,
fronteiras de caminhos e scripts, limites, concorrência, API/CLI e os contratos
de captura e geração. Os testes puros de regras importantes continuam baratos.

O runner tem guarda de entrada para não executar a suíte nos workers do Windows.
Após os testes, coleta objetos e encerra somente seus próprios workers restantes.
O tempo total inclui essa limpeza; resultado e tempos ficam em
`.cache/tests/critical-last.json`. Não afeta o servidor local nem outros processos.

Após mudanças na interface, execute os dois fluxos de navegador:

```powershell
uv run --locked python tests/smoke_ui_clarity.py
uv run --locked python tests/smoke_web_management.py
```

Para mudanças no motor, execute o E2E correspondente:

```powershell
uv run --locked python tests/smoke_download.py
uv run --locked python tests/smoke_design_system.py
```

Os scripts de motion, componentes e benchmarks são diagnósticos específicos
dessas áreas. Não é necessário repetir todos em uma alteração de interface.
`smoke_claude_real.py` usa um provedor real e só deve ser executado com autorização
específica; os testes normais de Claude usam processo/adaptador simulado.

Os arquivos de contratos e seus helpers permanecem protegidos pelas seis travas
em `.sdd/specs/*/contract-tests.lock`. Não altere as travas para acomodar falhas.

`generation_unit_helpers.isolate_catalog_measurements` é usado somente por
testes unitários de limites, extração, publicação e API que já injetam
`FixtureInspector`/`FixtureValidator`. Não comprova qualidade visual. Os contratos
travados, os testes de qualidade/runtime e os E2Es continuam usando Chromium.

Fixtures sintéticas de entrada do gerador são preparadas sequencialmente por
`capture_fixture_helpers`; paralelismo real permanece nos testes específicos e
contratos. Os testes de motion geram uma referência completa uma vez e usam
cópias independentes; o hash da referência é conferido ao final da classe.

A limpeza de13/12/2026 removeu repetições e verificações visuais secundárias.
As verificações regionais de uma captura foram incorporadas ao teste real de
evidência dessa mesma captura. O fixture de frames/rolagem está separado em
`browser_capture_fixtures.py`, sem depender de um módulo de testes removido.

Medição e justificativa: [relatório da limpeza](../.docs/testes-criticos-2026-12-13.md).
