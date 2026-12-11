# Handoff — feature 005

## Contexto

Repositório `J:\MCP Design System`, **sem Git**. Python 3.12, Flask, Playwright/Chromium e arquivos locais; nenhuma dependência nova. Backlog: Planejada, 0/66. Próximo comando: `/sdd-execute 005-gerador-ds-limite-sem-llm`.

Criados nesta etapa: documentos da feature, dois arquivos de teste travados e o stub `refine.py`. Nenhum código existente foi alterado.

## O que a feature entrega

- **US1 (P1):** tema, cores, tipografia e abertura do site, até 150 tokens por papel e evidências em outra página.
- **US2 (P1):** componentes em HTML/CSS vivo, sem variantes repetidas, com hover e foco extraídos das regras locais.
- **US3 (P2):** 13 famílias em todo site. O que falta é **derivado** com selo, ao contrário da regra "não inventar" da 002.
- **US4 (P2):** layout, ícones e movimento demonstrados.
- **US5 (P3):** LLM opcional pelo agente do usuário, reversível. Sem chave de API e sem chamada a provedor.

O NeoReader é referência de organização e acabamento; suas cores, fontes e textos **não** são copiados. Combinar sites está fora.

## Leitura obrigatória, em ordem

1. `spec.md`: escopo, decisões e o que muda em relação a 002/004.
2. `plan.md`: invariantes I-01 a I-13, riscos e testes existentes que mudarão.
3. `tasks.md`: 66 tarefas em 8 fases.
4. `data-model.md`: `ui`, tokens, modelo e camada.
5. `contracts/catalog.md`: marcação que os testes observam.
6. `logic/identity-and-tokens.md`, `logic/snapshot-and-variants.md`, `logic/derivation-and-quality.md`: regras e ordem.
7. `contracts/refine.md`: só na Phase 7.
8. `research.md`: provas e linha de base. `quickstart.md`: revisão.
9. `.planning/memory/constitution.md`.

## Testes de contrato

- `tests/test_ds_limit_contract.py`: 5 casos. `tests/ds_limit_fixtures.py`: apoio travado, 0 casos.
- Fases: us1 na 2; us2 e hosted na 3; us3 na 4; us5 na 7.
- Rodar: `uv run --locked python -m unittest discover -s tests -p test_ds_limit_contract.py -v` (cerca de 1 min).
- Trava: `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 005-gerador-ds-limite-sem-llm`.
- Esta feature pode quebrar os contratos **002** (`test_design_system_contract.py`) e **004** (`test_component_evidence_contract.py`). Rode ambos em toda fase.

## Stubs criados

`website_downloader/design_system/refine.py`: `KINDS`, `RefineResult` e quatro funções com `NotImplementedError`. Assinaturas definitivas; nada o importa além do contrato.

## Armadilhas já mapeadas

- **`ui` pode faltar:** 002/004 injetam `FixtureInspector`, só com `samples`. O catálogo ainda precisa conter o texto do hero e do CTA, e `tokens.json` as cores observadas em desktop e mobile.
- **`FIXED` não pode crescer:** o contrato 002 publica pacotes só com quatro arquivos.
- **Todo token precisa de `evidence_ids` válidos**, inclusive derivado, e de valor idêntico no CSS.
- **Tema errado vem da casca:** o primeiro contexto de Verdant e Visual-Collaborat é só o hospedeiro; o site está em `frame0001`.
- **Hover:** forçar alvo e ancestrais, com `transition` zerada antes de ler. Só no alvo perde regras de grupo.
- **Catálogo hoje roda com `script-src 'none'`**, fixado em `test_ds_web.py` e `test_ds_motion.py`. Mudar a expectativa para o hash, mantendo a checagem de catálogo antigo e adulterado.
- **`[data-motion-static]` precisa continuar no catálogo** (contrato 004).
- **HTML determinístico:** sem data, id de geração ou tempo. A camada LLM não toca `generation-report.json`.
- **Fotos do catálogo:** imagens são lazy-load; force o carregamento antes do screenshot, ou aparecem caixas vazias falsas.
- **Capturas do aceite só têm estado inicial** e não têm `components.v1`. Não recapture para resolver.
- **Nada de regra por site:** generalize e prove em fixture (constitution VI).
- **Acervo:** teste em pasta temporária ou `.cache/ds-limit/`. Gerar com a raiz do projeto sobrescreve Verdant e Visual-Collaborat.

## Pendências do Analyze

- **A1 (MEDIUM):** o tempo pode passar de 300 s em captura desktop + mobile (Netflix usa 138 s hoje). Fazer T007 antes de acrescentar etapas e medir por fase.
- **A2 (MEDIUM):** os limiares de fidelidade são hipóteses. Calibrar em T051 e registrar em R-004.
- **A3 (LOW):** a skill de composição também existe em `C:/Users/johns/.codex/skills/`, fora do projeto. T049 cobre só as cópias do repositório; pergunte ao usuário antes de sincronizar a global.

## Gate de pronto

- Contratos 001 a 005 verdes e cinco travas íntegras.
- `npm.cmd test`, `npm.cmd run test:download`, `smoke_design_system.py`, `smoke_component_capture.py` e `smoke_capture_motion.py`. Não há lint, tipos ou build.
- **T053 é parada obrigatória:** o usuário avalia as quatro capturas sem LLM antes da US5, mesmo em modo contínuo.
- README, backlog, `verification.md` e memória atualizados. Aparelho físico não é gate. Aceite final é do usuário.
