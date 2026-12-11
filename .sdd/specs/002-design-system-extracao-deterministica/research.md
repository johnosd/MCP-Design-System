# Research — feature 002

Data: 2026-12-06. Pesquisa dirigida; nenhuma captura pública ou geração sobre o acervo foi executada.

## R-001 — Parser CSS e medição

**Decisão:** manter tinycss2 1.5.1 para declarações/URLs/escopos e Chromium/Playwright 1.57.0 para medição da cópia local. Não implementar cascata CSS em Python.

**Justificativa:** o parser fornece sintaxe e origem, não prova uso de uma declaração. Context7 retornou documentação atual de tinycss2, sem índice exato da versão instalada. Probe local confirmou parse_blocks_contents em regras aninhadas, variáveis, serialização e linha de origem. Estilos locais calculados são local_computed, não observed da página original.

**Alternativas:** regex perde regras aninhadas e URLs; motor próprio de cascata é complexidade injustificada; LLM não é necessária.

Fontes: [tinycss2](https://github.com/Kozea/tinycss2), código existente website_downloader/offline.py e probe local registrado no plan.md.

## R-002 — Inspeção sem executar scripts da fonte

**Decisão:** usar contextos com java_script_enabled=False e service_workers='block'; context.route somente fulfill de arquivos mapeados para uma origem virtual local. Abortar tudo que não corresponda a arquivos verificados da entrada. Não chamar requests, visitar URL original ou servir a pasta inteira do repositório.

**Justificativa:** probe real com Playwright instalado confirmou source_script_ran=false, evaluate_works=true e getComputedStyle(button).color=rgb(208, 0, 0). O evaluate do agente não equivale à execução de scripts capturados. O material será sanitizado antes da medição. Respostas virtuais não redirecionam, evitando depender da interceptação de redirects que afetou a feature 001.

**Alternativas:** executar JS original pode produzir rede/ações e altera a referência; servidor geral na origem da UI exporia conteúdo ativo; set_content sem base local dificulta dependências.

Fontes: [Emulação](https://playwright.dev/python/docs/emulation), [BrowserContext.route](https://playwright.dev/python/docs/api/class-browsercontext). Context7 serviu docs atuais e 1.58 como próxima versão indexada, não 1.57 exata; o probe local foi a confirmação operacional. Release instalada não será atualizada.

## R-003 — Publicação Windows com arquivos de referência no destino

**Decisão:** transação por site com lock de SO, candidato completo em cache do mesmo volume, manifesto restrito aos artefatos gerados, journal durável e renames com recuperação. Copiar arquivos não gerados para o candidato; não reutilizar ArtifactStore.publish.

**Justificativa:** ArtifactStore reserva nomes -2/-3 e não permite sobrescrita; esta feature exige um só destino. Não prometer troca atômica de diretórios não vazios em uma única chamada. A troca possui intervalo de recuperação: as rotas recuperam/aguardam sob o mesmo lock antes de servir, e startup recupera journals pendentes. O arquivo direto pode ficar indisponível até a recuperação após morte abrupta; o backup privado permite restaurar o último resultado sem perder dados.

**Alternativas:** apagar e escrever no destino perde dados; atualizar vários arquivos sem journal mistura gerações; árvore de versões publicadas viola a escolha do usuário; link simbólico como ponte não é portátil sem privilégios adicionais no Windows.

Probe adicional no Windows instalado: dois handles concorrentes no mesmo byte com msvcrt.LK_NBLCK recusaram sobreposição; após liberar, o segundo adquiriu o lock. Isso confirma a primitiva local, não substitui o teste de morte/lock entre processos previsto em T010.

## R-004 — Limites e dados reais

**Decisão:** processamento limitado por opções públicas e sem consumir analysis/tokens.json como verdade observada. Usar estilos dos estados no relatório, sem carregar novamente analysis/styles.json se redundante.

**Evidência somente leitura:** FIAP 4.007 arquivos/~845,6 MB; relatório 29,64 MiB, styles 18,36 MiB e tokens 83,68 MiB. Netflix ~86,8 MB/212 arquivos; Prime Video ~361,9 MB/2.564 arquivos. Os totais não são tempo ou fidelidade de geração medidos.

**Alternativas:** copiar todo sites/ desperdiça recursos e inclui scripts/dados sem uso; consumir todos os JSON simultaneamente duplica memória; nova dependência de streaming ainda não é necessária com teto por arquivo e descarte explícito.

## R-005 — Associação e fidelidade dos exemplos

**Decisão:** observed preserva referência ao registro original; só associar ao fragmento por id único verificado no rendered do mesmo contexto ou mapeamento determinístico comprovado. Rótulos tag@index não são seletores CSS e não podem ser aplicados ao DOM visual transformado por suposição.

**Justificativa:** serialização visual substitui canvas, acrescenta estilos e representa shadow; índices podem mudar. Quando a associação não é segura, manter evidência em nível de contexto e usar medição local separada para o exemplo.

**Alternativas:** aplicar nth-child ao índice pode atribuir estilo ao elemento errado; manter apenas screenshots perde HTML/CSS reutilizável; nomear tokens primários por frequência inventa semântica.

## R-006 — Portabilidade e isolamento

**Decisão:** catálogo e exemplos estáticos, frames sandbox sem scripts/same-origin, recursos referenciados localmente. Fontes podem ser embutidas como data URI em uma folha compartilhada gerada para evitar CORS de fontes em origem opaca. Registrar transformação e contabilizar tamanho. Nenhum JS original será copiado como dependência executável.

**Verificação a implementar:** E2E de abertura pela UI isolada e em servidor local de outro diretório; medir carregamento de fontes, CSS, imagens, pseudo-elementos e ausência de ações externas. file:// fica como verificação complementar: limitações do navegador devem ser relatadas, não tratadas como falha do site.
