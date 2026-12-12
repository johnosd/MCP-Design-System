# Implementation Plan: Gestão completa pela aplicação web

## Summary

Transformar a interface local numa área de administração com três abas (Sites,
Design systems, Configurações): listar, excluir e recapturar sites; gerar, regerar e
excluir design systems; pedir ao Claude Code local uma versão melhorada, confinada e
validada; e paralelizar o trabalho dentro de uma captura. Tudo sobre a stack atual,
em arquivos, sem dependência nova. Fases em ordem de prioridade: fundação, US1, US2,
US3, US4, US5.

## Technical Context

- **Linguagem:** Python ≥ 3.12; JavaScript, HTML e CSS sem framework nem build.
- **Dependências:** Flask 3.1.2, Playwright 1.57.0, BeautifulSoup 4, tinycss2,
  Pillow, requests. Nenhuma nova. Externo opcional: Claude Code ≥ 2.1.248
  (instalado: 2.1.346, login claude.ai, plano pro).
- **Storage:** arquivos (ver [data-model.md](data-model.md)). Sem banco.
- **Testes:** `unittest` (`npm.cmd test`), smokes com Chromium real em servidores
  locais, contratos travados por `.tools/check_contract_tests.py`. Sem lint, tipos
  ou build no projeto.
- **Plataforma:** Windows 11, uso local, `127.0.0.1:5001`, uma instância.
- **Performance:** SC-005 ≥ 40% (multipágina, desktop+mobile; base 75,5 s) e
  SC-006 ≥ 20% (página única com estados; base 19,4 s) sobre o grau 1 na mesma
  máquina (research R-003).
- **Escala:** acervo atual ~750 MB em 8 capturas e 17 design systems;
  `generation-report.json` até 145 MB; `capture-report.json` até 22 MB.
- **Constraints:** contratos 001–005 intactos; `app.py` recebe `PROJECT_ROOT` por
  patch nos testes; a página `/` precisa manter `id="captureForm"`, `id="dsForm"`,
  `id="savedPath"`, o texto `/status/` e “Exportar ZIP” (testes existentes).
- **ADRs:** `.sdd/adr/` não existe. A decisão anterior de não acionar LLM (features
  002/005) é alterada pela spec 006 a pedido do usuário.

## Decisões Invariantes

- **DI-01** Exclusão é definitiva; sem lixeira nem desfazer. A pasta sai por rename
  atômico para `.cache` e é apagada em seguida; a sobra só é removida, nunca
  restaurada.
- **DI-02** Recapturar captura fora de `sites/` e troca com journal. Substitui
  quando `output_dir` existe (completa ou parcial). Erro, cancelamento ou queda
  preservam. O nome da pasta se mantém.
- **DI-03** Id de site = `sha256(pasta)[:24]`; id de design system
  `g-`/`l-`/`c-`. Nunca montar caminho com texto do cliente.
- **DI-04** Arquivos de uma captura nunca são editados. Dados do usuário ficam em
  `sites/.library.json`.
- **DI-05** `app-settings.json` na raiz. `POST /start-download` completa campos
  ausentes com `settings.capture`; sem o arquivo, o comportamento é o atual.
- **DI-06** Proteção por `Host` de loopback e `Origin`/`Sec-Fetch-Site`, sem token.
- **DI-07** Captura e catálogos de terceiros só são servidos com CSP `sandbox` sem
  `allow-same-origin`.
- **DI-08** `CaptureOptions.parallelism` 1–6, padrão 3; 1 é o caminho sequencial de
  hoje. Seleção de estados e orçamento de motion são decididos antes de despachar;
  integração na ordem original.
- **DI-09** Claude: `--safe-mode --restricted --permission-mode dontAsk`, só
  `Read,Write,Edit,Glob,Grep`, `cwd` na pasta do job, entradas copiadas, sem chave de
  API, uma geração por vez. Nunca relaxar para “fazer funcionar”.
- **DI-10** A referência ao vivo é coletada pelo app, **incluindo as interações
  seguras** que o motor de captura já executa (antes e depois de cada uma); o Claude
  não tem rede.
- **DI-11** O Claude não escreve JavaScript nem usa URL externa. Abas, diálogo,
  dropdown e aviso funcionam por um runtime autoral que o app injeta depois de
  validar, liberado por hash. Publicação em `design-system/claude/<ds_id>/` só depois
  de validar.
- **DI-12** Travas por item em arquivo, válidas entre o servidor e o CLI.

## Constitution Check

Constitution 2.0.0.

| Princípio | Pré-Design | Pós-Design | Evidência |
| --- | --- | --- | --- |
| I. Escopo e decisões explícitos | OK | OK | Decisões da spec viram DI-01..12; escolhas novas em R-001..R-011 |
| II. Preservação de dados e originais | OK (emenda 2.0.0) | OK | Apagar/substituir só por ação do item; DI-02 e journal; versão do Claude separada; confirmação ao sobrescrever catálogo manual (R-007) |
| III. Separação de responsabilidades | OK | OK | `busy`, `dirswap`, `settings`, `library`, `claude_design` sem Flask; blueprint só traduz HTTP; UI e CLI usam o mesmo pipeline |
| IV. Qualidade verificável e limites honestos | OK | OK | 5 contratos, smoke novo, benchmark com metas, Claude real separado dos testes com fake |
| V. Simplicidade e reutilização | OK | OK com justificativa | Sem dependência nem banco; reusa `retrying_replace`, `safe_path`, SSE e `_enqueue`; complexidade em Complexity Tracking |
| VI. Evolução geral da captura | OK | OK | Paralelismo genérico, fixtures locais, sem regra por site; riscos R-008..R-010 |

## Project Structure

```
website_downloader/
  app.py                  # registra o blueprint, guarda, settings no start-download, release por job
  web_management.py       # NOVO (stub): rotas /api/*, /library-files/*
  web_guard.py            # NOVO: Host/Origin
  busy.py                 # NOVO: travas por item, em arquivo (servidor e CLI)
  dirswap.py              # NOVO: troca de pasta com journal
  settings.py             # NOVO (stub): carregar/validar/salvar
  library.py              # NOVO (stub): sites e design systems
  operations_log.py       # NOVO: marcadores e lista de operações
  claude_design/          # NOVO (stub em __init__.py): cli, bundle, live, validate, jobs, prompt.md, runtime.js
  capture.py              # parallelism, cache_dir, lote de páginas/modos, transform em processos
  browser_capture.py      # forks por job, lanes de estado, _open_page
  offline.py              # worker de reescrita
  validation.py           # contextos em paralelo
  service.py              # repassa cache_dir
  __main__.py             # --parallelism; trava compartilhada em reprocess/complement
  design_system/web.py, jobs.py   # settings, travas, replaces_manual, on_finish
  templates/index.html, design_system_panel.html
  static/  design-system.js, capture-operations.js, tabs.js, library.js, settings.js, app.css (NOVOS os quatro últimos)
tests/
  test_web_management_contract.py, test_claude_design_contract.py,
  test_parallel_capture_contract.py, web_management_fixtures.py   # travados
  smoke_web_management.py, benchmark_parallel.py                  # NOVOS
.gitignore                # app-settings.json, design-system/claude/
```

Estrutura: projeto único, pacote `website_downloader/`; sem separação
backend/frontend.

## Complexity Tracking

| Violação | Por que é necessária | Alternativa mais simples rejeitada porque |
| --- | --- | --- |
| Lanes de estado com contexto próprio e integração ordenada | Estados são a maior fatia do tempo (R-003 do research) e o caso padrão é uma página só | Paralelizar só páginas/modos não acelera a captura padrão |
| `ProcessPoolExecutor` na reescrita offline | 89 de 229 s numa captura real, CPU pura | Threads não ganham com o GIL |
| Journal de troca de pasta | Recaptura substitui; queda no meio não pode perder a anterior | Apagar e publicar em sequência perde dados numa queda |
| Processo externo `claude` | Pedido explícito; usa o plano, sem chave | API exigiria chave e dependência (recusada na spec) |

## Estratégia de Testes

Prioridade: unitário → contrato/integração → E2E → manual.

```powershell
npm.cmd test
uv run --locked python -m unittest discover -s tests -p "test_web_management_contract.py" -v
uv run --locked python -m unittest discover -s tests -p "test_claude_design_contract.py" -v
uv run --locked python -m unittest discover -s tests -p "test_parallel_capture_contract.py" -v
uv run --locked python .tools/check_contract_tests.py --slug 006-gestao-web-claude
```

(`-m unittest tests.<módulo>` não acha os apoios; usar `discover -p`.)

### Contratos (5/5, travados)

| Teste | Origem | Vermelho esperado no planejamento |
| --- | --- | --- |
| `test_sites_are_listed_with_origin_and_only_the_chosen_one_is_deleted` | US1/AC1-3, FR-004/005/006/020/021, publicação interrompida | `501 != 200` em `GET /api/library/sites` |
| `test_saved_settings_drive_download_and_recapture_replaces_only_with_useful_content` | US3/AC1-2, FR-001/002/007, SC-002, US1/AC5, Const. II | lista de abas vazia em `GET /` |
| `test_every_kind_of_design_system_is_listed_and_only_the_chosen_one_is_deleted` | US2/AC1,3-5, FR-008/010/014/017 | `501 != 200` em `GET /api/library/design-systems` |
| `test_claude_runs_confined_and_only_valid_output_replaces_the_version` | US4/AC3-7, FR-011..014/016, DI-11, SC-007 (parte estrutural) | `NotImplementedError` em `generate_claude_version` |
| `test_parallel_capture_overlaps_work_and_keeps_the_same_content` | US5/AC1-4, FR-018/019, Const. VI | `1 not greater than or equal to 2 : parallel capture did not overlap any document load` |

O adaptador conta casos e recusa skips; a trava cobre também
`web_management_fixtures.py` (0 casos).

**Fora do contrato:** logs recolhidos e reanexo após recarregar (US3/AC3) —
`smoke_web_management.py`; consentimento, cancelamento real e o Claude verdadeiro —
quickstart; ganho de tempo — `tests/benchmark_parallel.py`, porque tempo não é
critério determinístico de unittest.

A trava foi regravada em 2026-12-12, antes de qualquer task de execução, para
incorporar as resoluções do Analyze.

## Estado Atual

Status:

## Riscos e Decisões

- **R-001** (Decisão) Claude isolado por `--restricted`; provado nesta máquina
  (research R-001). Uma versão futura do CLI pode mudar flags: `status()` confere a
  versão e o contrato fixa o comando.
- **R-002** (Decisão) Referência ao vivo coletada pelo app, sem rede para o Claude.
  Ele vê antes e depois das interações seguras que o app executa; não escolhe
  interações por conta própria nem preenche formulários.
- **R-003** (Decisão) Interações da versão do Claude limitadas às do runtime autoral
  (abas, diálogo, dropdown, aviso) mais HTML/CSS nativo. Componente que peça outro
  comportamento fica estático.
- **R-004** (Risco) Conteúdo da captura vai ao Claude (inclusive dados pessoais, ex.
  LinkedIn): consentimento antes do primeiro envio; injeção por página não alcança
  disco nem rede.
- **R-005** (Risco) Servidor encerrado à força pode deixar o `claude` rodando até o
  prazo: `atexit` + prazo; ele só escreve na pasta do job.
- **R-006** (Risco) Recaptura parcial ruim substitui uma boa (escolha do usuário):
  confirmação avisa; sem recuperação.
- **R-007** (Risco) Gerar sobre pasta antiga com nome de domínio sobrescreve
  `design-system.html` manual: `replaces_manual` + confirmação.
- **R-008** (Risco) Lanes partem de `storage_state` (cookies e localStorage), não de
  `sessionStorage` nem de mutações feitas por estados anteriores. Site que dependa
  disso pode divergir do grau 1.
- **R-009** (Risco) Mais carga simultânea na origem (limite de taxa, bloqueio) e na
  máquina (`readiness_limit` por CPU). Grau configurável; 1 volta ao atual.
- **R-010** (Risco) Metas de 40%/20% com base medida, mas o ganho ainda é
  estimativa; se não forem atingidas, reportar os números sem afrouxar cobertura.
- **R-011** (Decisão) Sem token na guarda local, para não quebrar contratos
  travados; processo local malicioso fora do modelo de ameaça.

## Execution Notes

## Arquivos Principais

## Cuidados para Retomada
