# Bug Test: Website downloader sem logs de progresso

- **Result**: verified
- **Data**: 2026-12-06
- **Recomendação**: fechar o bug; aceite final da feature permanece com o usuário.

## Reprodução executada
Antes da correção, os três testes em tests/test_capture_progress.py falharam: nenhum log antes do retorno, status sem etapa e stream apenas keepalive. Depois da correção, os três passaram, inclusive em repetição nesta fase. Worker controlado por eventos mantém processing enquanto a interface recebe log; heartbeat periódico aumenta o tempo sem atividade sem alterar last_activity_at.

## Verificações
| Checagem | Resultado | Evidência |
| --- | --- | --- |
| Reprodução após patch | 3/3 passaram | .cache/sdd-bugfix-progress/test-phase.log |
| Regressão automatizada | 58/58 passaram em 87,177s | .cache/sdd-bugfix-progress/unit.log |
| Contratos travados | 5/5, 2 arquivos, SHA256 íntegros | check-contract-tests.ps1 executado após patch e novamente nesta fase |
| Chromium real / servidores locais | passou | .cache/sdd-bugfix-progress/e2e.log |
| Logs visíveis antes do resultado, estados e validação | passou; formulário ocupado durante fallback | .cache/sdd-bugfix-progress/ui-logs.txt e assertivas tests/smoke_download.py |
| Servidor local atualizado | HTTP 200, marcador captureProgress presente | .cache/sdd-bugfix-progress/server-restart.json |
| Preservação do resultado FIAP | relatório com mesmo SHA256 antes/depois do reinício, API persistentemente acessível | server-restart.json |

E2E inclui ambos os modos, páginas limitadas, frames, estilos/estados, parcial/erro, ZIP e reinício real. Perda de conexão foi simulada pelo evento error do EventSource para exercitar o fallback de status durante a captura Chromium real; isso não é prova de recuperação de toda falha de rede possível.

## Limitações e distinções
Não foi iniciada captura pública adicional. O resultado real FIAP foi apenas inspecionado: partial/time_limit, término 16:04:37 e conteúdo preservado em sites/fiap.com.br-both. A correção torna o trabalho visível; não reduz os tempos de estabilidade nem o custo de estados/frames. Não há porcentagens estimadas nem promessa de avanço baseada em heartbeat. Lint/tipos/build não se aplicam: o projeto não possui esses comandos.

Relatório anterior da feature descreve sua baseline histórica; esta correção e suas evidências são rastreadas neste bug. Não houve commit.
