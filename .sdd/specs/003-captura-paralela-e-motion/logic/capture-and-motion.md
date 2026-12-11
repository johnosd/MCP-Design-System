# Regras que o executor não deve reinventar

## Scheduler e browser

CaptureScheduler.run(operation,on_state): notificar queued, aguardar vaga,
notificar running, executar operação, liberar em finally. Contadores sob lock;
callback não pode vazar vaga se falhar. O scheduler não conhece DOM, Flask ou disco.
Process_download inicia o prazo de aquisição só depois de adquirir a vaga.

BrowserSession(factory) agrega inicialização concorrente em uma única task,
retorna o browser enquanto aberta e fecha uma vez. Após close, get deve falhar;
falha/cancelamento da factory não deixa browser parcial sem dono. No adaptador,
um asyncio.Runner mantém o loop entre capture calls. Não mover Playwright entre
threads. Fechar contexto em cada URL/modo e browser/Playwright/Runner ao fechar
adaptador. Não cancelar a restauração de estado para ganhar benchmark.

## Observar

Instalar instrumentação junto de INSTRUMENT antes de navegar, incluindo frames
srcdoc criados depois. Não executar código capturado como instrução ao agente.
Identificar alvos com marcadores próprios da cópia de referência e reunir
keyframes/tempos de efeitos nativos e runtime. Manter histórico limitado de
entradas que terminam antes do checkpoint; observar scroll no frame responsável.

Normalizar por frame/alvo/efeito/gatilho sem fundir estados distintos. Uma coleta
em document principal não comprova ausência de animação em frame. Presença de
library/script/RAF não comprova movimento executado. Casos inacessíveis são lacunas.

## Normalizar e persistir

build_motion_bundle conserva apenas campos conhecidos e JSON estrito. Normalizar
iterations Infinity como infinite e offsets pelo computedOffset quando necessário.
Recusar conteúdo executável e propriedades não suportadas; preservar motivo.
Canvas/3D sem replay ganha evidence_only. Não converter status para reproduced
na aquisição ou porque o candidato possui keyframes.

Capturar sequência limitada pelo menor valor entre janela configurada e saldo.
Cada imagem inclui frame, tempo e gatilho. Respeitar limite de bytes/frames antes
de iniciar mais trabalho. Salvar imagens e manifesto por página/modo, paths
relativos e confinados. Atualizar issues/pending quando não cumprir cobertura.

## Reproduzir e validar

Após sanitização da cópia offline, inserir somente runtime autoral e dados
normalizados. Não reativar scripts de terceiros nem handlers de negócio.
Associar candidatos ao DOM de seu frame. Evitar efeitos nativos duplicados ao
recriar os mesmos alvos. Play/pause/replay e gatilhos locais têm ações delimitadas,
sem eval/Function ou URLs recebidas como código. JSON embutido deve escapar `<`.

Movimento reduzido mostra o conteúdo final útil, sem loops ou texto retido no
estado invisível de entrada. Efeito sem correspondência equivalente mantém
evidence_only em vez de inventar o comportamento original.

Validação estática legada permanece JS-off. Validação de replay ocorre em contexto
separado, rede bloqueada, cópia sem scripts originais e somente runtime próprio.
Observar alteração das propriedades/tempo alvo offline e erros; execução do
runtime sozinha não prova replay. Registrar classe/evidência testada. Manter
diferenças temporais separadas de recursos ausentes/conteúdo perdido. Toda saída
continua aguardando aceite humano.
