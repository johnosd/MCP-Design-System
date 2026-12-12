# Data model — 006

Tudo em arquivos; sem banco. `<root>` é a raiz do projeto.

## Onde cada coisa vive

| Caminho | Conteúdo | Git |
| --- | --- | --- |
| `sites/<nome>/` | Captura publicada. Imutável: nada edita seus arquivos. | ignorado |
| `sites/.library.json` | Dados informados pelo usuário sobre capturas. | ignorado |
| `design-system/original/<pasta>/` | Catálogo gerado (com manifesto) ou antigo (sem manifesto). | ignorado |
| `design-system/new/<nome>/` | Catálogo composto. | versionado |
| `design-system/claude/<ds_id>/` | Versão do Claude (nova). | **adicionar ao .gitignore** |
| `app-settings.json` | Configurações do app (novo). | **adicionar ao .gitignore** |
| `.cache/library/trash/<uuid>/` | Sobra transitória de exclusão; apagada na hora ou no startup. | ignorado |
| `.cache/library/rc/<tx>/` | Captura nova de uma recaptura antes da troca. | ignorado |
| `.cache/library/swap/<tx>.json` | Journal de troca de pasta. | ignorado |
| `.cache/library/operations/<id>.json` | Marcador de operação em andamento. | ignorado |
| `.cache/library/locks/<chave>/` | Travas em arquivo, entre processos. | ignorado |
| `.cache/claude-design/<id>/{input,output}/` | Pasta de trabalho do Claude. | ignorado |

## Identificadores

- **Item de site:** `sha256(nome_da_pasta).hexdigest()[:24]` — igual ao `source_id`
  que `design_system/web.py:sources` já usa.
- **Design system:** `g-<pasta>` (gerado), `l-<sha256(pasta)[:24]>` (antigo),
  `c-<sha256(pasta)[:24]>` (composto). Só filhos diretos das raízes.

## `sites/.library.json`

```json
{"version": 1, "items": {"<nome_da_pasta>": {"origin_url": "https://…"}}}
```

Só vale quando a captura não tem URL gravada. Excluir o item remove a entrada.

## `app-settings.json`

```json
{
  "version": 1,
  "capture": {"mode": "desktop", "device_name": null, "include_internal": false,
              "max_pages": 5, "max_depth": 1, "timeout_seconds": 600, "max_states": 20,
              "motion_mode": "auto", "motion_seconds": 3, "max_motion_frames": 6,
              "max_motion_bytes": 16777216, "parallelism": 3},
  "generation": {"timeout_seconds": 300, "max_contexts": 80, "max_components": 200,
                 "max_tokens": 10000, "max_output_bytes": 536870912,
                 "max_input_file_bytes": 67108864, "max_scan_files": 20000,
                 "max_elements": 2000},
  "claude": {"model": "", "timeout_minutes": 20, "consented": false, "live_reference": true}
}
```

Validação: `capture` por `CaptureOptions`, `generation` por `GenerationOptions`
(as dataclasses são a fonte única das regras). Chave desconhecida → 400. Arquivo
ausente → padrões; arquivo ilegível → padrões e aviso na resposta, sem apagar o
arquivo.

## Vínculo design system → captura

1. Gerado: a captura cujo `capture_id` é `source.source_id` do
   `generation-report.json`.
2. Se não existir (recapturada ou excluída): a captura mais recente cujo
   `site_identity(origin_url)` seja o `site_key` do manifesto.
3. Antigo/composto: sem vínculo.

`generation-report.json` chega a 145 MB: **nunca** carregar inteiro para listar. Ler
os primeiros 8 KiB (`generation_id`, `source.source_id`, `source.origin_url` estão
no começo) e guardar em cache por `(mtime_ns, tamanho)`.

## `design-system/claude/<ds_id>/claude.json`

```json
{"version": 1, "generation_id": "uuid", "source_generation_id": "uuid do catálogo de origem",
 "capture_id": "uuid", "model": "claude-…", "created_at": "ISO-8601",
 "live_reference": {"status": "collected|unavailable|disabled", "reason": null},
 "summary": "primeiro parágrafo de changes.md, até 600 caracteres",
 "warnings": [{"code": "low_contrast|missing_family", "message": "…"}]}
```

`current` quando `source_generation_id` é o `generation_id` atual do catálogo;
senão `outdated` (FR-017).

## Operação (memória + marcador)

```json
{"id": "uuid", "kind": "capture|recapture|reprocess|complement|generation|claude",
 "target": "nome legível", "status": "processing|complete|error|cancelled|interrupted",
 "stage": "texto", "elapsed_seconds": 0, "status_url": "…", "events_url": "…"}
```

Marcadores encontrados no startup viram `interrupted` uma vez e são removidos.
