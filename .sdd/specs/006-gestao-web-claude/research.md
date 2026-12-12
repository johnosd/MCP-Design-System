# Research — 006 Gestão completa pela aplicação web

## R-001 — Isolamento do Claude Code acionado pelo app

**Decisão:** executar o `claude` local em modo não interativo com
`--safe-mode --restricted --strict-mcp-config --no-session-persistence
--permission-mode dontAsk`, `--tools` e `--allowedTools` iguais a
`Read,Write,Edit,Glob,Grep`, `--output-format stream-json --verbose`, prompt por
stdin e `cwd` igual à pasta do job em `.cache/claude-design/<id>/`. Nada é passado
por `--add-dir`: as referências são **cópias** dentro da pasta do job.

**Evidência (2026-12-12, CLI 2.1.346, Windows):** prova em pasta descartável com
modelo haiku. `init` listou só `Edit, Glob, Grep, Read, Write` e nenhum MCP;
leitura e escrita dentro da pasta funcionaram; leitura e escrita em `../outside`
foram recusadas com `permission_denied` (“is outside …”); o login claude.ai foi
usado; `total_cost_usd` 0,0018; 6,4 s. `claude auth status --json` informa
`loggedIn`. Documentação consultada por Context7 (`/websites/code_claude`, CLI
reference): `--restricted` exige CLI ≥ 2.1.248, remove WebFetch e ferramentas que
executam código, confina as ferramentas de arquivo às pastas de trabalho, ignora
settings de usuário/projeto e recusa `bypassPermissions`.

**Consequências:**

- `--restricted` ignora o modelo configurado pelo usuário. O app lê só a chave
  `model` de `~/.claude/settings.json` e passa `--model` quando as configurações do
  app não definem um.
- `ANTHROPIC_API_KEY` e `ANTHROPIC_AUTH_TOKEN` saem do ambiente do processo filho,
  para o uso ficar no plano, como o usuário pediu (sem chave de API).
- `shutil.which('claude')` pode achar um `.cmd` (instalação npm), que passa pelo
  `cmd.exe`: o nome de modelo é validado por `^[A-Za-z0-9._\[\]-]{1,80}$`.

**Alternativas rejeitadas:** `--dangerously-skip-permissions`/`bypassPermissions`
(sem fronteira); `--permission-mode acceptEdits` sem `--restricted` (lê o disco
inteiro); `--bare` (não lê o login OAuth, exigiria chave de API); Agent SDK
(dependência nova para o mesmo processo).

## R-002 — Consulta ao site original

**Decisão:** o **app** coleta a referência ao vivo reusando o motor de captura
(`BrowserCaptureAdapter`: estado inicial desktop e mobile, mais antes/depois das
interações seguras), em contexto novo, prazo de 90 s, e a entrega como arquivo ao
Claude. O Claude não recebe nenhuma ferramenta de rede. O usuário aceitou “comparar
visual e interações”; é o app que as executa.

**Justificativa:** a captura pode conter dados pessoais (há um perfil do LinkedIn
no acervo) e a página é texto não confiável; uma ferramenta de rede no mesmo
processo permitiria exfiltração por instrução injetada. Além disso, WebFetch
devolve texto, e o que importa para um design system é o visual. Atende FR-012 e
US4/AC3.

**Alternativa rejeitada:** `WebFetch(domain:…)` em `--tools`.

## R-003 — Onde está o tempo da captura

Medido nos relatórios do acervo (`performance.stages_seconds`):

| Captura | Total | Estados | Transformação offline | Prontidão + hidratação | Validação |
| --- | --- | --- | --- | --- | --- |
| ai-portfolio (desktop+mobile) | 229 s | 67 s | 89 s | 40 s | 20 s |
| verdant (desktop, 1 página) | ~108 s | 62 s | 16 s | 28 s | 4 s |
| visual-collaborat (desktop, 1 página) | ~163 s | 105 s | 25 s | 34 s | 4 s |

**Decisão:** quatro frentes, nesta ordem de ganho: (1) estados em paralelo, cada um
em contexto próprio; (2) páginas e modos em paralelo; (3) reescrita offline em
`ProcessPoolExecutor` (CPU pura com BeautifulSoup; threads não ajudam); (4)
contextos da validação offline em paralelo. Detalhes em
[logic/parallel-capture.md](logic/parallel-capture.md).

**Alternativa rejeitada:** vários adaptadores em threads (um Chromium por tarefa):
mais memória, caches de recursos duplicados e estados do mesmo documento
continuariam sequenciais.

### Linha de base das fixtures (2026-12-12, grau 1, motor atual)

`tests/benchmark_parallel.py --degrees 1 --runs 3`, 300 ms de atraso por resposta,
um aquecimento e três rodadas, padrões do app (motion automático). Bruto em
`.cache/parallel-006/20261212T124154.json`.

| Cenário | Mediana | Faixa | Estados capturados | Maiores etapas (s) |
| --- | --- | --- | --- | --- |
| A: 3 páginas, desktop+mobile | 75,5 s | 74,8–75,9 | 30 | estados 41,8; validação 21,4; prontidão 20,0; screenshots 10,9 |
| B: 1 página, 8 estados | 19,4 s | 19,3–19,5 | 9 | estados 10,7; prontidão 6,5; validação 5,1 |

(Etapas inclusivas se sobrepõem.) Estimativa de teto com grau 3, supondo divisão
perfeita das partes paralelizáveis: A perto de 26 s (65%), B perto de 9 s (54%). As
metas de 40% e 20% deixam margem, mas isso é estimativa, não medição. A fixture tem
pouca reescrita offline; sites reais têm mais.

## R-004 — Proteção das ações locais

**Decisão:** validar `Host` de loopback em toda requisição e, nos métodos que
alteram estado, `Origin` e `Sec-Fetch-Site`. Sem token.

**Justificativa:** navegadores sempre enviam `Origin` em POST/DELETE cruzados
(`null` em origem opaca) e a checagem de `Host` cobre DNS rebinding. Um token
quebraria os testes travados das features 001–005 e clientes locais, que não
enviam cabeçalhos extras. Um processo local malicioso está fora do modelo de
ameaça (já teria acesso ao disco).

## R-005 — Servir capturas e catálogos antigos

**Decisão:** rota `/library-files/…` com `Content-Security-Policy: sandbox` sem
`allow-same-origin`. Capturas e versões do Claude sem script; catálogos antigos e
compostos com `sandbox allow-scripts allow-popups` (dependem de JS próprio).
Fontes recebem `Access-Control-Allow-Origin: null`, porque origem opaca pede CORS.

**Limite conhecido:** script em sandbox perde `localStorage`; um catálogo antigo que
dependa disso perde a preferência, não o conteúdo.

**Alternativa rejeitada:** segunda porta só para arquivos (mais infraestrutura).
