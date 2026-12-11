# Bug Fix: Website downloader sem logs de progresso

- **Status**: applied
- **Data**: 2026-12-06

## Changes
Mensagens reais no pipeline (início, página/modo, gravação, transformação, análise, validação, resultado e destino), navegador (navegação, recursos iniciais, frames, screenshots, estilos e estados) e validador offline por contexto. Callback compartilhado preservado; web encaminha mensagens com tempo decorrido para SSE e terminal com flush.

Status e eventos progress expõem tempo decorrido, etapa e tempo desde a última mensagem. Heartbeat não modifica atividade. Interface informa ausência de nova atividade após 30 segundos, mantém formulário ocupado durante fallback de status e permite reconexão do EventSource. Sem porcentagem ou promessa de que o navegador está avançando.

## Tests added or updated
tests/test_capture_progress.py: reprodução antes do patch falhou nos três casos; após patch 3/3 passam. Inclui captura controlada por eventos antes do término e heartbeat periódico com relógio controlado.
tests/smoke_download.py: logs e tempo antes do resultado, formulário bloqueado no fallback durante captura Chromium real, logs de estados/transformação/validação e botão liberado apenas ao terminar.

## Local checks
npm.cmd test: 58/58 aprovados, incluindo contratos.
check-contract-tests.ps1: 5/5 casos, 2 arquivos, SHA256 íntegros.
Teste específico de progresso repetido após aperfeiçoar a assertiva de heartbeat: 3/3 aprovados.
E2E local em execução; resultado final será registrado na fase Test.

## Deviations from Assessment
Nenhuma expansão de escopo. Modelos citados pela skill ausentes; mantidos os campos exigidos pelo script de status. Captura FIAP e acervo preservados. Reinício local para carregar o patch será feito somente após confirmar ausência de captura ativa; não altera limites, estados ou política de parcial.

## Next step
Fase Test: conferir E2E Chromium local, verificar servidor com o código corrigido e fechar o diagnóstico. Não houve commit.
