# Lógica — restauração e identidade

## Máquina de estados

`acquire -> record_baseline -> discover -> restoring -> resolve -> exploring -> observe -> persist`. Mudanças de fase são explícitas e compartilhadas entre guard de rede, observador de movimento e port. O guard de redirects CDP atual continua soberano em documentos. Fase não é inferida pela existência de `page.goto`.

1. Na aquisição inicial, registrar respostas obtidas e condições de leitura no ledger privado do contexto. Seguir fronteiras existentes; não ampliar origem ou permissões.
2. Na restauração, carregar documento inicial e servir apenas dados bootstrap GET/HEAD observados com chave contextual única. Unknown xhr/fetch, ping, POST/PUT/PATCH/DELETE, WebSocket e novos serviços são abortados; não tentar resolver unknown com acesso externo. Respostas estáticas registradas podem ser reaproveitadas sob a mesma política de versão.
3. Aguardar presença do documento/frame esperado e alvo até deadline, além de fontes/imagens necessárias. Shell útil não equivale a frame pronto. Guardar por que e quanto se esperou.
4. Reencontrar frame por assinatura de origem/base, ancestral e host, sem índice como identidade. Frame ambíguo fica pendente.
5. Resolver nó por evidências normalizadas. Aplicar somente ação previamente classificada segura; fase exploring bloqueia serviços mesmo GET. Observer recebe action ID antes da ação, para não confundir focus incidental com causa.
6. Observar, persistir derivação e voltar à referência para outra ação. Nunca executar handlers originais no resultado offline.

`restore_state` deve usar o port async injetável definido no stub. Port real fica em `browser_capture.py`/novo `browser_state.py`; a política e o matching não dependem de Playwright. Callback de policy é síncrono, sem I/O de rede; bytes locais/temporários já registrados podem ser carregados pelo port.

## Matching conservador

```text
reference groups = group by (frame_key, fingerprint)
current groups = group by (frame_key, fingerprint)
for each reference node sorted by ref:
    if both groups contain exactly one node:
        emit verified(reference_ref,current_ref)
    else if current group empty:
        emit missing(reference_ref,None)
    else:
        emit ambiguous(reference_ref,None)
```

Criar fingerprint com tag/role/nome acessível, âncoras de ancestrais e atributos estáveis permitidos. Não incluir número da posição, texto dinâmico arbitrário ou UUID efêmero como única âncora. ID DOM é evidência auxiliar e só quando único no documento/frame. Assinaturas clonadas continuam ambíguas; não desempatar por primeira ocorrência ou proximidade visual. Nomes não são globais entre frames e páginas.

Matching de família é processo separado baseado em estrutura/estilo; não autoriza reutilizar identidade/ação. Não assumir mesmo nó em desktop/mobile se a estrutura da navegação muda. Relações inferidas ficam `context_only` com regra/confiança.

## Repetições e limites

No máximo duas falhas consecutivas de restauração com mesma assinatura `(frame_key,cause)` sem nova evidência antes de abrir circuito para ações dependentes daquele frame. Outros frames independentes podem continuar. Esse limite técnico não aumenta max_states; ações restantes ganham pending `restoration_repeated_failure` e denominadores preservados. Deadline global interrompe qualquer fase, devolvendo checkpoints úteis; não limpar artefatos já preservados.

## Readiness e invalidação

Manter fallback integral atual. Acrescentar versão de mutação observada por documento, fontes/imagens, geometria e frame esperado; dois sinais sem mudança não provam término de animação. Estado temporal tem janela própria. Classe/estilo em ancestral, stylesheet/condição CSS alterada, mudança de viewport/fontes e inserção estrutural invalidam a região descendente relevante; incerteza invalida documento inteiro. Um cache de computed styles nunca é aceito como observação nova sem validar a versão de origem.

Descoberta percorre regras acessíveis recursivamente, respeita condição ativa, Shadow DOM aberto e controles/cards com efeito relevante. Seleção usa rodízio determinístico entre `(kind,action,family)` e depois contextos, com preferência por diferença comprovada; foco repetido de links não ocupa todas as vagas antes de outra família. Forms, submit e controles não classificados continuam sem clique exploratório. Estados disabled são observados, não habilitados.
