# Verificação — 006 gestão web, Claude e paralelismo

Observação e salvamento: 12/12/2026, America/Sao_Paulo. Checkout `J:\MCP Design System`. Execução local, sem deploy nem commit. Aceite humano pendente.

## Estado da entrega

Implementação técnica e revisão de UI/UX após feedback do usuário concluídas;62/63 tarefas. Validação da revisão:40 testes da área, seis smokes Chromium e seis travas aprovados. A suíte355/355 e o benchmark são do gate anterior à revisão de interface, não foram repetidos como se fossem novos. Revisão interativa integral T052 e aceite humano pendentes; status Em Execução. Branch `main`, HEAD de base `fd17bb5331bebea09de2f353fe95f86f635fb819`, com mudanças locais sem commit.

## Rastreabilidade

| Requisitos | Implementação / evidência |
| --- | --- |
| FR-001, FR-002, SC-002 | Três abas; URL-only; settings parciais validados e atômicos, corrupção preservada, reset. Contrato web C2, `test_local_protection.py`, `smoke_web_management.py`. |
| FR-003, SC-001 | UI para download, recaptura, reprocessar, complementar, gerar/regerar e exclusões. Reanexo após reload, resumo global e logs/histórico recolhidos. Cinco smokes Chromium locais. |
| FR-004/005 | Inventário legado/incompleto, URL solicitada/final e origem manual separada dos originais. `test_library.py`, C1. |
| FR-006/010/021, SC-004 | Confirmação, caminhos confinados, cascata opcional, rename/transação e recusa de symlinks. C1/C3 e testes de exclusão/rollback em raiz temporária. |
| FR-007, SC-003 | Recaptura em staging, swap com journal e recuperação de quedas; conteúdo útil assume o mesmo nome, erro preserva. C2, testes de cinco pontos de queda em processos reais. |
| FR-008/009/017 | Gerados, legados e compostos; vínculos; avisos de manual/extra_files; versão Claude current/outdated; publicação determinística preservada. C3, contratos 002/005, `test_library.py`. |
| FR-011/015/016 | CLI local disponível/autenticado, consentimento, uma execução por vez, deadline e cancelamento de árvore de processos. C5, `test_claude_design.py` e prova real abaixo. |
| FR-012 | Bundle limitado com proveniência; app coleta live com antes/depois e estados seguros, sem ferramenta de rede para Claude; indisponibilidade não bloqueia. Prova real e testes de bundle/live. |
| FR-013/014/020 | Saída separada validada, sem JavaScript do Claude; runtime autoral com hash exato e CSP sandbox; guarda Host/Origin/Fetch-Site; nenhum allow-same-origin. C5, `test_claude_runtime.py`, testes de origem/caminho. |
| FR-022 | Fundamentos/componentes/composição; Chromium offline 390/1440 sem overflow; contraste/famílias ausentes como avisos. Testes e geração real. |
| FR-018/019 | Lanes privadas, ordem determinística, contexto limitado, processos com fallback e spool bounded, validação concorrente. C4 e 13 testes de `test_capture_parallel.py`. |
| FR-023 | Travas compartilhadas/exclusivas por item entre processos web/CLI; bloqueio desde enqueue; recuperação por morte do processo. `test_local_protection.py`, `test_library.py`. |
| SC-005/006 | Benchmark final pareado aprovado: A: 42,4% e B: 35,2%, mesma cobertura; registro abaixo. |
| SC-007 | Parte estrutural validada; avaliação de que ficou melhor depende do usuário. |

## Claude real (separado dos fakes)

`uv run --locked python tests/smoke_claude_real.py --run-real --model haiku --cancel-check`

Evidência: `.cache/verification-006/claude-real-a86034e1f0/result.json`.
CLI 2.1.346, Haiku, fixture localhost, 242,782 segundos ponta a ponta.
`total_cost_usd` informado pelo CLI: US$ 0,05187953; não confirma cobrança do plano.
Live com estados, imagens antes/depois e índice preservado. Original/captura
conferidos por hashes; segunda execução real cancelada após init preservou a
versão. Runtime usado por pointer/teclado; nenhum erro JS. Um aviso de contraste,
publicável conforme FR-022. Não repetir esta chamada paga para rodar o gate local.

## Paralelismo

Baseline fresco anterior à alteração do motor:
`.cache/parallel-006/20261212T135601.json`, aquecimento + três rodadas grau 1.
A mediana 78,28s (75,47–79,09); B 19,44s (19,11–19,91), cobertura constante.
Não confundir esse baseline com redução de tempo.

C4 tinha apenas a cadeia `/` → `/b` e media GETs da origem. Replay local produz
concorrência de estados sem gerar GETs adicionais. Evidência adicional: grau 3 com
três estados/contextos ativos, zero estados falhos e conteúdo igual; dois filhos
independentes permitem pico HTTP2. Usuário aprovou adicionar `/c` e max_pages3,
mantendo todas as asserções. Teste e trava foram emendados, somente SHA256 de C4
alterado; demais arquivos/casos preservados. Ver `contract-amendment-proposal.md`
e R-014/R-015 do plano.

C4 aprovado três vezes seguidas: 50,191s, 57,198s e 56,141s.
Doze testes específicos aprovados em 56,004s, mais modos iniciais com paridade em 10,867s e serialização sem efeitos em 3,118s: igualdade de conteúdo, isolamento e
ordem, circuito de restauração, aliases/limites, prazo com resultados concluídos,
remoção de corpos, teto6, pool real/fallback, bytes derivados e dedupe de issues.

Benchmark final `.cache/parallel-006/20261212T150650.json`, mesma máquina,
aquecimento + três rodadas por grau, retorno0 e `failures: []`:

| Cenário | Grau 1 (mediana, faixa) | Grau 3 (mediana, faixa) | Redução | Cobertura em ambos |
| --- | --- | --- | --- | --- |
| A: 3 páginas/desktop+mobile | 80,45s (79,61–80,95) | 46,30s (46,12–47,28) | 42,4% (meta 40%) | 30 capturados, 0 falhos, 4 ignorados, 60 recursos |
| B: 1 página/8 estados | 19,50s (19,22–20,09) | 12,64s (12,56–12,84) | 35,2% (meta 20%) | 9 capturados, 0 falhos, 0 ignorados, 18 recursos |

Registros intermediários foram preservados: `20261212T144229.json` reprovou a
meta A (39,6%); `20261212T145015.json` reprovou cobertura B (18/19 registros).
Diagnóstico preservado provou 75 registros para 60 recursos únicos em A: 15 imagens
repetidas com mesmo hash/contexto. A serialização usava clone no documento ativo,
que também executava construtores customizados (teste: 6 em vez 1). Agora importa
os nós num documento inerte, sem novo request nem construtor, preservando o DOM
original. Não houve dedupe por URL nem afrouxamento do benchmark. Treze testes
afetados de browser/frames/Shadow DOM/CSSOM/fontes/canvas/componentes verdes. O
benchmark final repetiu ambos os graus com o pipeline corrigido; não reutiliza a
mediana antiga com efeitos colaterais. Aquecimento e rodadas finais tiveram a
mesma cobertura.

## Comandos do gate

```powershell
npm.cmd test
uv run --locked python .tools/check_contract_tests.py --slug 006-gestao-web-claude
uv run --locked python tests/smoke_web_management.py
uv run --locked python tests/smoke_download.py
uv run --locked python tests/smoke_design_system.py
uv run --locked python tests/smoke_component_capture.py
uv run --locked python tests/smoke_capture_motion.py
uv run --locked python tests/benchmark_parallel.py --degrees 1,3 --runs 3
```

Lint, tipos e build: não aplicáveis, não existem comandos equivalentes no projeto.
As seis travas são conferidas pelo verificador, não somente a da 006.

Primeiro gate serial: `uv sync --locked` e instalação/verificação do Chromium
aprovados; `npm.cmd test`: 355/355 em 964,265s; gestão web em 43,282s.
`smoke_download.py` interrompeu aos 42,875s ao esperar `Capturando página`
antes da conclusão do prefetch paralelo. A captura seguia ativa; a limpeza
prematura tentou remover seu lock e produziu WinError 32/EPIPE secundários.
T052 corrigiu a espera para o início real do navegador e aguarda os workers
do próprio processo antes da limpeza. As lanes também voltaram a emitir o
progresso numerado de cada estado. Repetição isolada retornou 0 e verificou
ambos os modos, estados, ZIP, relatórios persistentes e reinício real do serviço:
`.cache/verification-006/smoke-download-e10c1ac73ec34728a1e8da9ee4b434ac`.
O log original `final-smoke_download.log` foi preservado, sem sobrescrita;
repetição em `final-smoke_download-rerun1.log`. Gate retomado em
`final-gate-resumed.json`, com regressão estreita de paralelismo após o ajuste
de log, três smokes restantes e seis travas, executados serialmente. A retomada
terminou com status `passed`:13/13 em70,087s; design system101,547s;
componentes81,938s; motion27,234s; seis travas íntegras. O smoke de motion
registrou avisos de logging no encerramento; seus checks de fila, isolamento,
overlap, ZIP, persistência e controles offline passaram. Isso não fecha R-012.
`git diff --check` retornou0; `app-settings.json` continua ausente na raiz real.

## Revisão visual e impedimento da revisão interativa

Browser tentou conectar e falhou por bridge nativo indisponível/não confiável.
O controle alternativo CUA retornou `The browser access host is unavailable`;
inventário de apps/browsers vazio. Nenhuma aba interativa foi criada. Não houve
rejeição de aprovação automática nem pedido de alteração de configuração global.

QA adicional automatizado com Chromium usou uma instância do app na porta5001,
com raiz exclusiva `.cache/verification-006/manual-review`, cópias do legado,
NeoReader e do resultado Claude já pago. Resultado `automated-review.json`:
catálogos abrem; famílias Inter/JetBrains Mono/Playfair Display carregadas,
24 ícones, modal/toast funcionais, zero erros JS no NeoReader; três painéis
mobile sem overflow e Claude em1440/390 sem overflow. Screenshots
`library-desktop.png`, `claude-mobile.png` e `settings-390.png` foram inspecionadas
visualmente pelo agente; isso não é revisão interativa nem aceite humano.

Cinco URLs de imagens do NeoReader apontam para `../netflix/assets/`; a pasta
vizinha `design-system/new/netflix` já não existe no acervo fornecido. Requests
dessas referências falharam na cópia e ficam registrados, sem alegar catálogo
legado autocontido. Fontes/ícones desse legado dependem de Google Fonts/unpkg.
Hashes dos17 arquivos reais do NeoReader iguais antes/depois; nenhuma correção
ou alteração do catálogo legado foi feita.

T052 permanece desmarcada até executar a revisão interativa integral do
quickstart. Servidor de revisão e fixture foram encerrados. Para retomar a
instância descartável desta execução, remover somente o arquivo próprio
`.cache/verification-006/manual-review/stop` e rodar
`uv run --locked python .cache/verification-006/serve_manual_006.py`.
Não usar exclusão/recaptura do acervo real como substituto dessa verificação.

## Revisão de UI/UX pedida pelo usuário

O usuário considerou a interface ruim, com controles demais e andamento confuso.
Esse feedback não é aceite da versão anterior. Brief em `.docs/ui-ux-006.md`;
T061–T063 registram a revisão dentro da006.

- Cada item apresenta Abrir/Ações; demais operações no menu, com nomes legíveis,
  busca e seis itens iniciais. Mostrar mais mantém todo o acervo acessível.
- Formulário de geração e informações técnicas recolhidos. Resultados deixam
  disponível a próxima ação, sem exibir todos os arquivos/logs de uma vez.
- `activity.js` reúne início imediato, fila, execução, etapa/tempo e desfecho nas
  três abas. Não inventa percentual; perda de conexão não vira sucesso. Estados
  terminais não retrocedem para processing por uma resposta antiga.
- `job_phase` é aditivo no resumo: fila real da captura versus execução. Em uso
  num item indica trava, separada do estado da operação. Sondagens simultâneas
  do mesmo processo podiam disputar seu próprio lock: teste concorrente falhou
  antes,15 testes da biblioteca passaram após serializá-las. Leitor real segue
  detectado; travas web/CLI não foram removidas.
- Menus fecham ao escolher ação; Escape respeita o diálogo, cancela sem apagar
  e retorna foco ao resumo Ações. Atualização de outro item preserva o foco.

Validação proporcional desta revisão:15 testes de biblioteca,15 proteção local,
5 web DS,3 contratos web,1 C5 e1 API Claude, total40; cinco smokes existentes
mais `tests/smoke_ui_clarity.py`, todos verdes. A UI usa inventário/estados de
fixture explicitamente simulados; os outros smokes cobrem os pipelines reais
locais. Smoke de motion confirmou a área central com três operações reais e
uma na fila. Nenhuma nova execução paga do Claude/benchmark.

Logs de tentativas foram preservados: o primeiro smoke de gestão falhou após
recarga enquanto arquivos estavam em edição; startup novo com arquivos estáveis
passou. O smoke de download lia texto de um painel agora recolhido: passou a
abrir os detalhes antes de ler o caminho, preservando as asserções de arquivos
e confinamento. O novo caso Escape encontrou perda de foco e corrida no
fechamento tardio do menu; fechamento foi movido para o início da ação e retorno
de foco explicitado. Dois smokes repetidos após a última correção:
`ui-focus-validation3.json`, UI6,844s e gestão40,594s, ambos aprovados.

Gate retomado `ui-feedback-gate-rerun2.json`: download68,172s; DS97,531s;
componentes75,703s; motion24,266s; UI7,234s; seis travas íntegras. A suíte355/355
anterior continua histórica; não é apresentada como execução após a revisão.
Imagens finais em `.cache/verification-006/ui-clarity-2d648f7c60/` e na última
rodada `ui-final-focus3-smoke_ui_clarity.log`. Foram inspecionadas imagens de
Sites/Design systems, processamento e menu mobile, além da instância real abaixo.

A instância real5001 ainda servia HTML antigo. O restart conferiu processo,
CSS do workspace, acervo e zero operações ativas antes de encerrar a instância.
Novo servidor iniciado oculto; `ui-local-restart.json` confirma HTML novo servido
e hash das configurações preservado. QA somente de leitura em
`live-ui-review/result.json` confirmou seis combinações aba/largura390/1440 sem
overflow ou erros JS, usando o acervo local real. Não capturou, excluiu ou acionou
Claude nesse acervo. Isso não substitui o cenário manual integral T052 nem o
aceite visual do usuário. Serviço local deixado disponível em127.0.0.1:5001.

## Limitações e aceite (mantidas)

### Revisão de interface de13/12/2026

Pedido explícito: ações diretas em cada site baixado e spinner clicável para acompanhar captura e geração. Abrir URL, abrir site baixado, baixar novamente e gerar/recriar design system ficam visíveis; há atalho para abrir o catálogo existente. Mais reúne ações avançadas. Gerar/recriar mantém a lista aberta e substitui o mesmo catálogo conforme a política existente. As confirmações anteriores foram mantidas.

O indicador usa source_item_id/site_id nos resumos e marcadores das operações, evitando associação incorreta entre capturas da mesma URL. Há feedback antes da resposta HTTP, fila distinta da execução e restauração da ação após falha/conclusão. O clique abre e identifica os logs correspondentes; recarga retoma a geração sem navegar automaticamente para os detalhes. Eventos e respostas de outra sessão não atualizam os logs selecionados.

Evidências da revisão:

- `.cache/verification-006/ui-clarity-e210740a16/result.json`: Chromium real com inventário/estados simulados identificados; quatro ações diretas, teclado/foco, URL repetida, spinner por operação, fila/falha/reconexão, resposta HTTP pendente e390/1440px. Passou.
- `.cache/verification-006/smoke-management-950fb08a81/result.json`: captura, recaptura e duas gerações reais em raiz temporária; spinner abre os logs, recarga durante recriação, mesmo catálogo substituído com generation_id diferente, exclusões confirmadas, ZIP e settings. Passou.
-23 testes da área verdes:8 de API/contratos web e15 da biblioteca. Seis travas de contratos verificadas sem alteração nesta revisão. Sintaxe dos três scripts JS verificada.
- `.cache/ui-sites-live-restart.json`: instância5001 reiniciada após verificar processo/workspace e zero jobs ativos; inventário/tamanhos e hash dos settings preservados.
- `.cache/verification-006/site-actions-live/result.json`: revisão somente de leitura do acervo real, três abas em390/1440px sem overflow nem erro JS. Screenshots desktop/mobile inspecionados. Nenhuma captura/exclusão/geração no acervo real e nenhuma chamada paga nesta revisão.

Tentativas intermediárias ficaram nos logs ui-sites-*. O teste encontrou resultado anterior aparecendo durante o preparo de uma recriação: os resultados/logs agora são limpos antes de carregar a origem. Os testes foram corrigidos para comparar o nome legível do alvo e aguardar a nova geração. Aceite visual permanece com o usuário.

Depois da interface, o usuário pediu a limpeza dos testes críticos e redução de
pelo menos50% do tempo. A rotina `npm.cmd test` passou com255 casos, zero skips e
30 contratos preservados em461,005s incluindo encerramento, contra1045,015s/356
casos antes: redução local de55,9%. Dez workers próprios foram encerrados e não
restou nenhum. Runner sem filtros; descoberta normal do unittest. Escopo removido,
fixtures, medições, tentativas descartadas e limites da comparação estão no
[relatório específico](../../../.docs/testes-criticos-2026-12-13.md). Essa redução
não é alegação de cobertura idêntica:101 casos redundantes/secundários foram
retirados ou mesclados. As seis travas mantiveram os hashes atuais.

- Fixtures localhost/Chromium não comprovam comportamento de todo site público,
  dispositivos físicos, leitor de tela ou todos os modelos/versões futuras do CLI.
- Cookies/localStorage são clonados nas lanes; sessionStorage e mutações de estados
  anteriores não são clonados. Grau 1 permite comparação. Mais concorrência pode
  aumentar carga, acionar rate limits ou alterar timing (R-008/R-009).
- O teto6 de aquisição é compartilhado no processo, não entre processos CLI
  independentes. A fila web continua com capacidade de duas operações.
- R-012: um smoke de motion sob carga concorrente não confirmou replay da primeira
  captura; repetição isolada passou. Resultado isolado não elimina essa ocorrência.
- Avisos de teardown do event loop/corrotina em contratos existentes foram vistos
  também no baseline. Asserções e resultado de comando são registrados separadamente.
- Saída útil parcial pode substituir a anterior numa recaptura confirmada; exclusão
  é definitiva. Sem desfazer depois de uma ação confirmada.
- Nenhuma exclusão/recaptura no acervo real, nem settings de teste na raiz real.
  Dados de teste temporários; logs/evidências no cache da própria execução.
- Não foi concedido aceite humano. A avaliação final de qualidade, especialmente
  “ficou melhor” em SC-007, permanece com o usuário.
