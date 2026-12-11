# Capture pipeline — 001-website-downloader-captura-completa

## Public invariants

A API fixa está em website_downloader/capture.py. Captura real é um colaborador; nenhum teste de contrato deve depender de Playwright, rede ou estado privado. Não mudar contratos para acomodar implementação.

### Orchestration and deadline

```text
capture_site(options, sites_dir, adapter, clock, validator=None):
  validate strict options and URL
  create UUID and private staging owned by this run
  deadline = clock() + timeout_seconds
  queue = [(initial_url, depth=0)]
  admitted = ordered unique page identities
  origin = unknown until initial final URL
  for candidate in BFS queue:
    if global deadline exhausted: stop time_limit
    if new page would exceed max_pages: record pending; stop page_limit
    for mode in (desktop,mobile) if both else selected:
      if deadline exhausted: record mode pending; stop time_limit
      snapshot = adapter.capture(url, mode, remaining_seconds)
      persist useful snapshot and original resources immediately
      account issues, redirect scope, frame tree and dependencies
      if initial: bind origin to its final origin
      if deadline exhausted after a useful return: retain it, stop time_limit
    discover links in stable DOM order and enqueue allowed identities
  transform only copies; infer styles/tokens separately
  if validator provided and budget remains: run its offline verification
  else: record validation.not_run and partial
  classify from useful content, missing items, limits and validation
  persist report with acceptance.pending
  publish exclusively if useful; otherwise persist error diagnostic only
  return CaptureResult
```

max_pages conta URLs admitidas, não modos, frames, recursos ou estados. O modo both compartilha o mesmo relógio e os mesmos limites. Filas devem distinguir “não alcançado” de “não aplicável”. Se várias causas ocorrerem, stop_reason é a primeira interrupção efetiva; todas as causas ficam em issues/pending.

Orçamento é monotônico e global, incluindo coleta e verificações planejadas; depois dele só finalizar arquivos/diagnóstico, sem novos acessos à origem. O adaptador real usa operações assíncronas canceláveis, timeouts derivados do saldo e fechamento de contexto no cancelamento. Nenhum fallback requests sem timeout/saldo nem espera infinita. A interface síncrona externa permanece; asyncio.run fica encapsulado no adaptador em threads/CLI síncronos.

### URL identity and traversal

- Normalizar esquema/host, porta padrão e segmentos dot; manter distinção de caminho, barra final e parâmetros. Não ordenar/remover query arbitrariamente, pois pode alterar semântica.
- Resolver links usando base do documento e URL final; somente HTTP/HTTPS; mesma origem da entrada final para páginas. Recursos de CDN necessários podem ser adquiridos, mas não viram páginas do crawl.
- Fragmento que aponta a ID existente é âncora local: preservar na navegação, sem nova página. Rotas hash não resolvidas como IDs são estados de navegação: capturar quando suportado e relatar limitação quando não; não descartar silenciosamente como duplicata.
- Profundidade inicial zero; links diretos um. Registrar candidatos excluídos por profundidade e páginas extras conhecidas por limite; não tratar link externo fora de escopo como falha de recurso.
- Em páginas posteriores, impedir redirecionamentos de navegação para outra origem e registrar destino recusado. Um redirect da entrada define a origem final, não libera outros domínios.
- Reescrever links para destino local apenas quando a página/modo foi obtida. Preservar URL absoluta e fragmento dos destinos não capturados, com diagnóstico; não usar # como substituição geral.

### Frames, readiness and scrolling

Capturar a árvore inteira relevante; o wrapper continua existindo. Cada frame tem parent_id, URL, base document.baseURI e localização do host no pai (ID confiável ou caminho estrutural gerado). Nunca selecionar pelo primeiro frame ou por tamanho do HTML.

Para srcdoc, guardar atributo original como raw e ler DOM renderizado do frame. No offline, remover srcdoc do host e apontar src para o documento renderizado/adaptado local. Preservar frames inacessíveis como representações/limitações explícitas; screenshot não equivale a HTML extraído.

Prontidão combina documento pronto, fontes/imagens concluídas ou com erro e estabilidade de geometria/conteúdo em amostras consecutivas. Não depender de networkidle: conexões permanentes não podem impedir conclusão. Rolar documento, containers reconhecidos e frames sem destruir bibliotecas do site como regra global. Limites de rolagem/instabilidade precisam constar no relatório. Guardar checkpoints de conteúdo virtualizado observado; quando a estrutura total não puder ser reconstruída, registrar lacuna em vez de afirmar cobertura integral.

### Isolated states

Capturar initial antes de explorar controles. Identificar controles por semântica e comportamento visual reconhecido. Criar no máximo max_states estados adicionais por página/modo (20 por padrão); itens extras conhecidos geram state_limit e parcialidade.

Cada estado começa de uma referência recarregada no mesmo perfil ou de restauração comprovada, executa uma única ação identificada, espera estabilização limitada e salva documentos/screenshot/estilos. Não testar combinações arbitrárias. Interceptar submit e navegações/ações de negócio; não clicar em controles sem classificação segura como interação visual. Não usar listas de palavras como única garantia de ausência de efeitos.

Hover não se aplica a mobile sem esse recurso. Foco é capturado por comportamento observável. Elementos não reconhecidos ou inacessíveis são relatados, não contados como sucesso.

### Resource and CSS preservation

Gravar corpos em disco progressivamente, sem manter todos em network_resources. Para corpos grandes, ResourceSnapshot ganha body_path opcional em T023; o serviço mantém o contexto do adaptador aberto até capture_site concluir a persistência. Não retornar referência a arquivo temporário já removido. Recursos deduplicados por corpo bruto, com versões por URL/contexto. Respostas de erro e falhas têm registro, não exceções engolidas silenciosamente. Recursos reconhecidos como usados incluem CSS, imports, fontes, imagens, srcset, pseudo-elementos e estilos dinâmicos; pedidos alheios ao estado visual não determinam falsa incompletude.

Reescrita usa a base de cada documento/folha e uma fila de dependências com visited e deadline; CSS parseado por tokens mantém ordem e escopo. Detectar ciclos de @import e erros de parsing. Body raw e rendered não são formatados, tokenizados nem alterados. Toda alteração pertence à cópia offline e recebe motivo.

Estilos de CSSOM/adoptedStyleSheets e shadow roots abertos são lidos no navegador quando acessíveis e preservados em cópia serializada; CSS cross-origin inacessível por CSSOM pode ter corpo capturado na rede. Se ambos falharem, reportar. Canvas vira imagem quando exportável, ou recorte visual de screenshot; informar que não é estrutura editável. Manter screenshots integrais mesmo quando o recorte não for viável.

### Classification and offline verification

- error: nenhuma referência útil da origem; relatório persistente fora dos sites úteis. Página vazia/erro/bloqueio sozinha não é sucesso.
- partial: há referência útil, porém faltas detectadas, limite alcançado, contexto/modo não obtido, validação pendente por orçamento ou diferença visual sem explicação.
- complete: não há lacunas detectadas dentro do escopo declarado e as verificações previstas terminaram; nunca significa “tudo que o site pode mostrar”.
- acceptance.pending em todos os casos; o usuário decide o aceite no mecanismo do projeto.

Validação abre os arquivos por servidor HTTP local isolado, sem expor a interface de gerenciamento nessa origem. Bloquear qualquer pedido que não pertença ao servidor local da captura, inclusive service workers; não liberar localhost arbitrário como dependência. Inspecionar requests e respostas/console, usar o mesmo viewport e perfil, comparar cada estado com sua referência. Dimensões distintas são divergência; animações/conteúdo variável geram regiões/condições não comparáveis documentadas. Diferença por pixel é diagnóstico, não limiar de aceite.

Relatório final é gravado atomicamente, e só depois o resultado terminal é exposto. Leitores ignoram .publishing. Erros de publicação não autorizam remover dados anteriores.

## Limits of contract proof

C1-C5 verificam persistência, reescrita de observações fornecidas, concorrência, classificação, orçamento e crawl pela API pública. Os contratos omitem o validador: validation.not_run é parcial, sem rede/navegador oculto; o serviço produtivo fornece o validador real. O fixture fornece DOM já renderizado: C2 não prova execução de JavaScript, descoberta de frames ou rolagem reais. Essas provas exigem testes de integração com Chromium em tests/test_browser_capture.py e E2E local de Polish. Não substituir esses testes por mocks.
