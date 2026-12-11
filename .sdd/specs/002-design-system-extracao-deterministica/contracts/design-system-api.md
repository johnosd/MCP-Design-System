# Contracts — biblioteca e HTTP da feature 002

## Biblioteca

Entradas públicas já criadas em website_downloader/design_system/api.py:
- GenerationOptions/SourceCapture/GenerationResult frozen; LocalInspector e PackageValidator protocolos.
- site_identity(url) -> site_key canônico.
- generate_design_system(options, *, output_root, cache_dir, inspector=None, validator=None, publisher=None, clock=monotonic, log_callback=None, generation_id=None) -> GenerationResult.
- Fonte e raízes são explícitas para testes; HTTP só fornece source_id, nunca caminhos livres.
- Erro operacional retorna GenerationResult(error,None,diagnostic_report), exceto opções inválidas/identidade ausente (ValueError/erro de domínio antes do worker) e SiteBusyError (concorrência).
- generation_id opcional permite ao worker usar o mesmo UUID no job e no relatório; chamadas diretas criam UUID próprio. Mantém assinaturas e campos usados pelos contratos. Nenhum comportamento do downloader será redirecionado para esta função.

Publisher público em publication.py: DesignSystemPublisher(output_root,cache_dir,replace=None), transaction(site_key), recover(site_key), PublicationTransaction.publish(package_dir,generated_files=tuple). replace usa semântica os.replace e pode receber paths; é injetável para simular interrupção. Não incorporar testes ao código de produção.

## Integração existente

Registrar Blueprint da geração em website_downloader/app.py, com root_provider avaliado por requisição, para respeitar os testes que patcham PROJECT_ROOT. Não mover ou alterar /start-download, /status, /stream, captura/ZIP/CLI legado, porta 5001 ou .tools/start.sh.

Gerenciamento local individual. Não adicionar autenticação, banco ou serviço. API nova recebe JSON validado; jobs de geração separados dos de download.

## GET /design-system-api/sources

Retorna {sources:[{source_id,label,kind,capture_id?,origin_url?,site_key?,site_id?,destination?,needs_identity,quality,contexts_summary}],defaults:{...GenerationOptions limits}}.
Inventário imediato de sites/, desconsiderando .publishing e capturas sem nenhum material elegível; entrada vazia selecionada por id conhecido pode retornar erro explicado. source_id é identificador opaco derivado de pasta relativa/metadata, com resolução interna. Não retornar path absoluto no payload.

Modernas: capture_id e qualidade do relatório quando disponível. Legadas: rótulo da pasta e needs_identity, sem adivinhar marca. Nenhuma leitura fora de sites/ por symlink/junction.

## POST /design-system-api/resolve

JSON: {source_id,site_url?,limits?:{timeout_seconds,max_contexts,max_components,max_tokens,max_output_bytes,max_input_file_bytes,max_scan_files,max_elements}}.
Resposta 200: origem resolvida, site_key/site_id, destination relativo, replaces_existing, config efetiva, lacunas conhecidas.
Serve para apresentar a identidade, destino e limites antes do início; não grava catálogo, não dispara worker nem exige modal de aprovação. Site sem identidade -> 400 {error,code:'identity_required',field:'site_url'}. Origem explícita incompatível com origem conhecida -> 400.

## POST /design-system-api/generations

Mesmo corpo de resolve. Revalidar seleção/configuração/identidade e reservar o site atomicamente no gerenciador local antes de aceitar worker. O worker obtém o lock de SO pela API pública de geração; não transferir handle/contextmanager entre threads.
202: {generation_id,site_key,site_id,destination,config,status:'processing',status_url,events_url}.
400: tipos/chaves/limites inválidos, origem ausente/divergente; 404: source_id desconhecido; 409: site ocupado no gerenciador local (generation_id ativo quando conhecido). Nenhum worker para entrada inválida. Concorrência com outro processo descoberta pelo lock do worker pode encerrar um job já aceito com error/code=site_busy, sem tocar no destino; a UI apresenta esse motivo. Não prometer 409 prévio para toda corrida entre processos.
Não usa capture_id como generation_id e não inicia download. Não sobrescrever fonte se saída e entrada se sobrepõem.

## GET /design-system-api/generations/<generation_id>

Status processing|complete|error separado de quality complete|partial|error. Campos de data-model.md, elapsed_seconds e last_activity_seconds calculados sem renovar a atividade.
Útil parcial termina status=complete, quality=partial. Erro mantém report_url diagnóstico quando persistido e saída anterior consultável por site_id, sem afirmar que ela foi produzida pelo job que falhou.
Job concluído pode expirar da memória após 1800s; os resultados publicados não expiram. Em reinício, job antigo pode responder 404 com instrução para consultar sites.

## GET /design-system-api/generations/<generation_id>/events

SSE: eventos log (id sequencial + texto), progress (JSON da situação) e done (complete|error). Heartbeat 1s, sem modificar last_activity_at. Ring buffer máximo 1000 logs por job; Last-Event-ID permite replay do trecho retido. Se lacuna por truncamento, evento de aviso explícito; não prometer histórico integral em memória.
UI tenta reconexão e fallback /status sem habilitar formulário ocupado nem declarar término por queda de conexão. finished result persistido precede done.
Cache-Control=no-cache, X-Accel-Buffering=no; eventos não acessam request fora do contexto necessário.

## GET /design-system-api/sites

Índice persistente das saídas desta feature, resolvido por manifesto/relatório e identidade validada. {sites:[{site_id,site_key,quality,generation_id,source_label,catalog_url,report_url}]}.
Startup/consulta acionam recover sob lock antes de declarar disponível. Não indexar aliases manuais como gerados sem manifesto.

## GET /design-system-api/sites/<site_id>/report

200 GenerationReport atual; 404 se inexistente; 409/423 temporário se resolução requer transação ativa. Site_id codificado/validado; não aceitar URL ou path no lugar. Resultado independe da sessão.

## GET /design-system-api/reports/<generation_id>

Diagnóstico de erro restrito ao cache/reports gerido. 404 para ID inválido/desconhecido. Não expor journal/backup arbitrário.

## GET /design-system-files/<site_id>/<path:relative>

Resolver apenas arquivos do manifesto gerado da saída atual, sob lock/recuperação. Não servir index.html/assets antigos por esta rota, nem seguir traversal ou reparse points.
- HTML inline apenas com Content-Security-Policy sandbox sem allow-scripts/allow-same-origin, políticas de recursos limitadas à saída e X-Content-Type-Options=nosniff.
- Fontes locais embutidas em data URI quando necessário para frames de origem opaca. Validar CSS, imagens e fontes via E2E real; nenhuma rota libera JS.
- Parâmetro download=1 oferece attachment para exports. JSON/CSS/HTML de exemplo acessíveis pelo catálogo.
- Links e frames gerados usam paths relativos, preservando portabilidade. Não depender de URLs absolutas da interface.

## UI

Adicionar painel “Gerar design system” com captura selecionada, origem/identidade, destino com aviso de substituição e limites disponíveis. A ação pós-download preseleciona a captura retornada; não gerar automaticamente.
Exibir qualidade/lacunas, logs/tempo/última atividade, acesso ao catálogo e artefatos, e consulta a resultados persistentes. Estados lado a lado são amostras estáticas identificadas. Acessibilidade do painel, teclado, foco e erro por campo entram no E2E; não copiar scripts do site para habilitar componentes.
