# Bug Fix: Captura Verdant falha na instância local

- **Status**: applied
- **Data**: 2026-12-07

## Alteração aplicada

Causa reproduzida com sockets reais: Werkzeug padrão permitia duas instâncias vinculadas à mesma porta no Windows. Uma instância de06/12 continuava atendendo o backend antigo, apesar de outra ter sido iniciada em07/12. Os PIDs84032/15924 foram identificados, conferidos e encerrados somente após ausência de filhos/staging de captura. Relatórios, locks e sites foram preservados.

Novo LocalServer usa SO_EXCLUSIVEADDRUSE antes do bind no Windows e não combina SO_REUSEADDR com exclusividade. Mantém loopback/threading e porta5001. A porta é reservada antes da thread que abre navegador; uma segunda execução falha com orientação clara, sem abrir a instância antiga como se fosse nova.

Alterados local_server.py, somente o startup de app.py, o ponto de mock no teste de abertura e testes novos de bind. Bootstrap isolado confirmou fontes atuais, mas a instância final foi iniciada pelo comando oficial python -m website_downloader.app, sem shim de execução.

## Validação na fase Fix

Teste real com segunda instância nova e Werkzeug legado: ambos recusados e primeira instância continua respondendo. Falha de bind não abre navegador. Teste existente de abertura passou no novo ponto de inicialização. Validação completa/local E2E/URL real segue na fase Test.

## Deviations from Assessment

O assessment inicial suspeitava de ativação sem causa definida. Antes de alterar código de produção, foi complementado com a reprodução de bind duplicado e os arquivos de startup/testes. Não foi modificado o algoritmo de captura/animação nem contrato travado.

## Limites

A troca da instância resolve a versão ativa; capturas podem continuar parciais por recursos externos/estados não observados. A verificação do Verdant ainda deve ser executada antes de marcar verified. Sem Git/commit no workspace. Modelos de bug ausentes, formato existente preservado.
