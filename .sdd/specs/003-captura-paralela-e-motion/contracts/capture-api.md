# Superfície HTTP/CLI incremental

## POST /start-download

Campos existentes permanecem. Opcionais novos: motion_mode, motion_seconds,
max_motion_frames, max_motion_bytes, com tipos/limites definidos no plan.
Inválidos retornam 400 antes de iniciar/aguardar worker. Resposta mantém
session_id/capture_id/options; pode incluir capacidade agregada.

## GET /status/<session_id> e /stream/<session_id>

Preservar status processing/complete/error e eventos progress/done. Adicionar
job_phase, queue_wait_seconds, execution_elapsed_seconds e capacidade agregada.
Enquanto aguarda: status processing, job_phase queued e mensagem explícita; não
apresentar limite da captura como já consumido. Heartbeat continua não sendo
atividade de aquisição. Nenhum log de outra sessão é retornado.

## Relatório e artefatos

Relatório acrescenta performance e motion com paths relativos. Download de
artefatos permanece attachment/sandbox pela rota existente. Não habilitar HTML
capturado na origem Flask. ZIP inclui manifesto, sequência e runtime autoral.
Reabertura interativa usa arquivos locais/servidor isolado, como no fluxo atual.

## CLI

Adicionar --motion-mode auto|off, --motion-seconds, --max-motion-frames,
--max-motion-bytes. Defaults e validação compartilhados com CaptureOptions.
CLI independente não participa da fila de outro processo web; documentar isso.
