# Logic — extração determinística

Interface travada: api.generate_design_system e protocolos LocalInspector/PackageValidator. Código de produção será separado em source.py, inspect.py, extract.py, render.py, validation.py e publication.py. Os cinco contratos não executam browser: usam colaboradores públicos sintéticos; E2E cobre a implementação real.

## Pipeline e prazo

```text
validar opções e raízes sem sobreposição/reparse traversal
resolver entrada/identidade, inventário limitado e fingerprint
abrir publisher.transaction(site_key): recuperar journal e manter lock de SO
  para contextos ordenados (página,modo,estado,documento):
    verificar saldo/limites
    ler evidências originais do contexto quando existirem
    inspecionar cópia sanitizada com recursos exclusivamente locais
    extrair declarações e observações, exemplos e dependências
    persistir checkpoints coerentes da nova saída em cache
  construir catálogo, exports e relatório coerentes
  se não houver fundamento ou exemplo útil: diagnóstico error, não publicar
  validar pacote com colaborador e saldo restante
  classificar qualidade sem converter ausência de validação em passed
  tx.publish(package, generated_files=...)
retornar destino estável ou diagnóstico fora de original/
```

Deadline cooperativo único. Checkpoints apenas entre unidades de trabalho limitadas; parsing lê no máximo 64 MiB por arquivo por default. Chromium usa timeout pelo saldo, tarefa/response pendente cancelada e browser fechado em finally. Após prazo, não inspecionar documento novo; finalizar pacote coerente parcial ou retornar erro. Publicação/rollback pode levar I/O adicional e deve continuar reportando etapa, não inventar conclusão no limite de 300s.

Não consumir analysis/tokens.json antigo como observed nem carregar duplicatas de styles já embutidas no relatório. Inventário registra somente o que foi realmente lido; SHA256 por streaming. Processar/copiar assets um a um, deduplicar por bytes e nunca agregar todos os corpos em RAM.

## Fonte moderna e legada

Moderna: validar schema_version e paths do capture-report.json; percorrer estados com documentos disponíveis, inclusive estado failed com HTML útil, marcando sua limitação. Usar offline/visual para aparência, rendered para rastrear observação original. Modos são os realmente presentes, não options.mode solicitado. Estado desconhecido não vira initial capturado por suposição.

Legada: priorizar index.html, depois HTMLs locais únicos ordenados; excluir catálogos design-system*.html e outros artefatos gerados da entrada. CSS/data/assets apenas referenciados; não executar JS. mode=unknown e viewport local explicitamente reconstruído quando inexistente. Sem URL confiável, a UI pede site_url; não identificar pelo texto “Netflix”. Relatório inválido ou arquivo grande: registrar limitação e fallback legado apenas se houver material útil.

Nunca seguir arquivos/link/junction para fora da raiz autorizada. Bloquear leitura de scripts como dependência executável. Inventário não inclui .cache/, node_modules/, outras capturas ou design systems do acervo.

## Declaração não é observação

1. tinycss2 preserva scope de @media/@supports/@container/@layer, seletor, ordem, important, custom property e linha/coluna.
2. Evidência declared descreve o arquivo, não prova uso. Arquivo CSS pode conter .unused inexistente no DOM.
3. Observed descreve o registro da captura original, incluindo página/modo/estado/frame e pseudo. Nunca aplicar tag@index ao DOM transformado.
4. Associação a elemento: id único no rendered correspondente ou caminho estrutural comprovado por confronto dos dois DOMs. Em dúvida, context_only e evidência permanece consultável em vez de escolher um elemento parecido.
5. Local_computed vem da cópia sanitizada. Não sobrescrever observed com esta medição nem chamar uma viewport reconstruída de mobile observado.
6. Inferred organiza valores com referência a evidências. Frequência conta elementos/contextos distintos; repetir estados não promove um valor a cor principal.

Tokens: ordenar entradas; IDs por kind/propriedade/valor serializado/escopo/contexto/evidência estável. Conservar raw_value. Não converter unidades responsivas para escala inventada nem fundir variáveis iguais de frames diferentes. Gerar CSS pela mesma lista usada em JSON; cada css_name é único, sem colisões entre origem e documentação.

## Reconhecimento de exemplares

Regra determinística mínima:
- button, a, input, textarea, select e roles correspondentes -> candidatos semânticos;
- role=tab/menu e relações aria-controls existentes -> famílias e variantes identificadas;
- details/summary -> accordion encontrado; nenhuma ação é executada nesta fase;
- article e agrupamentos repetidos com estrutura verificável -> candidato a card, sempre rotulado por regra;
- hero explícito por id/classe/role ou primeiro bloco que contenha h1 e conteúdo de destaque verificável -> exemplar de layout, não redesign;
- containers/grids/split: registrar padrões medidos/declarados que existam, sem inventar breakpoint.

Idempotência: seleção ordenada por contexto e caminho DOM; limite de exemplares global explícito. Mesmo seletor em estados/modos diferentes produz instâncias distintas. Agrupar visualmente só com associação segura; não parear apenas pela cor.

Isolamento: preservar fragmento e ancestrais necessários com classes/layout; reutilizar CSS local pertinente e estado visual já materializado. Se seletor posicional/herança inviabilizar isolamento, ampliar para full_context e explicar. Não reconstruir “botão equivalente” por adivinhação. Screenshot e canvas são visual_only quando não editáveis.

## Neutralização e dependências

Sanitização específica antes de medir e antes de publicar. offline.rewrite_html não basta: mantém links externos, recursos ausentes e iframe não mapeado, e usa onsubmit. Reusar somente o walker CSS e utilitários que sejam compatíveis.

Remover scripts/event handlers, base, refresh, preload/prefetch/conexões, object/embed e conteúdo ativo não necessário. Transformar formulários em contêineres inertes preservando apresentação; retirar ações, href de navegação e atributos formaction/target perigosos. Preservar referências locais de imagem/estilo e SVG necessárias com URLs verificadas. Sem handlers para “desativar” ações: não deve haver scripts do site.

CSS: resolver URL com base original/final correta e contexto. Seguir @import local com cycle guard e limite; imagens/fontes passam pelo mesmo resolvedor. HTTP/HTTPS/file/blob remotos não mapeados são retirados da cópia com missing_dependency; não requisitar para descobrir. Recursos gerados usam ds-assets/<hash>, sem colisão com assets/ antigo.

Browser virtual: handler de context.route faz fulfill apenas do prefixo local sintético e mapeia URL decodificada a arquivo confinado; não continua requisições reais. Recusa redirects, caminhos duplamente codificados e protocolos não autorizados. Contexto sem scripts e SW; nenhuma interação com os controles.

## Catálogo e validação

Catálogo estático, headings/âncoras acessíveis e metadados escapados. Identidade da documentação usa valores observados/locais selecionados por regra declarada; amostras vêm da fonte. Hero aparece em preview isolado e também de forma textual identificável no catálogo para navegação/leitura; seus assets reais ficam locais. Não usar screenshots como “código HTML” de componentes.

Amostras lado a lado em frames sandbox sem scripts/same-origin; preservar proporção/viewport conhecida. Export HTML usa CSS externo relativo e depende somente do próprio pacote. Fontes data URI em folha compartilhada são transformação documentada.

Validador real: reabrir pacote com rede externa bloqueada e JS original ausente; inspecionar arquivos faltantes, erros, fontes e links de artefatos. Comparar screenshots de amostras com referências geradas localmente no mesmo contexto, e com screenshot original somente se o recorte/associação for verificável. Sem comparação válida, not_run/partial, nunca fidelidade aprovada por existência do arquivo. Imagens variáveis e animações são declaradas.

Useful = ao menos um fundamento verificável ou exemplo HTML/CSS utilizável; catálogo com apenas placeholders não conta. Entrada partial, lacunas, limites atingidos ou validação incompleta tornam saída partial. Error sem pacote útil preserva resultado anterior. Aceite sempre pending.
