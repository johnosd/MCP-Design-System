# Dados incrementais — schema1 compatível

- CaptureOptions: `motion_mode=auto|off`, `motion_seconds=3`,
  `max_motion_frames=6`, `max_motion_bytes=16777216`. Valores efetivos limitados
  pelo saldo do job; bool não é aceito como número.
- PageSnapshot: `motion: tuple[dict,...]` e `motion_frames: tuple[dict,...]`, ambos
  vazios por padrão. Frame observado inclui frame_id, tempo, trigger e screenshot
  em bytes, persistidos antes da limpeza do adaptador.
- Job: `job_phase=queued|running|finished`, `queued_at`, `execution_started_at`,
  `queue_wait_seconds`, `execution_elapsed_seconds`; `started_at` legado permanece
  o instante de solicitação e `elapsed_seconds` inclui espera.
- Capacidade: capacity/running/waiting agregados, sem expor dados de outra captura.
- MotionObservation: id, frame_id, target local, kind, trigger, keyframes, timing,
  status e limitations. `status=replay_candidate|evidence_only` antes da validação;
  candidato não equivale a reprodução comprovada.
- `modes[mode].motion`: manifest_path, preview_path, frames e limitações; frame
  persistido contém path relativo, frame_id, time_ms e trigger. Manifesto contém
  observações normalizadas, configuração e resultado da validação quando houver.
- `performance`: etapas acumuladas e contadores por captura; não duplicar DOM ou
  logs completos no relatório a cada observação.
- Validação motion: reproduced/evidence_only/unverified/failed por observação,
  com motivo e referência de evidência. Separada do pixel diff estático e do aceite.

Persistir em `motion/<page>/<mode>/...`, paths confinados ao resultado. Os PNGs
não são HTML editável; o manifesto não inclui código/script original e usa JSON
estrito. Todo artefato acompanha o ZIP e mantém o vínculo com frame/gatilho.
