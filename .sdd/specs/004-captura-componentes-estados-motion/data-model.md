# Data model — feature004

## Compatibilidade e persistência

`capture-report.json.schema_version` e `generation-report.json.schema_version` permanecem1. O novo descriptor opcional é `extensions.component_evidence={schema_version:1,path:"analysis/components.v1.json",sha256:<hex64>}`. Ausência = legado/sem evidência nova; schema desconhecido ou hash divergente = lacuna/erro explícito, nunca fallback que apresente o dado como confiável. O `SourceReader` incorpora hashes dos arquivos realmente consumidos; o helper público `read_component_evidence` limita tamanho, paths e schema antes da associação.

`PageSnapshot` receberá campo **opcional final** `component_evidence: dict | None = None` durante execução; preservar argumentos posicionais existentes. Ledger de requisições é efêmero por URL/modo/job; respostas originais continuam no acervo de originais. O campo novo descreve evidências, não contém callbacks, código ou credenciais.

## Artefato components.v1

```json
{
  "schema_version": 1,
  "capture_id": "uuid-da-observacao",
  "contexts": [],
  "instances": [],
  "actions": [],
  "motion": {"observations": [], "frames": []},
  "gaps": []
}
```

| Entidade | Campos/identidade | Regras |
| --- | --- | --- |
| Context | `context_id,page_id,mode,state_id,document_id,frame_id,viewport,captured_at`, refs de documento/containers | ID escopado à observação. IDs legados permanecem; `frame_key` é assinatura reconciliável distinta do ID de navegação. |
| Element observation | `ref,frame_key,fingerprint,tag,role,name,dom_id,selector,pseudo,bounds,properties,structure,dependencies` | `ref` só é estável na observação. `fingerprint` representa âncora estrutural/semântica verificável, nunca ordinal sozinho. Selector serve para localizar depois de resolver unicidade. |
| Instance | `id,family_id,kind,observations[]` | Observação: `context_id,node_ref,selector,association,evidence_ids`. Instâncias nunca cruzam capture IDs automaticamente. Associação `verified|context_only|ambiguous|missing`. |
| Family/variant | `family_id,signature,kind,rule,confidence,variant_refs` | Agrupamento inferido e separado da identidade; mesmo estilo não significa mesmo nó. |
| Action | `id,type,frame_ref,element_ref,state_id,context_id`, valor selecionado e contexto base quando aplicável | `type=load|click|hover|focus|scroll|select|unknown`; teclado/pointer são metadados de modalidade. Campos desconhecidos não viram script. |
| Motion observation | `id,kind,target,target_ref,pseudo,state_id,context_id,trigger,keyframes,timing,status,reason,evidence_ids` | `target` é locator permitido, `target_ref` liga instância; `trigger={type,element_ref,...scroll}` distingue disparador/alvo. |
| Timing | `duration,delay,endDelay,iterationStart,iterations,easing,direction,fill` | Números finitos, iterations infinito como string `infinite`. Valores incompatíveis são preservados em evidência bruta separada e classificados, não executados. |
| Frame evidence | `path,sha256,frame_id,context_id,action_id,time_ms,region,phase` | PNG físico dentro da captura; tempos relativos à ação. Frames insuficientes/idênticos não comprovam movimento. |
| Gap | `code,reason,context_id,entity_refs,count,occurrences` | Contagens agregadas preservam denominador/associação; limite de detalhe gera pending explícito. |

`structure` contém pai/filhos e seletor de origem quando verificável, caixas, display, flex/grid, align/justify, gap, limites de dimensão, overflow, offsets/z-index e condições CSS acessíveis. Pseudo, estilo base, variante, estado e regra responsiva têm registros separados. SVG possui referências locais de defs/clipPath/use preservadas após saneamento.

## Superfícies públicas fixadas pelos contratos

- `restoration.restore_state(reference,action,*,port,remaining_seconds)` é async; retorna observação com `status,frame_ref,node_ref,html` ou falha/pending explícitos. `RestorationPort.restore(request_policy,remaining_seconds)` entrega frames/nós atuais; `apply(frame_ref,node_ref,action,remaining_seconds)` aplica ação permitida. Policy devolve `decision=fulfill|abort`, `body,status,content_type` somente no fulfill. Em produção, port opera no loop do adaptador; não criar outro loop.
- `component_evidence.match_instances(reference,current)` recebe listas normalizadas; retorna uma linha por ref de origem com `reference_ref,current_ref,status,reason`. Ordenar por `reference_ref`; somente key única em ambos os conjuntos permite `verified`.
- `build_action_motion(action,observations,*,frames=())` retorna dados JSON seguros `observations,frames,sequences,gaps`. Bytes de screenshots recebidos são usados para hash/contagem e persistidos pelo chamador, nunca serializados crus no retorno. Sem fases distintas, `sequences[].status=no_change_verified|insufficient_frames`; mudança validada é `temporal_change_observed`.
- `read_component_evidence(root,descriptor,*,max_bytes=67108864)` retorna dict normalizado, ou `ValueError` para schema/hash/path inválidos. Não segue symlink/junction/reparse; admite apenas caminho relativo dentro da raiz. O limite efetivo também respeita `GenerationOptions.max_input_file_bytes`.

## Recursos e ledger de restauração

Entrada efêmera `{request:{url,method,resource_type,partition,variant_key},response:{status,body,content_type,headers_eligiveis},frame_key,ordinal}`. `partition` separa job/contexto; `variant_key` leva em conta condições de resposta/solicitação e versões. Headers sensíveis e cookies não são persistidos nesse índice ou nos logs; apenas identidade contextual opaca. Respostas variantes sem correspondência única são recusadas para replay.

Blobs originais podem compartilhar SHA; recursos transformados têm chave `(body_sha256,base_url,contexto_relevante,rewrite_version)`. Referências `used_by` preservam página/modo/estado mesmo quando o arquivo físico é compartilhado. Não deduplicar por URL nem trocar URLs de origem por hashes no histórico de proveniência.

## Geração e publicação

`generation-report.json.motion_examples[]`: `{effect_id,instance_id,html_path,static_refs,runtime_sha256,classification,validation,evidence_ids}`. `html_path` aponta documento próprio em `ds-components/<id>/motion.html`; os estáticos existentes continuam em `example.html/example.css`. HTML novo tem controles `[data-motion-command=play|pause|replay|reduce]`, região `[data-motion-static]` no catálogo e runtime `[data-ds-runtime=motion-v2]`. Esses marcadores são contrato público de documentação.

Schema do manifesto de publicação permanece1, com campos opcionais para papéis de artefato e hashes do runtime. `files` e sua integridade continuam obrigatórios. Somente arquivos compilados pelo gerador e marcados como exemplo animado recebem CSP com script hash; documento de origem ou JSON de entrada não pode conceder esse papel. O hash permitido deve corresponder ao runtime autoral da instalação e aos bytes publicados.

## Reprocessamento e complementação

`operation_id` UUID próprio, `operation=transform|analyze|validate`, `source_capture_id`, `source_fingerprint`, `options`, `derived_capture_id`, `reused_artifacts[]`, `gaps[]`, `provenance`. Saída útil local é nova derivação sob `sites/`, sem sobrescrever entrada. Para `generate`, usar fluxo002 existente. Transform/analyze/validate nunca acionam aquisição e não fingem observação de regiões ou motion que não existem.

Complementação cria novo capture ID e `{parent_capture_id,requested_gap_ids,source_fingerprint,observation_started_at}`. Não copiar estados antigos como observados na sessão nova. Reaproveitamentos de blobs têm hashes e contexto; links entre instâncias de sessões diferentes ficam candidatos/incertos até evidência nova. Relatório da observação antiga nunca é atualizado in place.
