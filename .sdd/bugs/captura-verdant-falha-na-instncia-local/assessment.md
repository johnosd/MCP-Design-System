# Bug Assessment: Captura Verdant falha na instância local

- **Veredito**: valid
- **Severidade**: high
- **Data**: 2026-12-07
- **Origem**: usuário relata erro ao capturar https://verdant-saas-21.aura.build/.

## Sintoma e evidências

Relatório real 03831177-49c0-48c8-9940-fada977e522e, terminado 22:35:28 -03, contém error/no_content/blocked_or_empty. Opções não têm motion e não há performance, embora as fontes atuais incluam ambos. GET na instância5001 não contém motionMode/newCaptureLink. Portanto a instância está servindo comportamento anterior às melhorias, não o motor recém-validado.

PID15924 iniciou22:34:22 (depois das alterações), filho de60744/.venv, uv e .tools/start.sh. Não é correto atribuir apenas a falta de reinício: o motivo de carregar código anterior ainda não está comprovado. Importação nova a partir da raiz resolve capture.py/app.py atuais e expõe as12 opções esperadas. Caminhos J:/ e j:/ devolvem os mesmos hashes.

Não há filhos do servidor, conexões estabelecidas na porta5001 ou staging capture-* ativos na inspeção. Locks antigos de geração não serão apagados. Relatórios e acervo devem ser preservados.

## Proposed Remediation

Preservar diagnóstico e hashes; iniciar uma instância isolada explicitamente a partir das fontes atuais e verificar seus caminhos/opções. Trocar apenas a instância5001 ociosa por essa execução validada. Reproduzir no fluxo real da interface com a mesma URL e opções do erro; confirmar que há documento principal e srcdoc, relatório persistente, ZIP e conteúdo útil. Não declarar captura perfeita se continuar parcial.

## Files likely to change

- .cache/sdd-bugfix-verdant/: evidências, bootstrap explícito da execução e verificador UI.
- .sdd/bugs/captura-verdant-falha-na-instncia-local/: assessment/fix/test.
- .planning/backlog.md e nota local de manutenção.
- Nenhuma alteração de algoritmo/contratos está autorizada por este assessment: se o motor atual reproduzir o erro, registrar e reavaliar antes de alterar fontes.

## Tests to add or update

Reprodução real no5001, comparando antes/depois: UI com motion, opções novas, espera por hidratação e conteúdo Verdant preservado. Testar relatório da falha anterior após troca e ZIP da nova captura. Se necessário, complementar com fixture Chromium local; nenhuma nova suite artificial para simples troca de processo.

## Risks & Considerations

Conferir PID/comando/criação/porta e ausência de trabalho antes de encerrar somente o processo identificado. Não matar browsers ou outros servidores. Nunca apagar capturas ou locks. Modelos bug-*-template.md continuam ausentes; mantém-se o formato usado nos bugs anteriores e os metadados consumidos pelo script de status. Este é um defeito operacional de ativação até haver evidência de falha no motor atual.
## Complemento de Assess — causa reproduzida

Duas instâncias reais do projeto foram identificadas: PID84032 (06/12, launcher33260 em J:/MCP Design System/.venv) e PID15924 (07/12, launcher60744). A consulta de listeners alternou seus PIDs na mesma porta5001. A reprodução controlada `duplicate-bind-before.json` confirmou que dois servidores Werkzeug padrão aceitam bind/listen no mesmo127.0.0.1:porta no Windows (`allow_reuse_address=True`). Isso explica o reinício aparentemente bem-sucedido continuar atendido pelo backend antigo.

Remediação definitiva: socket exclusivo no Windows ao iniciar o servidor local, preservando threads, loopback e porta. Reservar a porta antes de abrir o navegador, para falha de segundo start não abrir a instância antiga como se fosse nova. Encerrar somente as duas instâncias identificadas, após nova checagem de ociosidade; iniciar uma única instância atual e reproduzir Verdant no5001.

Arquivos adicionais previstos para Fix neste escopo: `website_downloader/local_server.py` (novo), `website_downloader/app.py` (somente main/startup), `tests/test_local_server.py` (novo), `tests/test_downloader.py` (adaptação do teste de abertura ao novo ponto de inicialização), `README.md` (mensagem/conduta de porta ocupada). Não modificar captura/animação ou contratos travados.

Testes: segunda instância nova e servidor Werkzeug legado recusados na mesma porta; primeiro servidor continua respondendo. Falha de bind não abre navegador. Testes existentes da API/abertura/progresso e E2E local de três abas; captura real Verdant com opções do relato. Modelos ausentes mantidos como limitação documental, sem impedir correção autorizada.
