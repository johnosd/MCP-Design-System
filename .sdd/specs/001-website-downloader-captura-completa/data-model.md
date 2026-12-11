# Data model — 001-website-downloader-captura-completa

## Public boundary

website_downloader/capture.py contém os stubs públicos: CaptureOptions, DocumentSnapshot, ResourceSnapshot, PageSnapshot, CaptureAdapter, CaptureResult e capture_site. Os testes travados fixam os campos que utilizam. Extensões devem preservar esses nomes/assinaturas e adicionar campos com defaults compatíveis; não alterar os contratos.

- CaptureOptions: url; mode desktop/mobile/both (desktop); device_name; include_internal false; max_pages 5; max_depth 1; timeout_seconds 600; max_states 20 por página/modo. Tipos estritos: bool não é inteiro válido para limites; números devem ser finitos e positivos (depth admite zero).
- DocumentSnapshot: document_id, url, base_url, raw_body, rendered_html, parent_id, source_kind network/srcdoc. IDs só são usados em caminhos depois de validação; preservar o valor de identificação no relatório.
- ResourceSnapshot: url, body opcional, content_type, status_code, error. Cada versão de corpo da mesma URL é uma observação diferente; não sobrescrever entre estados. T023 acrescenta body_path opcional com default None para o adaptador real referenciar corpos grandes já gravados; body em bytes continua compatível com o contrato. O arquivo deve pertencer ao temporário do adaptador e permanecer disponível até a persistência, sem exigir todos os corpos em memória.
- PageSnapshot: requested_url, final_url, mode, documentos, recursos, links, issues, useful e screenshot. Os documentos são o estado inicial; a execução acrescenta estados visuais e observações com campos opcionais compatíveis.
- CaptureAdapter.capture(url, mode, remaining_seconds): observação renderizada, sem publicar destinos finais. O adaptador real controla navegador, frames, prontidão e estados; o fake é só colaborador de teste.
- CaptureValidator.validate(output_dir, remaining_seconds): verificação offline injetável que retorna diagnóstico. Ausência do colaborador marca validation.not_run e resultado parcial; a produção fornece o validador real em T027-T030. Nunca iniciar um navegador escondido para contratos com adapter sintético.
- CaptureResult: capture_id, status complete/partial/error, output_dir ou None, report_path. Erro sem conteúdo útil retorna diagnóstico sem site publicado. A ponte legada converte esse erro em exceção.

## Files and identities

Capture ID: UUID. Page IDs: p0001 etc. Ordem de admissão BFS estável; modo não duplica identidade da página. Frame IDs são locais à página/modo/estado, ligados a parent_id e host no documento pai. State ID inicial initial; derivados s0001 etc., com ação, seletor/proveniência, razão de captura ou descarte.

Layout público de uma captura útil:

```text
sites/<nome-sem-sobrescrita>/
  index.html                         # entrada offline com conteúdo real da página inicial
  capture.json                       # metadados compatíveis com o fluxo anterior
  capture-report.json
  originals/documents/<page>/<mode>/<state>/<doc>.html
  originals/resources/<body-sha256>.<ext>
  rendered/<page>/<mode>/<state>/<doc>.html
  pages/<page>/<mode>/<state>/<doc>.html
  assets/<resource-id>.<ext>
  screenshots/<page>/<mode>/<state>-source.png
  screenshots/<page>/<mode>/<state>-offline.png
  screenshots/<page>/<mode>/<state>-diff.png
  analysis/styles.json
  analysis/tokens.json
```

originals guarda corpos efetivamente recebidos; rendered guarda o DOM antes das transformações offline; pages é uma cópia adaptada. srcdoc é corpo de atributo documentado como source_kind=srcdoc, não falsa resposta HTTP. O raw da página pai preserva o srcdoc original.

index.html da raiz é renderizado para sua própria profundidade de caminhos a partir do mesmo snapshot da entrada (desktop se both; mobile se mobile-only). Não é apenas redirect: preserva o fluxo atual de abrir index.html e inspecionar assets na raiz.

Recursos: recurso lógico inclui URL final, hash do corpo e contexto quando necessário à reescrita; corpos brutos iguais podem compartilhar originals. A cópia CSS usa a base da folha, incluindo imports, e não a base da página. Múltiplas versões da mesma URL permanecem representáveis.

Diagnóstico sem site útil: <sites_dir.parent>/.cache/website-downloader/reports/<capture_id>/capture-report.json. Esta subpasta é persistente e não entra na limpeza das áreas capture-* temporárias. Não publicar index.html de erro em sites.

## capture-report.json v1

Campos mínimos estáveis:

- schema_version: 1; capture_id; requested_url; final_url; created_at/finished_at; options; status; stop_reason (null/time_limit/page_limit/depth_limit/state_limit/error).
- acceptance: {status: pending, owner: user}; nunca mudar automaticamente para accepted.
- pages: [{id, requested_url, final_url, depth, modes: {desktop/mobile: {documents, states, viewport, device_name}}}].
- documents: [{id, parent_id, url, base_url, source_kind, original_path, rendered_path, offline_path}]. A lista em modes.documents é o alias público dos documentos do estado inicial; estados derivados não a substituem.
- resources: [{resource_id, url, final_url, body_sha256, content_type, status_code, status: saved/missing/ignored, original_path, local_path, reason, used_by}].
- states: identificação, ação, elemento, documentos, caminhos de screenshots e estilos, status captured/not_applicable/ignored/failed, motivo e limites.
- issues: [{code, severity, page_id, mode, frame_id, state_id, resource_url, message}]; campos de contexto podem ser null.
- transformations: ação, motivo, artefato e referências de origem; nunca registro vazio de um ajuste amplo e silencioso.
- pending: páginas/estados/recursos conhecidos que não foram obtidos, com motivo.
- validation: status not_run/passed/partial/failed, contextos avaliados, solicitações remotas bloqueadas, erros, arquivos ausentes e diferenças visuais.

Todos os caminhos de artefatos são relativos ao destino e ficam dentro dele após resolve. URLs e nomes do site não são caminhos de disco confiáveis. acceptance não substitui status técnico, e status complete não equivale a validation.passed.

## Publication lifecycle

validate -> private staging -> acquire/checkpoint -> transform/analyze/validate -> reserve final directory exclusively -> move owned contents -> atomic final report write -> remove publishing marker -> expose result.

Reservar por mkdir exclusivo, mantendo marcador .publishing até concluir. Leitores ignoram destinos com esse marcador. Falha remove somente o destino reservado por esta execução, preserva staging/diagnóstico quando recuperável e nunca apaga uma pasta preexistente. Não afirmar que a movimentação de toda uma árvore é atômica; o commit é o relatório final e a remoção do marcador.

Limpeza automática só alcança temporários identificados da execução. O catálogo de sites úteis e relatórios persistentes não recebe TTL. Sessões SSE podem expirar sem remover resultados.


## Extensões verificadas na execução

- DocumentSnapshot ganhou visual_html e captured_at opcionais; rendered permanece independente. visual_path referencia a cópia serializada de shadow/CSSOM/canvas/controles/pseudoestados, e timestamp_kind distingue observação do browser de persistência sintética.
- ResourceSnapshot usa body_path, state_id, final_url e aliases opcionais. A resolução usa a base final da folha e mapeamento por página/modo/estado.
- PageSnapshot contém viewport, device_name, checkpoints, states, styles e representations opcionais. StateSnapshot descreve ação, documentos, screenshot, estilos e condição captured/ignored/not_applicable/failed.
- Estado sem screenshot não é declarado captured; seu HTML útil ainda pode ser preservado. Rotas persistentes oferecem relatório, artefatos por download e archive após expiração/reinício.
- capture_site aceita capture_id interno opcional para a identidade antecipada da API. A interface gera UUID e não aceita esse campo nas opções do usuário.
