# Capture API and CLI — 001-website-downloader-captura-completa

## Compatibility

Manter service.download_site(url, mode='desktop', device_name=None, log_callback=None, *, sites_dir=None) -> Path como fachada compatível. Acrescentar parâmetros keyword-only para novas opções; os chamadores antigos continuam válidos. Criar service.capture_with_options(options, *, sites_dir=None, log_callback=None, adapter=None, validator=None) -> CaptureResult como operação rica usada pelos novos fluxos.

WebsiteDownloader é o adaptador legado, não um segundo motor. A execução preserva sua superfície process() e sessão para os colaboradores atuais dos testes, mas migra a aquisição/transformação para os módulos comuns. Não deixar o caminho antigo ignorar preservação/relatório. Os testes atuais continuam regressão mínima; novos testes exercitam o adaptador real.

## POST /start-download

JSON existente {url, mode?, device_name?}. Novos campos opcionais: include_internal boolean, max_pages integer, max_depth integer, timeout_seconds number, max_states integer. mode admite desktop/mobile/both; default desktop. Páginas internas default false; limites 5/1/600/20. Limites permanecem disponíveis mesmo com uma URL e são apresentados antes de iniciar.

Tipos inválidos, NaN/infinito, limites inválidos ou URL fora de HTTP/HTTPS/credenciais embutidas: 400 JSON {error}; nenhum worker iniciado. Resposta aceita mantém 200 {session_id, capture_id, options}. Novos clientes não precisam depender da ordem de mensagens SSE.

## GET /status/<session_id>

Preservar status processing/complete/error para clientes atuais. Em resultado útil, status=complete e quality=complete|partial; acrescentar capture_id, site_path, report_url, reasons e validation_status. Sem conteúdo útil, status=error, quality=error, error e report_url quando o diagnóstico puder ser persistido. Nunca retornar status aceito automaticamente.

## GET /stream/<session_id>

Manter logs SSE e evento done com data complete/error. done=complete inclui resultado útil parcial: novos clientes consultam /status para quality, exibindo parcial e motivos. A conclusão já ocorrida antes da conexão continua sendo emitida; persistência precede a mensagem terminal. Dados em várias linhas têm prefixo data por linha.

## GET /download-file/<session_id>

Continuar oferecendo ZIP de resultado útil, inclusive parcial, sem apagar o site. Não reutilizar sessões como único endereço persistente de consulta.

## Persistent report access

Adicionar GET /captures/<capture_id>/report, que resolve apenas IDs conhecidos consultando os relatórios persistentes dentro de sites ou da área reports. Após reinício, reconstruir o índice lendo somente capture-report.json das áreas geridas; não indexar conteúdo de sites arbitrários como código. Não aceitar caminho de disco pelo parâmetro.

Adicionar GET /captures/<capture_id>/artifacts/<path> para documentos, screenshots e análise da própria captura, com caminho relativo validado e fronteira real verificada. HTML capturado é conteúdo não confiável: não executá-lo na mesma origem da interface de gerenciamento; oferecer download ou visualização em frame sandbox sem same-origin e sem scripts. Isso não muda o uso local de index.html nem a validação isolada.

## CLI

Manter npm run download -- URL e python -m website_downloader URL. Acrescentar --mode both, --include-internal, --max-pages, --max-depth, --timeout-seconds e --max-states. Imprimir configuração efetiva antes da coleta, resultado, caminho e motivos de parcialidade; indicar relatório persistente.

Exit 0 para resultado útil completo ou parcial (parcial é explicitamente informado); 1 para erro operacional/sem conteúdo útil; 2 para argumento inválido conforme parser. Não interromper o cliente SSE antigo por introduzir um estado terminal parcial desconhecido. .tools/start.sh e porta 5001 permanecem compatíveis.

## Interface

Manter layout e elementos atuais sempre que adequados; adicionar opção ambos, seleção opcional de páginas internas e limites legíveis. Resumo final distingue concluída/parcial/erro, com relatório e artefatos. Campos rotulados e acessíveis por teclado; erros por campo; foco e status anunciados; exportação continua opcional. Expiração da sessão não invalida report_url nem arquivos.

Nenhuma interface nova de aceite é exigida. Apresentar “aguardando sua avaliação” em vez de afirmar aceitação.
