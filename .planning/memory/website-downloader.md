# Website Downloader — decisões de escopo

## Diretriz permanente — 08/12/2026

Pedido explícito do usuário: pensar sempre em ajustes para melhorar e evoluir a captura em geral, nunca para um site específico. O site relatado serve de evidência e prova. Descrever o defeito pelo comportamento genérico, reproduzir em fixture local e registrar riscos para outros sites. Formalizado no princípio VI da `constitution.md` (1.1.0).

## Especificação em 2026-12-06

Fonte: entrevista registrada em `.sdd/specs/001-website-downloader-captura-completa/spec.md`, seção Clarifications, e backlog WD-01 a WD-10.

- Os dez itens permanecem em uma única feature.
- O produto da captura é referência visual: HTML e screenshot por estado, além dos estilos extraídos. Não é requisito manter interações funcionando offline.
- O usuário pode escolher desktop, mobile ou ambos; desktop é o padrão.
- Páginas internas são opcionais. Limites iniciais escolhidos: até cinco páginas, profundidade um e dez minutos no total, ajustáveis antes de iniciar.
- Conteúdo útil com faltas deve ser preservado como parcial, com motivos visíveis. Sem conteúdo útil, o resultado é erro.
- O usuário dá o aceite final. Verificações técnicas não equivalem a aceite e não foi aprovada uma amostra obrigatória de cinco páginas públicas.
- O gate de sdd-specify informou constitution ausente. A ausência permite especificar, mas precisa ser resolvida antes de sdd-plan.

## Planejamento em 2026-12-06

- Constitution 1.0.0 confirmada por entrevista: uso local individual, stack não travada, cinco princípios obrigatórios, testes da área/contratos e E2E Chromium local antes do aceite humano.
- Pacotes instalados observados: Playwright 1.57.0, Flask 3.1.2, BS4 4.14.3, requests 2.32.5. Page.content e Frame.content não aceitam include_shadow; a documentação oficial situa a opção em 1.64.
- O wrapper de contratos apontava para scripts/check-contract-tests.cjs ausente. O planejamento forneceu shim e adaptador unittest .tools/check_contract_tests.py: no máximo cinco casos, sem skips e com SHA256.
- website_downloader/capture.py contém tipos/protocolos e stub NotImplementedError, ainda fora do fluxo existente. Capturador e validador são injetáveis; ausência do validador é explicitamente parcial/não verificada.
- Cinco contratos e fixture travados; falha esperada confirmada. Os 17 testes existentes passaram. Isso não comprova implementação da feature. Plano e 40 tarefas em .sdd/specs/001-website-downloader-captura-completa/.
- Não há Git/branch ou ADR existente no diretório observado; não foi inicializado Git. Baseline dos arquivos existentes salvo para conferir preservação.

## Execução concluída em 2026-12-06

- Feature 001 implementada em oito fases, 40/40 tarefas. Evidência final: npm.cmd test 55/55 (inclui contratos 5/5); npm.cmd run test:download aprovado com Chromium real em servidores locais. Logs e hashes dos 33 arquivos testados em .cache/sdd-execution/. A trava original não foi regravada.
- E2E testa ambos/páginas limitadas, DOM tardio e inicialmente vazio, srcdoc/frames aninhados, estados, shadow/canvas, parcial por prazo e recurso ausente, erro HTTP, ZIP e reinício real. Após o reinício, todo arquivo do ZIP é comparado ao disco. Cópia local revisável em .cache/website-downloader/evidence/complete/capture/.
- Context7 e testes confirmaram que interceptação comum não cobre a navegação redirecionada como necessário. browser_capture.py usa Fetch.requestPaused/CDP em documentos: teste local confirma zero requisições recebidas pela outra origem. Decisão R-011 em plan.md.
- Reescrita de CSS usa a URL final do recurso, com aliases da cadeia de redirecionamento e contexto de página/modo/estado. Não deduplicar só por URL. Corpos são arquivos temporários; o contexto do adaptador permanece vivo até a persistência e deve ser fechado também nos testes diretos.
- Teste de fonte real encontrou divergência de quirks/standards e encoding: cópia visual preserva o doctype e offline declara UTF-8. Raw/rendered não são alterados. Pseudoestados e valores atuais dos controles são materializados somente na cópia visual.
- WebsiteDownloader é fachada do pipeline único, recusa destino existente e não apaga o acervo. download_site mantém Path e preserva OSError nas falhas de publicação; novas entradas ricas retornam CaptureResult com diagnóstico.
- start.sh foi validado de cwd externo, OPEN_BROWSER=0 e HTTP200. index.html raiz, spec, start.sh e manifestos Node preservados por SHA256. Flask 3.1.2, Playwright 1.57.0, BS4 4.14.3 e requests 2.32.5 mantidos; tinycss2 1.5.1 e Pillow 13.0.0 acrescentados.
- Backlog Implementada, aceite humano pendente. Não houve captura de sites públicos nem teste em dispositivo físico; mobile é emulação. Próximo estágio técnico é sdd-converge. verification.md contém rastreabilidade WD/SC e limitações; não confundir implementação com aceite ou cobertura universal.

## Correção de observabilidade em 2026-12-06

- Bug independente website-downloader-sem-logs-progresso: BrowserCaptureAdapter recebia callback sem emitir eventos; pipeline só registrava o destino no fim. SSE keepalive sozinho não aparecia no painel. Corrigidos logs por etapa, tempo decorrido e tempo desde última atividade em status/evento progress, terminal com flush e formulário ocupado durante fallback/reconexão.
- Heartbeat confirma conexão, não avanço do navegador: não altera last_activity_at. Após 30s sem mensagem, a interface informa ausência de nova atividade. Orçamento/escopo e conteúdo capturado permanecem iguais.
- Reprodução antes do patch: três testes falharam. Depois: npm.cmd test 58/58, contratos 5/5 íntegros e Chromium E2E local com progresso antes do resultado e fallback durante captura. Evidências .cache/sdd-bugfix-progress/; relatórios .sdd/bugs/website-downloader-sem-logs-progresso/.
- A captura real do usuário FIAP 791e2677-00a0-4f3f-8596-9522f690c1cc terminou parcial por time_limit em sites/fiap.com.br-both. Somente inspeção dessa evidência real; não foi disparada captura pública adicional. Reinício controlado do servidor após ausência de filhos/staging; relatório FIAP preservado por SHA256 e acessível pela API depois do reinício.
