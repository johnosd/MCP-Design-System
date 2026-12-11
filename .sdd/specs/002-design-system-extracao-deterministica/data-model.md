# Data model — feature 002

Schema público dos documentos gerados: schema_version=1. Nenhum arquivo da fonte é modificado. Defaults e tipos públicos estão em website_downloader/design_system/api.py.

## GenerationOptions

source_dir Path obrigatório; site_url opcional para entrada sem identidade confiável; limites:
timeout_seconds=300; max_contexts=80; max_components=200; max_tokens=10000;
max_output_bytes=536870912; max_input_file_bytes=67108864; max_scan_files=20000; max_elements=2000.
Tipos estritos: rejeitar boolean como inteiro, NaN/infinito, números negativos/zero e chaves desconhecidas via API. Limites são apresentados antes do início e podem ser ajustados. max_components/max_tokens globais; max_elements por documento inspecionado; max_contexts conta página/modo/estado/documento, inclusive frames. Quantidades contam itens emitidos, não todos os candidatos vistos.

Prazo cobre leitura/inspeção/transformação/validação. Nunca iniciar mais trabalho depois do prazo. Se há pacote útil coerente, finalizar publicação e diagnóstico sem prometer limite rígido para rollback e I/O de disco. Não publicar pacote pela metade. Cópia do destino para preservar arquivos não gerados entra no teto de bytes; falta de orçamento para preservar o destino resulta em erro e conserva o anterior.

## SourceCapture e SourceContext

SourceCapture frozen: root, source_id, site_key, origin_url, kind (modern|legacy), contexts tuple[dict], issues tuple[dict].
SourceContext: context_id estável, page_id, mode (desktop|mobile|unknown), state_id (initial quando único), document_id, frame_id, parent_id opcional, html_path, reference_path opcional, viewport opcional. Paths sempre relativos à fonte e verificados; preferir offline_path para aparência e rendered_path para associação original.

Origem: final_url do relatório, depois requested_url/capture.json. site_url explícita só completa origem ausente; divergência com origem conhecida gera 400/GenerationInputError, não redireciona sobrescrita a outro site. Relatório inválido: registrar e tentar leitura legada local; origem não inferida por texto de marca. Sem origem válida, pedir URL/identidade antes da geração.

Identidade: hostname IDNA lowercase, retirar um prefixo www., ponto final; ignorar scheme/caminho/query/hash e portas padrão do scheme; manter porta não padrão e subdomínios. chave semântica legível ex: design.example, media.design.example, design.example:8443. Diretório/identificador HTTP usa codificação reversível segura (ex: design.example__port_8443; IPv6 marcado e codificado), sem truncar para colisões. Rejeitar credenciais, host vazio, traversal e dispositivo reservado Windows. Persistir site_key, site_id e origem, nunca usar diretamente uma URL como path.

## Inspection protocol

LocalInspector.inspect(source,options,remaining_seconds) retorna:
- schema_version=1; contexts com os campos de SourceContext;
- observations por contexto: selector verificável, pseudo, properties, evidence_kind=local_computed;
- samples: selector, kind, fragment e properties; rótulos são classificação por regra, não nomes oficiais;
- issues: código, contexto, mensagem e motivo rastreáveis.

Produção inspeciona cópias locais; fixtures travadas simulam medidas e não são prova de browser. Fonte observed é carregada separadamente do relatório moderno; o colaborador não deve fabricar observações originais.

## Evidence

id estável; kind (observed|declared|local_computed|inferred); source_path relativo existente; source_sha256; context (quando aplicável); locator (selector, item original ou linha/coluna da declaração); association (verified|context_only); raw_value quando houver.
Inferred inclui evidence_ids predecessores; não substituir fonte ausente por referência inventada. Observação original com associação incerta mantém locator do registro e context_only. IDs são hash de conteúdo/identidade/contexto/tipo, não timestamps, UUID de execução ou caminho absoluto da máquina.

## Token e tokens.json

Documento: {schema_version:1,tokens:[...]}.
Token: id, css_name único --ds-<id>, category, property, value (string CSS válida), raw_value, kind, evidence_ids não vazios e scope/context.
Preservar custom property original como original_name, não usar seu nome como identificador global; valores diferentes entre escopos geram itens distintos. Tokens inferidos não recebem semanticamente primary/success por frequência.
tokens.css publica uma declaração por css_name com o mesmo valor serializado de tokens.json. Valores não seguros/representáveis como CSS não viram token CSS; motivo no relatório. Referências url() emitidas apontam a recursos gerados locais ou data URI e guardam raw_value original.

## ComponentExample

id estável por contexto/selector/fragmento; kind, selector, context, evidence_ids, html_path, css_path, dependencies, isolation (fragment|with_ancestors|full_context), issues e visual_only=false/true. Mesmo seletor em desktop/mobile/estado é exemplo distinto; group_id opcional liga variantes comprovadas. Canvas/screenshot não é HTML editável. Se um componente não pode ser isolado, ampliar contexto ou omitir com motivo, sem inventar um DOM equivalente.

## GenerationReport

schema_version, generation_id UUID, generator_version e config efetiva;
site_key/site_id; source {source_id,kind,origin_url,fingerprint,files}; status (complete|partial|error);
execution_status; created_at/finished_at; evidence[]; components[]; token_summary; contexts[];
issues[]; exclusions[]; transformations[]; limits {effective,reached,pending};
validation {status:passed|partial|failed|not_run, contexts,blocked_requests,missing_files,errors,visual_differences};
acceptance {status:pending,owner:user}; generated_files[].
Dados grandes podem ter inventários auxiliares referenciados, mas evidence e components públicos dos contratos permanecem acessíveis no relatório. Fingerprint considera arquivos efetivamente consumidos, ordenados e seus hashes, sem incluir o resultado de outra geração.

## GenerationResult e persistência

GenerationResult frozen: status,site_key,output_dir Path|None,report_path Path.
Útil complete/partial => output_dir estável; erro => None e diagnóstico cache/reports/<generation_id>/generation-report.json, fora de original/.
Pacote:
- design-system.html
- tokens.css / tokens.json
- generation-report.json
- ds-components/<id>/example.html, example.css
- ds-assets/<sha256>.<ext>, fonts.css opcional
- .design-system-manifest.json, escrito pelo publisher com versão/identidade/ownership.

Manifesto enumera exclusivamente arquivos gerados atuais. Não declarar index.html ou assets/ legados como gerados. Catálogo anterior design-system.html pode ser substituído pela autorização; demais colisões sem ownership nos namespaces novos geram erro explícito.

Journal/backup/locks ficam em cache local, fora do acervo publicado. São dados transitórios de recuperação, não histórico de versões. Só removidos quando sua identidade/propriedade estiver validada e não forem necessários para recuperação.

## Job UI

generation_id; source_id; site_key/site_id/destination; status processing|complete|error; quality; stage; started_at; last_activity_at; elapsed_seconds; last_activity_seconds; report_url/catalog_url quando publicado; reasons e config. Sessão em memória não é índice persistente. Job é separado do download e não altera sua qualidade.
