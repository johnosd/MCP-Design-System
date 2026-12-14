# Limpeza dos testes críticos — 13/12/2026

Pedido: concluir a simplificação da interface e manter os testes críticos,
reduzindo pelo menos 50% do tempo da rotina de testes.

## Seleção

356 testes anteriores → 255 restantes. Foram retirados 101 casos líquidos:
repetições, verificações visuais secundárias, cinco casos internos/redundantes e
duas verificações incorporadas a cenários reais já existentes. Nove módulos foram
removidos. A seleção está em `.cache/test-cleanup-selection.json`; cópias anteriores
dos arquivos selecionados estão em `.cache/test-cleanup-before/`, incluindo
trabalho local ainda não versionado. As seis travas e seus 30 contratos não foram
alterados.

| Área | Cobertura crítica mantida | Limpeza |
| --- | --- | --- |
| Captura | contratos 001/003/004, limites, isolamento, restauração segura, originais, recursos e regressões de conteúdo invisível | repetições de aquisição, demonstrações avançadas e permutações de agendamento |
| Geração | contratos 002/005, regras/tokens, fontes, CSP, runtime, rejeição de recursos quebrados/externos e publicação recuperável | geração repetida para detalhes de apresentação e cenários internos já cobertos |
| Acervo/interface | contratos 006, biblioteca, proteção local, dois E2Es da jornada e spinner por site | evita repetir todos os diagnósticos dos motores em mudanças de interface |
| Claude/refinamento | consentimento, confinamento, entrada/saída hostil, cancelamento e preservação da versão anterior | permutações auxiliares de apresentação/refinamento; rollback e reversibilidade continuam nos contratos/publicação |

## Execução

`npm.cmd test` executa a descoberta normal do unittest por `scripts/run_tests.py`.
Não há filtro de nomes, skips novos nem uma suíte lenta contendo os casos removidos.
O runner possui guarda de entrada para os workers do Windows e registra o tempo
incluindo coleta de objetos e encerramento somente dos próprios workers restantes.
Resultado: `.cache/tests/critical-last.json`. O servidor local e outros processos
não pertencem a essa limpeza.

A rodada intermediária imprimiu OK, mas manteve 36 processos de teste ociosos.
Foram encerrados após confirmar que a árvore não alcançava o servidor 5001.
O runner resolve esse encerramento na rotina, com resultado explícito no JSON.

Fixtures sintéticas de entrada do gerador agora usam captura sequencial por
`capture_fixture_helpers`: não há motivo para abrir pools de processos ao preparar
quatro documentos de teste. Os testes específicos de paralelismo e os contratos
protegidos continuam usando seus caminhos originais. Produção não mudou.

Os testes de motion geram uma referência completa uma vez e usam cópias de fonte,
catálogo e dados por caso. O hash da referência é conferido ao final; leituras
HTTP, CSP e runtime continuam reais. O cache de publicação é inicializado antes
das leituras simultâneas, preservando a precondição do fixture anterior.

Nos quatro módulos unitários de limites, extração, publicação e API do gerador,
`FixtureInspector`/`FixtureValidator` já simulavam colaboradores. Fidelidade e
autochecagem visual agora também são isoladas nesses testes. As regenerações
pontuais de motion para evidência inválida isolam apenas as verificações estáticas
do catálogo; a referência e os testes de navegador permanecem reais. A tentativa
de aplicar esse isolamento à preparação do refinamento foi rejeitada pelo próprio
teste e revertida: inspeção, validação e publicação desse fluxo continuam reais.

Validação regional foi incorporada ao teste real de evidência da mesma captura.
Recursos quebrados e solicitações externas são injetados juntos, mantendo todas
as verificações numa única autochecagem real. Testes de recursos/estados não
observam motion quando essa informação não é o objeto das verificações.

O fixture de frames/rolagem foi preservado em `tests/browser_capture_fixtures.py`.
Testes puros rápidos de segurança, estados, regras e contraste permanecem: a meta
é tempo de execução, não apagar testes baratos para reduzir a contagem.

## Medição

| Rodada | Testes | Tempo | Resultado |
| --- | --- | --- | --- |
| Referência anterior | 356 | 1045,015 s (17min25s) | Asserções aprovadas e comando encerrado |
| Seleção intermediária | 261 | 586,798 s (9min47s) | Asserções aprovadas; redução de 43,8%, abaixo da meta; workers pendentes |
| Seleção final | 255 | 461,005 s (7min41s) | Aprovada: 0 falhas, 0 erros, 0 skips; encerramento concluído |

A redução observada foi de **55,9%**, acima da meta de 50%. O runner encerrou
10 workers próprios e confirmou zero workers restantes. O corpo dos testes levou
459,931 s; o total de 461,005 s inclui a limpeza. `npm.cmd test` terminou com exit 0.

A meta correspondia a no máximo 522,5075 s. O tempo final inclui o encerramento do
runner, tornando a comparação conservadora em relação ao tempo de testes da
referência. Uma execução local por seleção; a seleção foi reduzida, portanto
não é comparação de cobertura idêntica nem uma promessa para qualquer máquina.

Referências: `.cache/ui-sites-all-tests.log`, `.cache/test-cleanup-before.json`,
`.cache/test-cleanup-intermediate.json`, `.cache/test-cleanup-final-gate.log` e
`.cache/tests/critical-last.json`. Comparação consolidada em
`.cache/test-cleanup-after.json` (`target_met=true`). Os 30 contratos estão entre
os 255 casos; as seis travas e seus 13 registros de arquivos mantiveram os hashes.

Uma tentativa com medidor auxiliar foi interrompida e descartada: sem a guarda
principal, o script repetiu testes ao ser importado por workers no Windows.
Seu log ficou em `.cache/test-cleanup-after.log`. O runner final foi verificado
por importação como worker, sem iniciar a suíte. As tentativas de fixture ficaram
em `test-cleanup-fixtures*.log`; a revisão final dos três módulos passou em
13 testes/91,826 s antes de retirar cinco casos redundantes.

## Verificações finais

- `npm.cmd test`: 255 aprovados, zero skips, exit 0 e zero workers restantes.
- Seis travas/13 registros de arquivos com SHA256 preservado; 30 contratos dentro da suíte.
- E2Es da interface já aprovados: `ui-clarity-e210740a16` e `smoke-management-950fb08a81`.
- `smoke_download.py` aprovado com o fixture reorganizado: CLI, UI, dois modos,
  páginas internas, três documentos aninhados, estados, Shadow DOM/canvas,
  validação offline, parcial/erro, ZIP e reinício real. Evidências em
  `.cache/verification-006/smoke-download-6085c80dcf27488aa0c4467f59ef869a/`.
- A primeira tentativa desse E2E capturou os padrões antes de o teste confirmar
  a inicialização/persistência das configurações. O teste agora aguarda
  `settingsUI.ready`, salva e confere os valores antes da captura; as exigências
  de dois modos/páginas/frames não foram reduzidas. Logs das duas tentativas
  preservados em `test-cleanup-download-*.log`.
- `git diff --check` sem erros. Inventário/tamanhos do acervo real e hash dos
  settings conferidos novamente após os smokes; serviço 5001 disponível.

Qualidade visual final e comportamento em qualquer site público continuam
sujeitos à avaliação do usuário. Os testes não acionam um provedor pago real.
