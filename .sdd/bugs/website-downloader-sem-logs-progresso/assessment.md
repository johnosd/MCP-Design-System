# Bug Assessment: Website downloader sem logs de progresso

- **Veredito**: valid
- **Severidade**: medium
- **Data**: 2026-12-06
- **Origem**: relato do usuário: captura demora e logs não aparecem.

## Sintoma e evidências
A interface fica com spinner e painel vazio durante a captura. Esperado: etapas e tempo visíveis antes do término, com indicação honesta de ausência de atividade.

BrowserCaptureAdapter recebe self.log, mas não o utiliza. capture_site chama o callback somente após publicar o resultado. /stream entrega apenas comentários keepalive enquanto a fila está vazia; comentários não aparecem na interface. O fallback finish também libera o formulário pelo finally enquanto o status ainda é processing.

Observação somente leitura: servidor PID 75584 respondeu HTTP 200; a captura FIAP 791e2677-00a0-4f3f-8596-9522f690c1cc terminou às 16:04:37, salva em sites/fiap.com.br-both, status partial e stop_reason time_limit. Não foi travamento confirmado: o orçamento de 600 segundos foi consumido. Frames e estados repetem esperas de estabilidade; o relatório contém 81 readiness_limit. A correção não altera esses limites nem o conteúdo capturado.

## Proposed Remediation
Emitir etapas reais no pipeline, navegador e validação offline. Entregar imediatamente logs com tempo decorrido à interface e ao terminal. Expor etapa, tempo decorrido e tempo sem nova atividade em status/SSE; atualização de conexão não equivale a progresso do navegador. Preservar formulário bloqueado enquanto houver execução e recuperar logs via SSE reconectado.

## Files likely to change
- website_downloader/capture.py
- website_downloader/browser_capture.py
- website_downloader/validation.py
- website_downloader/service.py
- website_downloader/app.py
- website_downloader/templates/index.html
- tests/test_capture_progress.py (novo)
- tests/smoke_download.py (assertivas de progresso no E2E existente)

## Tests to add or update
Reprodução automatizada com adaptador bloqueado: mensagem emitida antes do retorno. Worker real controlado por eventos: status/SSE informam progresso durante processing e heartbeat não mente sobre atividade. Chromium local confirma log e tempo visíveis antes do resultado, recuperação de conexão e fim parcial; suíte completa e trava dos contratos existentes.

## Risks & Considerations
Preservar captura em andamento/acervo e protocolo done complete/error. Sem porcentagens inventadas nem declaração de navegador ativo apenas pelo heartbeat. Manter callbacks e contratos públicos compatíveis. Atualização exige reinício do servidor sem debug; não interromper execução ativa. Modelos bug-*-template.md referidos pela skill ausentes no repositório e nas skills globais pesquisadas; este relatório mantém os campos previstos pelo script de status.
