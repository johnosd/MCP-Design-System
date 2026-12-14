# Gestão pela aplicação web — decisões de 12/12/2026

Fonte: entrevista em `.sdd/specs/006-gestao-web-claude/spec.md`.

- Excluir apaga de vez, sem lixeira. Recapturar substitui sempre que houver conteúdo útil, mesmo parcial; erro preserva. Exigiu a constitution 2.0.0.
- O app web aciona o Claude Code local (sem chave de API) para uma versão separada do design system, com evolução livre e acesso permitido ao site ao vivo. Muda a decisão das features 002/005 de o projeto não acionar LLM.
- O usuário quer saber a URL de origem de cada site; capturas antigas sem relatório precisam de preenchimento manual.
- Fato observado: a captura padrão é desktop com uma página, então paralelizar só páginas e modos não acelera o caso padrão; estados e verificações também precisam entrar.

## Planejamento da 006 (12/12/2026)

- Tempos reais nos relatórios: estados 62–105 s e reescrita offline 16–89 s dominam; a reescrita é CPU pura (BeautifulSoup), threads não ajudam.
- `claude -p --safe-mode --restricted --permission-mode dontAsk` (CLI 2.1.346) confina leitura e escrita ao `cwd` e usa o login do plano. Provado em pasta descartável. `--restricted` ignora o modelo do usuário; passar `--model`.
- `generation-report.json` chega a 145 MB e `/design-system-api/sites` o carrega inteiro; não reutilizar para listagens.
- Linha de base antes da 006: 295 testes em cerca de 13 min, travas 001–005 íntegras.
- Testes que trocam `web.threading.Thread` trocam o módulo `threading` global.
- Base de `tests/benchmark_parallel.py` em grau 1: A 75,5 s, B 19,4 s (dispersão < 2%).

## Execução da Fundação da 006 (12/12/2026)

- `busy.hold(root, keys, exclusive)` usa um arquivo por leitor e uma barreira `w.lock`. Os 15 testes de `tests/test_local_protection.py` incluem dois processos reais, morte de leitor/escritor e aquisição de várias chaves sem retenção parcial.
- `dirswap.swap(new, target, work=root/'.cache/library/swap')` só aceita staging sob `.cache/library/rc/` ou o `output` de um job do Claude. `recover(root)` ignora uma transação cujo processo ainda mantém a trava; queda entre publicar e gravar `committed` restaura o anterior. Cinco pontos de queda foram exercitados com `os._exit` em subprocessos.
- Manter `parallelism=1` até T045. Os padrões de settings vêm das dataclasses para não anunciar um motor paralelo antes de ele existir.
- Nos smokes, abrir Configurações antes de preencher opções e Sites antes de baixar. O botão pós-captura seleciona Design systems antes de iniciar a geração. A resposta de `/start-download` pode chegar antes da entrada do worker na fila: aguardar o estado de fila antes de conferir o contador.
- Uma execução do smoke de movimento sob carga concorrente não confirmou replay da primeira captura, embora a segunda confirmasse. Repetição isolada passou. Pendência R-012 da 006; não usar a repetição verde para alegar estabilidade.

## Acervos, interface e Claude implementados na 006 (12/12/2026)

- Listagens usam `library.read_header` (primeiros 8 KiB, cache por mtime/tamanho), não o endpoint antigo que carrega o generation-report inteiro. Origem manual em `sites/.library.json` também é reutilizada por `design_system.web.sources`/resolve; os arquivos de captura não são editados.
- Settings fora dos formulários são lidos por id. `settingsUI.flush()` persiste edições antes de baixar (request só URL) ou gerar. Ocultar o resultado anterior antes do await do save evita que observadores leiam o relatório da geração anterior.
- Smokes que alteram settings precisam de raiz temporária. `smoke_download.py` copia o pacote para que seus subprocessos CLI/restart também resolvam a raiz temporária; não salvar preferências de teste na raiz real.
- Claude 2.1.346 real, Haiku, fixture localhost: `.cache/verification-006/claude-real-a86034e1f0/result.json`. Versão válida em 242,782s, custo CLI informado US$ 0,05187953 (não cobrança confirmada), um aviso de contraste; live coletado com estados; segunda execução real cancelada após init preservou a versão. Original e captura conferidos por hashes. SC-007 continua humano.
- `tests/smoke_claude_real.py` é opt-in (`--run-real`), consome plano; não repetir automaticamente só por conveniência. Testes unitários/contrato usam fake CLI, com exceção da coleta e do runtime que usam Chromium local real.
- Motor de paralelismo: baseline fresco antes de alterar aquisição em `.cache/parallel-006/20261212T135601.json`: A 78,28s (75,47–79,09), B 19,44s (19,11–19,91), cobertura constante. Ainda é baseline, não ganho de desempenho.

## Gate C4 da 006 (12/12/2026)

- O contrato HTTP usa só a cadeia `/` → `/b`; replay local dos estados deixa pico HTTP1 mesmo com três estados/contextos ativos. Provado por teste adicional com conteúdo idêntico e zero estados falhos. Fixture adicional com filhos independentes `/b` e `/c` alcançou pico HTTP2, mantendo conteúdo e ordem.
- Não criar GETs artificiais para satisfazer o contador. Contrato e trava seguem intactos; emenda mínima proposta em `.sdd/specs/006-gestao-web-claude/contract-amendment-proposal.md`/`.patch`, aguardando aprovação explícita (skill 5b).
- 47/57 tasks concluídas. Aquisição atual ainda requer gate integrado; padrão permanece1. Última suíte antes das lanes: 340/341 verdes em885,741s, só C4 vermelho esperado. Não confundir esse resultado com validação final nem com medição de ganho.

## Conclusão técnica da US5 da 006 (12/12/2026)

- Usuário aprovou explicitamente a emenda C4 (“aprovado”); aplicada a segunda filha `/c` e max_pages3, mantendo todas as asserções. Somente SHA256 de C4 mudou na trava006; quatro arquivos/cinco casos preservados. A trava anterior foi arquivada no cache antes de recriar pelo verificador, que recusa sobrescrita mesmo com --write. Ver R-015 e proposta aprovada.
- Estado pós-benchmark: T039–T047/T058–T060 concluídas; grau padrão3, teto6 no processo, efetivo usado também pelo validador, reservas liberadas mesmo se limpar corpos falhar. Modos iniciais aguardam origem resolvida antes de abrir o mobile. Cookie/localStorage nas lanes; sessionStorage não clonado.
- Não contar requisições provocadas pela serialização como cobertura nova. A cópia com cloneNode no documento ativo carregava imagens repetidas e executava construtores customizados. Documento inerte/importNode elimina esses efeitos; teste Chromium protege DOM original, contador de requisições e construtores. Não deduplicar por URL: versões/contextos distintos permanecem.
- Benchmark final pareado `.cache/parallel-006/20261212T150650.json`: A80,45→46,30s (42,4%), B19,50→12,64s (35,2%), aquecimento+3 por grau, cobertura igual (A60/B18 recursos) e nenhuma falha de estado. Medições intermediárias reprovadas preservadas em R-017/R-018. Gate integrado/Polish e aceite humano ainda pendentes neste checkpoint.

## Gate técnico final da006 e revisão interativa pendente (12/12/2026)

- `npm.cmd test`:355/355 em964,265s; sync/Chromium aprovados. Cinco smokes finais aprovados, seis travas001–006 íntegras. Logs em `.cache/verification-006/final-gate.json` (falha inicial preservada) e `final-gate-resumed.json` (retomada aprovada). Não alegar que a primeira tentativa inteira passou.
- No smoke_download, esperar `Capturando página` antes de o prefetch terminar expirava com a captura ativa. Esperar início do navegador; aguardar os workers próprios antes de limpar os temporários. As lanes precisam emitir também progresso numerado de estados. Repetição isolada do smoke e13 testes de paralelismo passaram após esse ajuste. Não houve nova mudança em contratos.
- T052 continua desmarcada: Browser não conectou por bridge nativo indisponível/não confiável e CUA confirmou host indisponível/inventário vazio. QA automatizado adicional e revisão visual de screenshots em acervo descartável não equivalem à revisão interativa integral nem ao aceite humano. Status correto:59/60, Em Execução; não Implementada.
- QA extra em `.cache/verification-006/manual-review/automated-review.json`: NeoReader copiado abre com famílias carregadas,24 ícones, modal/toast e zero erros JS; original/Claude abrem,1440/390 sem overflow; três painéis mobile sem overflow. Cinco imagens do legado apontam para `../netflix/assets/` mas `design-system/new/netflix` já não existe; limitação de artefato preservada. Não alterar o catálogo real para esconder isso.
- Hashes do NeoReader real preservados; settings de teste fora da raiz real; `git diff --check` verde. Servidor descartável e fixture encerrados. Remover apenas o stop próprio antes de retomar o helper indicado na verification. Não repetir o Claude pago para uma revisão de UI. R-012 e SC-007 continuam pendentes.

## Revisão UI/UX por feedback explícito do usuário (12/12/2026)

- A interface anterior foi considerada ruim: muitos controles e andamento confuso. Refinamento Operate: somente Abrir/Ações por item; seis itens iniciais e busca/Mostrar mais; geração e informações técnicas recolhidas; `activity.js` central e transversal às abas com feedback imediato, fila/execução/resultado/reconexão. Não inventar percentual nem confundir travas com jobs.
- `_busy` era sondado simultaneamente por consultas de inventário e seus locks temporários produziam falsos ocupados. Teste concorrente falhou antes; lock de sondagem no processo corrigiu; leitor real continua detectado.15 testes da biblioteca verdes. O rótulo do item agora é Em uso; o processamento vem de `/api/operations`, com `job_phase` aditivo nos jobs.
- Menus devem fechar antes do callback, não no finally: o fechamento tardio corria com a reabertura após cancelar uma confirmação. Escape respeita o diálogo; retorno explícito ao resumo Ações, preservando foco também quando outra linha muda. Teste adicional encontrou o problema; UI e gestão real passaram depois em6,844/40,594s (`ui-focus-validation3.json`).
- Validação atual:40 testes da área, seis smokes Chromium e seis travas verdes;355/355 pertence ao gate anterior à revisão. `smoke_ui_clarity.py` tem inventário/estados simulados identificados, teclado, busca, início antes do HTTP responder, falha/reconexão e390/1440. Motion verificou três operações reais/uma na fila na nova área central. Falhas intermediárias preservadas nos logs, inclusive leitura de caminho agora recolhido corrigida abrindo o painel no smoke.
- A instância real5001 servia HTML antigo. Reiniciada após verificar processo/workspace/acervo e zero jobs ativos; `ui-local-restart.json` confirma nova UI e settings preservados. Serviço deixado ativo oculto. QA somente de leitura do acervo real em `live-ui-review/result.json`: três abas390/1440 sem overflow/erros JS, sem capturar/excluir/acionar Claude nele. Nenhuma nova chamada paga. Atualizar a aba do navegador para carregar a nova UI.
- T061–T063 concluídas;62/63 e Em Execução. T052 integral, R-012 e aceite humano continuam pendentes; não tratar aprovação dos testes como aceitação da nova estética. Brief em `.docs/ui-ux-006.md`; evidências completas na verification da006.
