# Lógica — motion, demonstração e validação

## Orçamento e observação

Manter limites003 por página/modo: 3s/6 PNG/16MiB por padrão, globais para observação temporal extra daquela página/modo, não reiniciados por estado. Inventariar candidatos antes de alocar sequência. Reservar1/3 da janela/frames para load se houver ações elegíveis; repartir saldo por famílias/gatilhos/frame em rodízio. Execução, R-008: uma sequência exige no mínimo duas imagens do mesmo contexto; para canvas/mídia e limites configurados abaixo de seis imagens, esse mínimo precede a fração de imagens, mantendo o teto global e a fração de tempo. Contextos não alcançados ficam com lacuna; não dividir uma sequência entre frames como se fosse válida. Não consumir a primeira janela inteira antes de descobrir ações.

Instalar observer desde navegação. Metadados nativos podem ser observados sem esperar uma janela completa. Antes de agir, abrir action ID e registrar modalidade/disparador; capturar fase inicial com dados/vista já disponíveis; amostrar propriedades e PNGs durante a janela alocada; registrar repouso se observado. Compartilhar PNG já existente por referência evita cópia física, mas seu instante/fase original nunca é rebatizado como outra evidência.

Limites auxiliares iniciais: até128 registros declarativos por página/modo, até120 keyframes ou amostras por efeito e64 alvos de mutação observados por documento, com rodízio de diversidade antes do corte. Esses números reutilizam limites já existentes; orçamento de arquivos/tempo global continua soberano. Se o limite impedir fases mínimas, classificar a insuficiência. Alterar distribuição não significa descartar a proveniência dos registros preteridos.

`build_action_motion` recebe ação explícita; trigger conhecido vem dela, não de focus/mouseover incidental. Só associar observações novas ou alteradas no escopo temporal/contextual da ação; excluir históricos de load repetidos da recarga. `target_ref` e `trigger.element_ref` permanecem separados. Sem action ID causal, usar inferência temporal identificada ou `unknown`, nunca afirmar causalidade apenas pela janela de600ms atual.

## Replay e classificação

Reutilizar whitelist e sanitização de `motion.py`, acrescentando click, relação de alvo, pseudo, SVG strokeDashoffset, endDelay e iterationStart. Valores JSON devem ser finitos; código/funções/URLs executáveis/campos source_script não entram na derivação. Não modificar retorno legado003 quando não houver evidência004. Runtimev2 compila dados permitidos, não interpreta código.

Casos mínimos suportados: opacity/transform nativos; hover/foco/clique com alvo separado; entrada/reversão simples; loop; `::before`/`::after` com opacity/transform; SVG path/circle com strokeDashoffset. SVG defs/dependências e conteúdo de pseudo são preservados. Composição aditiva, timeline contínua não equivalente, script/canvas/mídia: evidence_only; guardar tipo/progresso/amostras disponíveis. Aproximação futura não é necessária ao mínimo, mas, se produzida, tem status próprio e erro medido, jamais `reproduced` por suposição.

Normalização identifica candidato; só validação real pode marcar `reproduced`. Duas imagens diferentes provam mudança visual, não a propriedade ou o algoritmo que a causou. Duas imagens iguais retornam `no_change_verified`, uma retorna `insufficient_frames`.

## Demonstração no gerador

Consumir descriptor verificado; selecionar exemplo pela identidade/observação do componente, não só CSS declarado. Gerar `motion.html` com wrapper próprio, controles fora de fragmento sanitizado/inert, dados JSON e script fixo inline autoral. O catálogo raiz não precisa de JS e mostra iframe `sandbox="allow-scripts"` com controles internos, nunca `allow-same-origin`. Estados estáticos antigos continuam sem script. Gerar pelo menos exemplo estático ligado por `[data-motion-static]` e link de evidência.

Antes de publicar, verificar caminhos, papel do documento e hash do runtime esperado pela instalação; não confiar em papel fornecido pelo site. Endpoint antigo continua CSP `script-src 'none'`, exceto HTML novo cuja integridade/papel/hash tenham sido verificados. Sua CSP: `sandbox allow-scripts; default-src 'none'; script-src 'sha256-<runtime>'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self' data:; connect-src 'none'; object-src 'none'; form-action 'none'; base-uri 'none'`. Acrescentar meta com restrições compatíveis para exportação HTTP; sandbox no iframe e resposta é obrigatório na aplicação. Não usar eval, handlers inline, fetch do runtime ou mensagens externas para executar dados.

Controles: play/pause/replay/reduce; teclado nativo, foco visível e labels. Reduced motion mantém a fase de repouso visível sem reter estilo que bloqueie hover nativo. Quando demonstração ativa uma interação documentada, informa o gatilho original; não promete menu/aplicação operacionais. Pacote portátil usa servidor HTTP local, recursos relativos e fontes embutidas quando necessário.

## Verificação regional/temporal

Registrar fonte por região de componente e por checkpoints de containers internos. Regiões início/meio/fim são escolhas de cobertura com lacunas se orçamento não alcançar; não esticar screenshot externa para fingir frame inteiro. Associar referência, viewport, scroll e fase. Dimensões diferentes permanecem diferenças, nunca redimensionar para esconder.

Comparação estática mantém caminho JS-off. Validação temporal em contexto separado JS-on autoral, rede bloqueada, compara alvo/gatilho, geometria, fases amostradas e repouso. Para mínimos controlados: comparar tempos normalizados0/0,5/1, duração/delay/iterações/direção compatíveis, tolerância de timing `max(50ms,10% da duração)` e propriedades numéricas até0,02 para opacity/1px para geometria; cor até1 unidade/canal. Limiares técnicos não são aceite universal. Trajetória SVG/pseudo usa propriedade correspondente. Quando não houver referências comparáveis ou região observada, `unverified`, sem promover por interpolação.

Ambiente real com variação temporal deve registrar medida/erro e configuração, mantendo divergência auditável. Fontes/assets ausentes nunca são mascarados como região animada. Erro por categoria conserva resultado global parcial e aceite humano pendente.
