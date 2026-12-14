# MCP Design System

Acervo de sites e design systems com Website Downloader incorporado. O projeto original em `J:\Website-Downloader` permanece independente.

## Preparar e iniciar

Requer Python 3.12+, [uv](https://docs.astral.sh/uv/) e Chromium. Node/npm é opcional para os atalhos.

```powershell
cd "J:\MCP Design System"
uv sync --locked
uv run --locked python -m playwright install chromium
npm start
```

Abra **http://127.0.0.1:5001**. No Git Bash, `bash .tools/start.sh` inicia o serviço e abre a página, inclusive quando chamado por caminho absoluto de outra pasta. `OPEN_BROWSER=0 bash .tools/start.sh` inicia somente o servidor.

No Windows, a porta do servidor tem uso exclusivo: uma segunda inicialização é recusada, com orientação para encerrar a instância anterior. Isso evita que um processo antigo continue atendendo após um novo start. Para reiniciar, encerre o servidor no terminal original e inicie novamente; fechar a aba do navegador não encerra o servidor.

## Capturar

```powershell
npm run download -- https://exemplo.com
npm run download -- https://exemplo.com --mode mobile --device-name "iPhone 13"
npm run download -- https://exemplo.com --mode both --include-internal --max-pages 5 --max-depth 1 --timeout-seconds 600 --max-states 20
# Sem npm:
uv run --locked python -m website_downloader https://exemplo.com
```

Na aba **Sites**, informe a URL e clique em **Baixar site**. Modo, limites e demais padrões ficam em **Configurações**, persistem entre reinícios e podem ser restaurados. O padrão é **desktop e uma página**, sem percorrer links internos. A expansão é opcional, restrita à origem final da página inicial. Os limites iniciais são **5 páginas / profundidade 1 / 600 segundos**, compartilhados entre desktop e mobile. Há até 20 estados adicionais por página e modo; todos os limites podem ser alterados em Configurações antes de iniciar. Mobile é emulação Chromium.

A captura gera uma referência visual, com estados separados e estilos observados. Menus com painel reconhecido, abas, accordions, dropdowns, hover e foco são explorados individualmente a partir da referência restaurada. Formulários e controles de ação não classificados são ignorados; não é exigido que a cópia continue interativa.

A interface permite **duas extrações simultâneas** em abas distintas, pelo link **Abrir outra captura em uma nova aba**, em **Detalhes da captura**. Solicitações adicionais aguardam vaga. A espera não consome o prazo de coleta; o progresso distingue espera, execução e capacidade. O limite de duas operações vale por instância web. Dentro de cada captura, o grau padrão é **3**, configurável de **1 a 6** em Configurações ou com `--parallelism`; **1** usa o caminho sequencial. Há teto compartilhado de seis contextos de aquisição no processo, com redução do grau efetivo quando necessário, registrada em `performance.counters.parallelism_effective`. Processos CLI separados não compartilham esse semáforo.

A saída permanece em `sites/<nome>/`. Nomes repetidos recebem `-2`, `-3` etc.; mobile usa `-mobile` e ambos usam `-both`. O destino independe do diretório de execução. Exportar ZIP preserva os arquivos.

## Gerenciar o acervo

A aba **Sites** lista capturas novas e antigas, com origem, qualidade, tamanho e ações de abrir, exportar ZIP, reprocessar, complementar, gerar, recapturar e excluir. Capturas antigas sem origem permitem informar a URL, sem editar seus arquivos. Publicações interrompidas aparecem como incompletas e permitem somente exclusão.

Cada site mostra **Abrir URL**, **Abrir site baixado**, **Baixar novamente** e **Gerar design system**. Quando já existe um catálogo, a geração passa a **Recriar design system**, substituindo o catálogo do mesmo site; há também um atalho para abri-lo. Exportação, relatórios, operações avançadas e exclusão ficam em **Mais**. A lista começa com seis itens: use a busca por nome/endereço ou **Mostrar mais** para encontrar os outros. Em **Design systems**, abrir e recriar o catálogo também são ações diretas; o formulário aparece ao escolher **Gerar novo design system**.

Recaptura e geração mostram um **spinner no botão do próprio site**, com indicação de início, fila ou execução. A lista continua aberta durante o processamento. **Clique no spinner para abrir os logs daquele site**. O andamento é recuperado após recarregar a página e também pode ser consultado em outra aba. Ao terminar ou falhar, o botão volta a permitir a ação.

**Recapturar** reutiliza as opções da captura e o grau de paralelismo atual. Preserva a anterior até obter uma nova saída útil; então substitui a pasta com o mesmo nome, mesmo se a qualidade for parcial. Erro ou interrupção preserva a anterior. **Excluir** pede confirmação e apaga definitivamente; a opção de apagar os design systems vinculados começa desmarcada. Itens em uso por operações web ou CLI são protegidos por travas.

A aba **Design systems** reúne gerados, antigos e compostos, com vínculo à captura quando conhecido. Permite abrir, gerar, regerar e excluir. Uma regeneração que substitua um catálogo manual pede confirmação adicional. Ações e arquivos são confinados ao acervo. Conteúdo capturado abre em sandbox, separado das ações da aplicação.

Uma área de atividade permanece nas três abas e mostra **Iniciando**, **Na fila**, **Em andamento**, **Concluída**, **Concluída com limitações**, **Não concluída**, **Cancelada** ou **Interrompida**, com a etapa e o tempo decorrido. A barra é indeterminada: não estima porcentagem nem prazo de término. **Reconectando** significa que o resultado ainda não foi confirmado. O andamento principal continua após recarregar a mesma aba; **Ver detalhes** abre os logs da operação. Histórico e informações técnicas começam recolhidos. **Em uso** num item indica uma trava; não é prova de que uma captura está em execução. Marcadores persistentes identificam operações interrompidas após reinício; a memória de sessão e os logs detalhados não são um histórico permanente.

Os padrões ficam em `app-settings.json` (local, ignorado pelo Git). Valores inválidos são recusados; arquivo corrompido é preservado e gera aviso. Restaurar padrões não apaga o acervo.

## Criar uma versão com Claude

Em um design system ligado a uma captura, abra **Ações → Gerar versão do Claude**. Requer Claude Code local autenticado, versão **2.1.248 ou mais nova**, sem chave de API. A interface verifica disponibilidade e pede consentimento antes do primeiro envio, explicando as referências enviadas e o consumo do plano. Há uma execução por vez, com andamento, limite de tempo e cancelamento.

O app prepara cópias limitadas do catálogo, tokens, captura, imagens e recursos locais. Se a origem responder, o próprio app coleta também uma referência ao vivo com estados seguros e imagens antes/depois. O Claude trabalha em sua pasta isolada, sem ferramenta própria de rede, com conteúdo de páginas tratado como dado. Uma origem indisponível não impede a geração.

A versão fica separada em `design-system/claude/<id>/`, com `design-system.html`, `changes.md` e relatório. O app valida offline as seções, arquivos locais e largura em 390/1440 px; informa contraste insuficiente e famílias ausentes como avisos. Somente o runtime autoral fornece abas, diálogo, menu e aviso; JavaScript escrito pelo Claude é recusado. A captura e o catálogo automático são preservados. Erro/cancelamento mantém a versão anterior. Regerar o automático marca a versão existente como baseada em geração anterior.

Abra original e versão lado a lado e avalie os avisos. Validação automática não comprova que ficou melhor: o aceite visual é do usuário. Esse fluxo é independente do refinamento reversível pela skill `design-system-refine`, que continua sem chamar uma API de LLM.

As rotas de gestão incluem `/api/library/sites`, `/api/library/design-systems`, `/api/settings`, `/api/operations`, `/api/claude/status` e `/api/claude/design-systems/<id>`. Operações Claude têm status, eventos SSE e cancelamento em `/api/claude/operations/<id>`. Arquivos são servidos em `/library-files/...`; o ZIP legado está disponível também para capturas sem relatório. Veja o [contrato HTTP da 006](.sdd/specs/006-gestao-web-claude/contracts/web-api.md).

## Artefatos e qualidade

| Caminho na captura | Conteúdo |
| --- | --- |
| `index.html`, `assets/` | Entrada offline com conteúdo real e recursos locais. |
| `capture.json` | Origem, modo, data, ID e qualidade. |
| `capture-report.json` | Configuração, páginas/frames/estados, recursos, transformações, lacunas e validação. |
| `originals/` | Bytes recebidos, separados das transformações; hashes dos recursos no relatório. |
| `rendered/` | DOM renderizado antes da adaptação offline. |
| `visual/` | Serialização visual separada de Shadow DOM aberto, CSSOM e canvas. |
| `pages/<página>/<modo>/<estado>/` | Documentos offline e frames de cada estado. |
| `screenshots/` | Referência, reabertura offline e diferenças por contexto. |
| `analysis/styles.json` | Estilos computados e pseudo-elementos, com proveniência. |
| `analysis/tokens.json` | Agrupamentos inferidos; não substituem valores no CSS. |
| `checkpoints/` | Conteúdo observado durante rolagem quando necessário. |
| `motion/<página>/<modo>/manifest.json` | Efeitos por frame/alvo/gatilho, tempos, classificação e verificação de replay. |
| `motion/<página>/<modo>/index.html`, `f*.png` | Preview com play/pause/reinício/menos movimento e sequência temporal contextual. |

A validação estática continua com JavaScript desativado. O replay usa outro contexto, com somente o runtime autoral, e verifica gatilho local e mudança real de propriedades. A validação reabre os arquivos em servidor HTTP isolado e bloqueia solicitações externas e service workers. Compara screenshots no mesmo perfil, sem redimensionar para esconder diferenças nem impor nota de aceite.

- **complete:** nenhuma lacuna detectada no escopo declarado e verificações previstas concluídas.
- **partial:** conteúdo útil preservado, com diferenças, ausências, limites ou verificação pendente.
- **error:** nenhum conteúdo útil; diagnóstico em `.cache/website-downloader/reports/<ID>/capture-report.json`, sem publicar site utilizável.

O relatório sempre mantém **aceite pendente do usuário**. Fontes/imagens inacessíveis, estados não reconhecidos, animações, virtualização e Shadow DOM fechado podem limitar a captura. Canvas é uma representação visual identificada, por exportação ou screenshot, não HTML editável. Rotas por hash sem âncora são relatadas; queries são preservadas. Nenhum mecanismo contorna login ou bloqueios.

## Movimento e desempenho

Por padrão, a captura observa CSS Animations, transições e Web Animations desde a navegação, incluindo frames/srcdoc e rolagem interna. Recria candidatos compatíveis na cópia sanitizada, usando dados normalizados e um runtime local; scripts e handlers originais continuam removidos. O manifesto distingue `replay_candidate`, `reproduced`, `unverified` e `evidence_only`. `reproduced` significa gatilho local e interpolação de propriedades verificados no Chromium, sem prometer equivalência de toda a interação original.

Canvas, vídeo, mutações de estilo por script e timelines não suportadas ficam como evidência visual. Uma sequência com imagens distintas demonstra mudança observada; imagem única ou sequência idêntica não comprova animação. A captura pode perder efeitos inacessíveis ou fora dos limites, e registra essas lacunas.

Os limites padrão são **3 segundos / 6 imagens / 16 MiB por página e modo**, sujeitos ao prazo total restante. Use os controles avançados da interface ou `--motion-mode auto|off`, `--motion-seconds`, `--max-motion-frames` e `--max-motion-bytes` no CLI. Desative motion para comparar o desempenho sem o custo adicional de observação. Para rever o preview, extraia o ZIP inteiro e abra-o via servidor HTTP local; os links de artefatos na ferramenta fazem download.

O relatório inclui `performance.stages_seconds` e contadores. Etapas marcadas inclusive incluem subetapas: não some todas como durações independentes. O browser é reutilizado dentro da captura; cada URL/modo mantém contexto próprio. Estados paralelos usam lanes isoladas, com replay local e integração na ordem das ações; reescrita HTML usa processos quando há pelo menos quatro documentos, e a validação estática também pode sobrepor contextos. Tempos de trabalho podem se sobrepor; `execution_seconds` é o tempo de parede. Sites dependentes de sessionStorage, limites de taxa ou timing podem se comportar de forma diferente; grau 1 permite comparação. Medições e limites desta entrega estão na [verificação003](.sdd/specs/003-captura-paralela-e-motion/verification.md).

## API e consulta posterior

`POST /start-download` aceita `url`, `mode` (`desktop|mobile|both`), `device_name`, `include_internal`, `max_pages`, `max_depth`, `timeout_seconds`, `max_states`, `motion_mode`, `motion_seconds`, `max_motion_frames`, `max_motion_bytes` e `parallelism`. Campos ausentes usam as configurações salvas. Retorna `session_id`, `capture_id` e configuração efetiva.

`GET /status/<session_id>` preserva `processing|complete|error`; resultado útil parcial encerra o processamento como `complete`, com `quality=partial`, motivos e `report_url`. `job_phase=queued|running|finished`, `queue_wait_seconds`, `execution_elapsed_seconds` e `concurrency` complementam o progresso. SSE em `/stream/<session_id>` mantém o evento `done` com `complete|error`. O ZIP legado continua em `/download-file/<session_id>`.

Após expiração da sessão ou reinício:

- `GET /captures/<capture_id>/report`: relatório persistente.
- `GET /captures/<capture_id>/archive`: ZIP persistente de resultado útil.
- `GET /captures/<capture_id>/artifacts/<caminho-relativo>`: download de documentos, screenshots e análise, com fronteira de caminho verificada. HTML capturado não é executado na origem da interface.

Sessões em memória expiram; capturas e relatórios não têm limpeza por TTL. Apenas temporários pertencentes à execução são removidos. O CLI retorna 0 para conteúdo útil completo/parcial, 1 para erro e 2 para argumentos inválidos.

## Verificar

A rotina mantém somente os testes críticos, por descoberta normal do unittest,
sem filtros ou skips adicionais. Para alterações de interface, use os dois
smokes da jornada; os testes profundos de cada motor são executados quando essa
área mudar. Consulte [o roteiro de testes](tests/README.md) e a
[medição da limpeza](.docs/testes-criticos-2026-12-13.md).

```powershell
npm.cmd test
npm.cmd run test:download
uv run --locked python tests/smoke_web_management.py
uv run --locked python tests/smoke_design_system.py
uv run --locked python tests/smoke_component_capture.py
uv run --locked python tests/smoke_capture_motion.py
uv run --locked python tests/benchmark_parallel.py
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 001-website-downloader-captura-completa
```

A suíte usa regras sintéticas e integração Chromium local. O E2E testa UI/CLI, ambos, páginas internas, frames/estados, recursos modernos, parcial/erro, ZIP, reabertura offline e reinício real. Não acessa sites públicos. Evidências locais ficam em `.cache/website-downloader/evidence/complete/`. O roteiro detalhado está em [quickstart.md](.sdd/specs/001-website-downloader-captura-completa/quickstart.md).

`design-system/`, `sites/`, `prompts/` e o `index.html` raiz mantêm o acervo existente. Consulte a [origem do downloader](website_downloader/ORIGIN.md).

## Gerar o design system original

Após um download útil, clique em **Gerar design system desta captura**. Para uma captura anterior, use **Design system da captura**, escolha a captura salva, confira o destino e os limites e clique em **Gerar design system**. A geração é independente: não inicia outro download e não usa LLM, credenciais ou acesso ao site externo. Capturas antigas sem origem pedem uma URL apenas para identificar o destino.

O resultado fica em `design-system/original/<site>/`:

| Arquivo/pasta | Conteúdo |
| --- | --- |
| `design-system.html` | Catálogo com a identidade visível do site (tema, destaque, tipografia), componentes vivos por variante e estado, as 13 famílias-base, layout, ícones, marca e movimento. Cada item traz o selo **Extraído**, **Derivado** ou **LLM** e um link para as evidências. |
| `tokens.css`, `tokens.json` | No máximo 150 tokens, nomeados por papel (`--color-accent`, `--radius-md`…), sem valor repetido no mesmo papel; cada um com origem, evidência e, se derivado, a regra. |
| `tokens-inventory.json` | Todos os valores encontrados, com onde apareceram (opcional na publicação). |
| `evidence.html`, `catalog-model.json` | Origem, regra, contextos, limitações e HTML/CSS copiável de cada item; e o modelo que gera o catálogo (opcionais). |
| `ds-llm/layer.json` | Só existe com a camada opcional de LLM (veja abaixo). |
| `ds-components/` | Exemplos HTML/CSS com contexto e dependências locais. |
| `ds-assets/` | Recursos locais e imagens da verificação visual. |
| `generation-report.json` | Evidências, hashes, contextos, limitações, configuração e validação. |

**O mesmo site tem um único resultado:** uma nova saída útil, inclusive parcial, substitui a anterior. Erro mantém a anterior. Capturas de entrada e arquivos alheios à geração, como `index.html` e `assets/`, são preservados. Host normalizado ignora `www`, caminho, query, fragmento e esquema; subdomínios e portas não padrão continuam distintos. Portas/IPv6 usam um nome de pasta codificado, mostrado antes de iniciar.

Os limites iniciais, persistentes em Configurações, são 300 segundos, 80 contextos, 200 exemplos, 10.000 tokens, 512 MiB de saída, 64 MiB por arquivo de entrada, 20.000 arquivos e 2.000 elementos por documento. Podem ser alterados no painel. Logs mostram etapas, tempo e inatividade; a consulta de status continua se a conexão dos logs cair.

O catálogo mantém os contextos encontrados separados. Exemplos são cópias inertes; não reconstroem JavaScript, formulários ou serviços do site. Candidatos são classificados por regras. Valores observados na captura, declarados em CSS e medidos na cópia local têm evidências distintas; legado e associações incertas permanecem identificados. Motion é documentado a partir de declarações locais. Diferenças visuais ou limites resultam em saída parcial; não há promessa de recuperar o design system oficial.

Catálogos e relatórios publicados ficam disponíveis na lista **Design systems salvos**, inclusive após reiniciar o servidor. Os links dão acesso aos tokens e exemplos. Para reutilizar fora da ferramenta, copie a pasta inteira do resultado; os recursos são relativos e as fontes locais podem estar embutidas.

A API nova usa `/design-system-api/sources`, `/resolve`, `/generations`, `/sites` e `/design-system-files/<site_id>/<arquivo>`. Só aceita identificadores de capturas locais, não caminhos livres. Consulte [contratos HTTP](.sdd/specs/002-design-system-extracao-deterministica/contracts/design-system-api.md) e [verificação da entrega](.sdd/specs/002-design-system-extracao-deterministica/verification.md).

```powershell
uv run --locked python tests/smoke_design_system.py
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 002-design-system-extracao-deterministica
```

O E2E usa Chromium real e servidores locais em diretórios temporários; evidências em `.cache/design-system/evidence/002/`. Sites públicos e aceite humano são verificações separadas. O aceite final continua pendente do usuário.

O catálogo gerado apresenta hero e layouts reais, tipografia aplicada, paleta e medidas visuais. Valores repetidos são agrupados na apresentação; os tokens/escopos integrais permanecem nos exports. A seleção reserva espaço entre contextos e famílias de componentes. Diferenças das amostras e contextos sem exemplares continuam no relatório. A reformulação e o caso FIAP estão documentados na verificação da feature002.

### Catálogo da feature 005: limite sem LLM

- **Identidade pelo que é visto:** o tema vem do conteúdo principal visível (não da casca de hospedagem nem do `body`), e o destaque só vem de cor realmente usada. Com isso um site escuro sai escuro, mesmo com `body` branco.
- **Componentes vivos:** as famílias do site aparecem como HTML/CSS em shadow DOM, sem variantes repetidas, com hover e foco extraídos das regras locais do CSS ou, quando a captura trouxe evidências de componentes, do estado capturado na interação (a página de evidências diz qual dos dois). Quando uma amostra não reproduz o original (fidelidade abaixo do limiar), aparece a imagem de referência, com o motivo no relatório.
- **Conjunto base derivado:** botão, badge, campo, checkbox/radio/switch, abas, card, lista, tabela, modal, aviso, dropdown, vazio e loaders existem em todo catálogo. O que o site não tem é **derivado por regras** a partir da linguagem formal dele (cantos, bordas, sombras, densidade, ênfase e movimento), usando só os tokens do site, e leva o selo "Derivado". O seletor "Mostrar itens derivados" os oculta.
- **Interações próprias:** abas, modal, dropdown e aviso funcionam por teclado com um único script autoral, liberado por hash (`script-src 'sha256-…'` para catálogos novos; catálogos antigos continuam sem script). Scripts do site nunca executam.
- **Autoverificação:** antes de publicar, o gerador abre o catálogo em 1440 e 390 px, tira o que estiver vazio, quebrado ou duplicado da leitura principal, troca palcos ilegíveis e declara o que sobrar em `generation-report.json` (`quality`) e na página de evidências.
- **Limites conhecidos:** a conformidade de componentes extraídos com 4,5:1 é a do próprio site (mantida fiel e registrada); em capturas com layout absoluto, algumas amostras caem para imagem; os limiares de fidelidade foram calibrados com as quatro capturas do aceite. Detalhes e medições: [verificação da feature 005](.sdd/specs/005-gerador-ds-limite-sem-llm/verification.md).

### Camada opcional de LLM (pelo seu agente)

O projeto não chama provedor de LLM nem guarda chave. Depois do catálogo pronto, o agente que você já usa pode refinar **nomes**, **ordem das variantes**, **correções simples** e **componentes novos**, com selo "LLM", desligável por tipo e removível (a remoção devolve os bytes do catálogo original, na mesma versão do gerador). Use a skill [design-system-refine](.agents/skills/design-system-refine/SKILL.md) ou os comandos:

```powershell
uv run --locked python -m website_downloader design-system llm-export <site> [--kinds names,curation,critique,components]
uv run --locked python -m website_downloader design-system llm-apply <site> <resposta.json>
uv run --locked python -m website_downloader design-system llm-toggle <site> --kind names --off
uv run --locked python -m website_downloader design-system llm-remove <site>
```

O `llm-export` avisa que o agente escolhido poderá enviar o pedido ao provedor dele. O pedido traz nomes, valores de tokens e, na crítica, duas fotos do catálogo; não traz a captura, campos digitados, parâmetros de URL, caminhos locais ou seletores. A resposta é tratada como dado hostil: cada item é validado contra listas permitidas (HTML/CSS só com tags, atributos e tokens do site) e os recusados são listados com o motivo. A interface mostra o estado e permite desligar um tipo ou remover a camada, mas não aplica respostas. Gerar o site de novo guarda a camada anterior como **desatualizada** (nunca aplicada).

## Compor um novo design system

A skill [design-system-compose](.agents/skills/design-system-compose/SKILL.md) combina duas ou mais referências locais em `design-system/new/<nome>/design_system.html`, com análise e implementação incremental por agente. Esse fluxo de síntese é separado do extrator determinístico de uma captura descrito acima.

Além dos catálogos e sites baixados, pode receber `contexto-de-uso`, `referencia-principal` e `exemplo-de-saida`. O exemplo calibra a apresentação e o acabamento; não impõe suas cores, fontes ou assets. Preferências visuais pertencem ao pedido do usuário, sem estética fixa na skill.

A composição planeja direção de arte, cobertura de famílias/variantes/estados e aplicação de layout. O catálogo mostra amostras comparáveis antes dos detalhes técnicos, com cenas de produto como complemento. A revisão distingue qualidade visual, verificações técnicas e aceite humano. A comparação NeoStudy × NeoReader e o ajuste das instruções estão no [relatório de 07/12/2026](.docs/avaliacao-gerador-design-system-2026-12-07.md).

## Captura para componentes, estados e animações

A captura grava uma extensão opcional em `analysis/components.v1.json`, ligada ao relatório por schema e SHA256. Ela reúne instâncias, famílias inferidas, variantes, estrutura flex/grid, estados, ações, contexto de frame/viewport/fontes e movimentos observados. A restauração reutiliza leituras gravadas e identifica novamente frame e alvo; ambiguidades e estados que ficaram fora do orçamento aparecem como lacunas.

Ao gerar o design system, movimentos nativos compatíveis ganham exemplos com reproduzir, pausar, reiniciar e menos movimento, com estados estáticos ao lado. O runtime é autoral e isolado, sem scripts do site. Os mínimos incluem opacity/transform, SVG strokeDashoffset e pseudo-elementos simples. Canvas, mídia, scripts arbitrários, timelines contínuas e composição incompatível permanecem evidências identificadas. Mudança em imagens, interpolação e fidelidade temporal têm classificações distintas; referências/fases ausentes não contam como validação completa.

Para abrir um pacote movido, sirva a pasta por HTTP local. O catálogo mantém os iframes isolados e recursos relativos; exemplos estáticos continuam sem JavaScript. Captura pública, dispositivo físico, leitor de tela e aceite humano são provas separadas dos testes locais.

Na interface, **Reutilizar uma captura** permite escolher uma captura salva e:

- **Reprocessar localmente:** analisar estilos, recriar cópias offline ou validar referências, usando somente arquivos locais e salvando uma derivação com ID e proveniência próprios.
- **Iniciar nova observação das lacunas selecionadas:** voltar explicitamente às páginas/modos das lacunas conhecidas. Origem, modos, estados e tempo ficam visíveis. A captura anterior permanece intacta; a complementação salva uma observação nova.

Nenhuma dessas ações gera um design system automaticamente. Capturas legadas sem lacunas endereçáveis podem ser reprocessadas quando há material útil; para observar outro escopo, inicie uma nova captura.

```powershell
uv run --locked python -m website_downloader reprocess <capture_id> --operation analyze --timeout-seconds 600
uv run --locked python -m website_downloader complement <capture_id> --gap-id <gap_id> --max-states 6 --timeout-seconds 150
uv run --locked python tests/smoke_component_capture.py
```

A API oferece `GET /captures/<id>/operations` para consultar escopo/lacunas, `POST /captures/<id>/operations` com `{"operation":"analyze","limits":{"timeout_seconds":600}}` e `POST /captures/<id>/complement` com `{"gap_ids":["<gap_id>"],"limits":{"timeout_seconds":150,"max_states":6}}`. POSTs válidos retornam202 e reutilizam status/SSE/ZIP existentes. Reprocessamento não aceita URL/path arbitrário. As operações usam as mesmas duas vagas web; espera em fila não consome o prazo de execução. CLI em processos separados não tem coordenação global de capacidade.

Recursos e estilos equivalentes são reaproveitados com invalidação conservadora e fallback integral. O relatório distingue tempos inclusivos, execução, fila, cobertura e contadores. O [relatório de verificação004](.sdd/specs/004-captura-componentes-estados-motion/verification.md) registra baseline preservada, medições locais, custo de detalhes novos e limites da prova. Ganho local não promete o mesmo percentual em outros sites.

Gestão, Claude e paralelismo: [verificação006](.sdd/specs/006-gestao-web-claude/verification.md) e [quickstart006](.sdd/specs/006-gestao-web-claude/quickstart.md). O smoke real do Claude é opt-in (`tests/smoke_claude_real.py --run-real --model haiku --cancel-check`) e consome o plano; não integra a suíte automática.

Benchmark local final da 006: multipágina 80,45→46,30s (42,4%) e página única 19,50→12,64s (35,2%), aquecimento e três rodadas por grau, mesma cobertura. São medições em fixtures locais, não promessa para todos os sites.
