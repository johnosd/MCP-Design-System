# Handoff — 006 Gestão completa pela aplicação web

## Contexto

`J:\MCP Design System`, branch `main`. Python 3.12 + Flask + Playwright/Chromium,
dados em arquivos, interface em HTML/JS puro. Próximo comando:
`/sdd-execute 006-gestao-web-claude`. Backlog: **Planejada**. Há 102 arquivos
removidos sem commit em `.agents/` e `.claude/.agents/`, anteriores a esta feature:
não restaurar nem incluir em commit sem pedir. A constitution mudou para **2.0.0**
(apagar/substituir só por ação explícita).

## O que a feature entrega

- US1 (P1): listar sites com URL de origem, excluir **de vez**, recapturar
  **substituindo mesmo quando a nova é parcial**.
- US2 (P1): design systems gerados, antigos e compostos; gerar, regerar, excluir.
- US3 (P1): abas Sites, Design systems, Configurações; baixar só com a URL.
- US4 (P2): versão do design system pelo Claude Code local, **separada** do
  original, evolução livre.
- US5 (P2): captura paralela (padrão 3; 1 = como hoje).

## Leitura obrigatória, em ordem

1. `spec.md` — requisitos e respostas do usuário.
2. `plan.md` — DI-01..12, riscos R-001..011, estrutura e contratos.
3. `tasks.md` — T001..T054 em 7 fases (a ordem dos IDs não segue a das fases).
4. `research.md` — prova do isolamento do Claude e tempos medidos.
5. `data-model.md` — caminhos, ids, formatos, vínculo DS → captura.
6. `contracts/web-api.md` — rotas, formatos, status e CSPs.
7. `logic/replace-and-delete.md`, `logic/parallel-capture.md`,
   `logic/claude-design.md` — algoritmos e armadilhas.
8. `quickstart.md`; `.planning/memory/constitution.md`.

## Testes de contrato

| Arquivo travado | Casos | Fase |
| --- | --- | --- |
| `tests/test_web_management_contract.py` | 3 | 2 (dois) e 3 (um) |
| `tests/test_claude_design_contract.py` | 1 | 5 |
| `tests/test_parallel_capture_contract.py` | 1 | 6 |
| `tests/web_management_fixtures.py` | 0 (apoio) | — |

```powershell
uv run --locked python -m unittest discover -s tests -p "test_web_management_contract.py" -v
uv run --locked python -m unittest discover -s tests -p "test_claude_design_contract.py" -v
uv run --locked python -m unittest discover -s tests -p "test_parallel_capture_contract.py" -v
uv run --locked python .tools/check_contract_tests.py --slug 006-gestao-web-claude
```

Travas de outras features que esta pode quebrar: 001, 003 e 004 (motor de captura,
fases 2 e 6) e 002 e 005 (design system, fase 3).

## Stubs criados

- `website_downloader/web_management.py` — blueprint **já registrado** em `app.py`;
  toda rota responde 501.
- `website_downloader/settings.py`, `library.py` — assinaturas com
  `NotImplementedError`.
- `website_downloader/claude_design/__init__.py` — `generate_claude_version`.
- `tests/benchmark_parallel.py` — já escrito e funcional; não é contrato. Base em
  grau 1: A 75,5 s (meta ≤ 45,3), B 19,4 s (meta ≤ 15,5).
- `website_downloader/capture.py` — `CaptureOptions.parallelism` com padrão **1**
  (provisório: T045 muda para 3, só depois de o paralelismo funcionar).

## Armadilhas já mapeadas

- A casca em abas (T023, T029) é da **Fase 1**: o contrato de configurações da
  Fase 2 confere o DOM de `/`.
- Não alterar `design_system/catalog_runtime.js`: o hash libera os catálogos já
  publicados. A versão do Claude usa `claude_design/runtime.js`.
- Travas são arquivos (um por leitor, porque `msvcrt` não tem trava
  compartilhada); liberar em `finally`.
- `/` precisa continuar contendo `id="captureForm"`, `id="dsForm"`,
  `id="savedPath"`, o texto `/status/` e “Exportar ZIP” (`test_ds_web`,
  `test_downloader`), mesmo com o JS movido para `static/`.
- Recaptura e rotas devem resolver colaboradores por
  `service.capture_with_options` e ler `app.PROJECT_ROOT` a cada requisição: os
  testes trocam ambos por patch.
- Testes trocam `web.threading.Thread` (é o módulo `threading` global): não criar
  threads auxiliares dentro do caminho síncrono de captura/recaptura, nem usar
  `run_in_executor` ali.
- `generate_claude_version` não pode depender de `cli.run` real: usar só a
  superfície `executable/status/run`; o comando leva `--tools` e `--allowedTools`
  como **um** argumento separado por vírgulas; prompt por stdin.
- `generation-report.json` tem até 145 MB: não usar `/design-system-api/sites` nem
  `json.load` para listar; ler o começo do arquivo.
- `capture_with_options` grava diagnóstico em `sites_dir.parent/.cache`: com staging
  da recaptura, passar `cache_dir` (T006).
- Paralelismo: criar `_body_dir` antes de `copy.copy(self)`; `_ready_cache` por
  fork; o circuito de restauração é aplicado na integração, em ordem.
- Windows: `os.replace` falha com antivírus (usar `retrying_replace`);
  `write_text` grava CRLF (usar `newline="\n"` onde há hash).
- Servidor antigo na porta 5001 mascara mudanças: conferir a instância; não matar
  processo que você não iniciou sem pedir.
- Não testar exclusão, recaptura ou geração sobre o acervo real.

## Pendências do Analyze

Nenhuma aberta. A-01 a A-07 foram resolvidas em 2026-12-12 (ver “Sessão 2026-12-12
— resolução do Analyze” na spec). Seguem como limites conhecidos, não pendências:
o ganho medido pode ficar abaixo das metas (R-010) e o juízo de “ficou melhor” é do
usuário (SC-007).

## Gate de pronto

Os 5 contratos verdes; travas 001–006 íntegras; `npm.cmd test`; smokes
(`smoke_web_management`, `smoke_download`, `smoke_design_system`,
`smoke_component_capture`, `smoke_capture_motion`); `benchmark_parallel.py`
registrado; uma execução real do Claude registrada à parte; `quickstart.md`;
README, backlog e `verification.md`. Sem lint/tipos/build. Não há hardware real; o
aceite final é do usuário.
