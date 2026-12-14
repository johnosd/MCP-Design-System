# Revisão de UI e UX da006

12/12/2026 — feedback direto do usuário: itens e botões demais; processamento pouco claro.

Modo: Operate. Refinamento da aplicação existente, mantendo as três áreas e as operações.
Prioridade: baixar uma referência, encontrar o item salvo e entender o andamento.

- Lista com título legível, origem e estado. A revisão de13/12 abaixo substitui a decisão inicial de esconder as ações principais em Abrir/Ações.
- Busca por nome/origem e seis itens iniciais, com Mostrar mais, para reduzir o acervo exibido sem apagar dados.
- Formulário de geração recolhido; resultados e informações técnicas com divulgação progressiva.
- Uma área de atividade transversal às abas: feedback imediato, fila/execução separados, etapa atual, tempo e resultado explícito. Não inventar porcentagem nem estimativa de término.
- Acessibilidade: menus nativos com teclado/Escape, foco visível, status textual além da cor, estados de erro e conexão distintos.
- Preservar IDs do contrato, dados/configurações existentes, confirmação das ações destrutivas e consentimento Claude. Testar somente raízes descartáveis; nenhuma nova execução paga.

Aceite visual pertence ao usuário. T052 interativa continua separada da revisão automatizada e de screenshots.

Achado na revisão: sondagens simultâneas do inventário disputavam a mesma trava
temporária e produziam falsos itens ocupados. As sondagens são serializadas no
processo; uma trava real de leitura/escrita continua detectada. O rótulo do item é
Em uso; a área de atividade usa o estado real do job. Teste concorrente falhou
antes da correção e passou depois, incluindo verificação de um leitor real.

## Revisão de13/12/2026 — ações e andamento no site

Novo pedido explícito do usuário: abrir URL, abrir site baixado, recapturar e gerar/recriar design system diretamente nos sites baixados; clicar no spinner abre os logs correspondentes.

- Ações principais visíveis por site, com atalho para abrir o catálogo existente. Mais reúne exportação, relatórios, operações avançadas, Claude e exclusão. Catálogos também expõem recriação diretamente.
- Recaptura e geração não navegam automaticamente para os detalhes. O botão identifica início/fila/execução e continua clicável para acompanhar os logs. Erro ou conclusão restabelecem a ação.
- Identificação pelo ID da captura salva e do catálogo, sem associar operações somente pela URL. Duas capturas da mesma URL não compartilham o indicador por engano. IDs persistem no marcador da operação e permitem retomar após recarga ou em outra aba.
- Mantidas as confirmações existentes de recaptura/exclusão, a proteção de catálogos manuais e o consentimento do Claude. Nenhum gerador pago foi executado para esta revisão.
- Regressões de navegador cobrem captura/geração reais em raiz temporária; fila, falha, resposta HTTP pendente e inventário com URL repetida usam fixtures identificadas. Layout em390/1440px e aceite humano separados.
