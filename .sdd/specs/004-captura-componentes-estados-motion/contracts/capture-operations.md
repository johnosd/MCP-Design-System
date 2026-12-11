# Contrato HTTP/CLI — operações sobre capturas

## Compatibilidade

Preservar `/start-download`, `/status/<session_id>`, `/stream/<session_id>`, downloads e status `processing|complete|error`; qualidade é campo separado. Novos dados004 entram por extensão opcional e razões agregadas. Capturas e relatórios continuam consultáveis por capture ID após reinício; sessões ativas continuam efêmeras. Não criar geração CLI onde ela não existe como requisito: a geração mantém API/UI002. As operações de captura novas têm API, UI e atalho CLI.

## Reprocessar localmente

`POST /captures/<capture_id>/operations`

```json
{"operation":"analyze","limits":{"timeout_seconds":600}}
```

- `operation=transform|analyze|validate`; objeto estrito. `limits` aceita `timeout_seconds` finito positivo; outros limites necessários usam os valores efetivos da captura original e são mostrados. O planejamento não aumenta seus padrões.
- UUID registrado e útil; paths e URLs arbitrários são recusados. Operação `generate` não é aceita aqui: usar endpoint002 com source ID.
- Localiza fonte com as fronteiras existentes; nova derivação em `sites/`, UUID próprio e parent capture ID. Entrada nunca é escrita. Transform/analyze/validate executam só fases compatíveis com arquivos presentes; o que não existe fica como lacuna. Validate reabre somente arquivos locais bloqueando origem externa.
- `202`: `{session_id,capture_id,source_capture_id,operation,options,status_url,events_url}`. Operação usa a fila existente e prazo contado a partir da execução, sem criar pool que concorra ilimitadamente com capturas. Status/ZIP do derivado usam as rotas vigentes.
- `400` configuração/caminho/tipo inválido; `404` capture ID inexistente; `422` entrada sem material útil para a operação. Erro assíncrono mantém relatório persistente e original intacto. Nenhum POST desta superfície inicia aquisição externa.

## Complementar por nova observação

`POST /captures/<capture_id>/complement`

```json
{"gap_ids":["gap-frame-menu"],"limits":{"timeout_seconds":150,"max_states":6}}
```

- Lista não vazia de gap IDs conhecidos no relatório/artefato004, sem código/seletor/URL fornecido pelo cliente. Captura legada sem gaps endereçáveis informa indisponibilidade e orienta nova captura explícita normal; não inventa IDs.
- Somente URLs/modos/escopo já pertencentes à fonte e necessários aos gaps selecionados. Os limites aceitos são os limites existentes de captura, validados pelo mesmo serviço; mostrar escopo efetivo antes do envio pela UI. Não ampliar páginas, origem ou modos silenciosamente.
- Essa chamada é a solicitação explícita de observação externa. Novo capture ID e parent/provenance; não atualizar captura antiga. Mesmo quando um blob é reaproveitado, estado antigo não recebe timestamp da sessão nova.
- `202` com mesmos campos de status e `operation=complement`, `requested_gap_ids`, limites efetivos. `400/404/422` conforme validação; escopo indisponível ou ambíguo não é executado.

## Status e resultados

Campos novos opcionais: `operation,source_capture_id,derived_capture_id,source_fingerprint,coverage,provenance,performance`. Preservar fallback polling/SSE e expiração atual. Progresso informa fase real, contexto, tempo de fila/execução e causa de espera; heartbeat não simula avanço.

Na UI existente: ação “Reprocessar localmente” com escolha de etapa e resultado derivado; ação “Complementar lacunas” com lista, origem/modos, limites e início explícito. Sem confirmação redundante depois desse botão. Não executar operação ao listar/abrir capturas. Reutilizar acesso persistente por captura; geração pode ser solicitada posteriormente pelo caminho já existente.

## CLI

Manter comando posicional atual intacto. Acrescentar prefixos não ambíguos: `python -m website_downloader reprocess <capture_id> --operation analyze --timeout-seconds 600` e `python -m website_downloader complement <capture_id> --gap-id <id> [limites existentes]`. Resolver prefixo antes do parser legado; captura HTTP normal não pode ser confundida com subcomando. Resultados/exit codes seguem0 útil,1 erro,2 argumento inválido; reprocess não faz rede externa.

## Gerador e exemplos animados

Endpoints002 de sources/resolve/generations continuam com corpos/status existentes. A evidência004 é descoberta pelo descriptor local, não por novo parâmetro de código. Relatórios acrescentam `motion_examples`, estrutura/associações e lacunas. O endpoint `/design-system-files/<site>/<path>` mantém lista de arquivos/hash do manifesto e `nosniff`; só o papel autoral compilado permite CSP específica de motion, conforme `logic/motion-and-validation.md`. Toda captura/HTML de origem continua sem execução na origem da interface.
