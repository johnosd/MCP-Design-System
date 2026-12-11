# Bug Test: Captura Verdant falha na instância local

- **Result**: verified
- **Data**: 2026-12-07
- **Recomendação**: fechar o bug de ativação/bind duplicado; limitações próprias da captura continuam visíveis.

## Reprodução original e resultado

Antes: a captura03831177-49c0-48c8-9940-fada977e522e terminou error/no_content/blocked_or_empty. Duas instâncias do projeto estavam vinculadas à porta5001 no Windows e o backend antigo ainda respondia. Reprodução isolada com dois servidores Werkzeug padrão aceitou o segundo bind na mesma porta.

Depois: uma única instância oficial `python -u -m website_downloader.app`, PID72676 na verificação (identidade histórica, não reutilizar este PID para futuras operações). UI expõe motion/fila e o novo motor. Segunda execução oficial com --open-browser foi recusada com saída1 e orientação; a primeira continuou atendendo, sem abrir outra aba.

Reprodução real pela interface em5001 com a mesma URL e opções da falha (desktop,600s,20 estados,sem links internos; novos defaults motion auto):

- Nova captura:65b2f863-3cc6-4521-b078-05a6eadf3245.
- Caminho:`sites/verdant-saas-21.aura.build/`.
- Processamento concluído em106,4s, qualidade **partial**; nenhum erro de conteúdo vazio.
- Documento principal +srcdoc, conteúdo Verdant verificado e ZIP exportado/inspecionado.
- Relatório antigo permanece acessível e seu SHA256 não mudou.
- Pendências: CSS/recursos ausentes e estados não obtidos. Apenas o estado inicial foi capturado; não declarar fidelidade integral ou animação do conteúdo comprovada.

## Verificações

| Checagem | Resultado |
| --- | --- |
| Sockets reais: novo listener e Werkzeug legado não podem compartilhar porta exclusiva; primeiro responde depois das tentativas | passed |
| Segundo start oficial na porta5001 | recusado corretamente, primeira instância preservada |
| Falha de bind não cria thread de abertura/navegador; abertura existente aguarda resposta | passed |
| Suíte completa |129/129,174,690s |
| E2E Chromium local de três abas/fila/falha isolada/ZIP/persistência/replay/mobile | passed |
| Locks001/002/003 | íntegros,5/5 casos por contrato, SHA256 conferidos |
|13 arquivos críticos do acervo | hashes preservados |
| Captura pública Verdant pela interface atual | conteúdo útil e ZIP; qualidade partial explícita |

Evidências:`.cache/sdd-bugfix-verdant/duplicate-bind-before.json`, `live-duplicate-rejected.json`, `active-runtime-after.json`, `live-ui-result.json`, `verdant-result.png`, `unit-tests.log`, `source-hashes.json` e `preservation.json`. E2E local:`.cache/capture-motion/smoke/result.json` e execution.log.

## Escopo e limites

Não houve mudança do algoritmo de aquisição/animação, contrato regravado, dependência nova, exclusão de captura ou limpeza de locks. Os dois servidores ociosos e o helper isolado foram encerrados após identificar os processos; a instância atual permanece em5001. Sem deploy/serviço pago/dispositivo físico. Aceite visual continua do usuário.

A opção de socket foi conferida na [documentação Microsoft](https://learn.microsoft.com/en-us/windows/win32/winsock/using-so-reuseaddr-and-so-exclusiveaddruse), além da reprodução local antes/depois. APIs do servidor Werkzeug foram consultadas via Context7 e conferidas na versão instalada.
