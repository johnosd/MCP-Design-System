# Contrato HTTP — 006

Rotas novas no blueprint `website_downloader/web_management.py`. As rotas
existentes mantêm formato e status.

## Interface (DOM servido por `GET /`)

- Três elementos `[role="tab"]`, nesta ordem, com `aria-controls` igual a
  `panel-sites`, `panel-design-systems`, `panel-settings`.
- Cada painel existe com esse `id` e `role="tabpanel"`; só `panel-sites` vem sem o
  atributo `hidden`.
- `panel-sites` contém `#urlInput` e `#downloadBtn` e **nenhum** campo de opção.
- `panel-settings` contém `#captureMode`, `#maxPages`, `#maxDepth`,
  `#timeoutSeconds`, `#maxStates`, `#motionMode`, `#parallelism`, `#dsTimeout` (e os
  demais campos de opção).
- `panel-design-systems` contém `#dsForm`.
- Campos fora de `#captureForm` são lidos por id, como hoje.

## Regra de origem (todas as rotas, novas e antigas)

- `Host` com hostname fora de `127.0.0.1`, `localhost`, `::1` → `403`.
- Método diferente de GET/HEAD/OPTIONS: `Origin` presente e diferente de
  `<scheme>://<host>` → `403`; `Sec-Fetch-Site` presente e fora de `same-origin`,
  `none` → `403`. Sem os cabeçalhos (cliente local, test client) → segue.

Erros: `{"error": "mensagem em português", "code": "…"}`. `400` entrada inválida,
`403` origem, `404` item desconhecido, `409` ocupado ou falta confirmação/consentimento.

## Sites

| Rota | Corpo | Resposta |
| --- | --- | --- |
| `GET /api/library/sites` | — | `{"sites": [SiteRow]}` |
| `PUT /api/library/sites/<id>/origin` | `{"url"}` | `200`; `400` URL inválida ou captura já tem URL gravada |
| `DELETE /api/library/sites/<id>` | `{"confirm": true, "delete_design_systems": false}` | `200 {"deleted": [ids]}`; sem `confirm` → `400`; ocupado → `409 code=busy` |
| `POST /api/library/sites/<id>/recapture` | `{"url"?}` | `202`, mesmo formato de `/start-download`; legado sem URL e sem `url` → `400 code=origin_required` |

`SiteRow`:

```json
{"id": "…", "name": "pasta", "origin_url": "…|null", "final_url": "…|null",
 "created_at": "…|null", "mode": "desktop|mobile|both|unknown",
 "quality": "complete|partial|unknown|incomplete", "size_bytes": 0, "capture_id": "…|null",
 "legacy": false, "busy": false, "open_url": "/library-files/sites/<id>/index.html|null",
 "design_systems": [{"id": "g-…", "name": "…"}]}
```

`incomplete`: pasta com `.publishing` há mais de 5 minutos (publicação
interrompida). Só aceita exclusão (`open_url` nulo; recapturar → `400`). Com
`.publishing` mais novo, a pasta não aparece.

Status da recaptura (`GET /status/<session_id>`): campos atuais mais
`"replaced": true|false`, `"replaced_capture_id"`; `site_path` é a pasta original.
`error` → `replaced:false` e a anterior intacta.

`POST /start-download`: campos ausentes vêm de `settings.capture`. Sem arquivo de
configurações, o comportamento é o atual.

## Design systems

| Rota | Corpo | Resposta |
| --- | --- | --- |
| `GET /api/library/design-systems` | — | `{"design_systems": [DsRow]}` |
| `DELETE /api/library/design-systems/<id>` | `{"confirm": true}` | `200 {"deleted": [ids]}` (inclui a versão do Claude) |
| `DELETE /api/library/design-systems/<id>/claude` | `{"confirm": true}` | `200`; sem versão → `404` |

`DsRow`:

```json
{"id": "g-example.com", "kind": "generated|legacy|composed", "name": "pasta",
 "origin_url": "…|null", "updated_at": "ISO-8601", "source_item_id": "…|null",
 "open_url": "…", "warnings": ["manual", "extra_files"],
 "claude": null}
```

`claude`: `{"status": "current|outdated", "open_url", "changes_url", "created_at",
"model", "summary"}`. `open_url` de gerado é a rota existente
`/design-system-files/<pasta>/design-system.html`.

`POST /design-system-api/resolve` ganha `"replaces_manual": true` quando o destino
tem `design-system.html` sem manifesto.

## Configurações, operações e Claude

| Rota | Corpo | Resposta |
| --- | --- | --- |
| `GET /api/settings` | — | objeto de `data-model.md` + `"warnings": []` |
| `PUT /api/settings` | seções parciais | objeto completo; chave ou valor inválido → `400` |
| `DELETE /api/settings` | — | padrões restaurados |
| `GET /api/operations` | — | `{"operations": [Operação]}` |
| `GET /api/claude/status` | — | `{"available", "reason", "version", "consented"}` |
| `POST /api/claude/design-systems/<id>` | `{"consent"?: true}` | `202 {"operation_id", "status_url", "events_url"}`; `409 code=consent_required`, `claude_unavailable`, `claude_busy`, `busy`; sem captura de origem → `400 code=source_required` |
| `GET /api/claude/operations/<op>` | — | Operação + `open_url` quando `complete` |
| `GET /api/claude/operations/<op>/events` | — | SSE com `log`, `progress`, `done` (mesmo formato do gerador) |
| `DELETE /api/claude/operations/<op>` | — | cancela; `200` |

Nunca devolver e-mail, organização ou caminho de configuração do Claude.

## Arquivos

`GET /library-files/<sites|ds|claude>/<id>/<caminho>`: confinado à pasta do item
(`confined`/`safe_path`), `X-Content-Type-Options: nosniff` e CSP:

- `sites`: `sandbox; default-src 'none'; style-src 'self' 'unsafe-inline';
  img-src 'self' data:; font-src 'self' data:; media-src 'self' data:; frame-src 'self';
  form-action 'none'; base-uri 'none'; script-src 'none'`
- `claude`, `design-system.html`: a mesma, trocando por `sandbox allow-scripts`,
  `script-src 'sha256-<runtime>'` e `connect-src 'none'` — somente quando o arquivo
  tem exatamente um script e ele é o runtime autoral; senão, a política de `sites`.
  Demais arquivos de `claude`: política de `sites`.
- `ds` (antigos/compostos): `sandbox allow-scripts allow-popups`

Nunca `allow-same-origin`. Fontes (`.woff`, `.woff2`, `.ttf`, `.otf`) recebem
`Access-Control-Allow-Origin: null`.
