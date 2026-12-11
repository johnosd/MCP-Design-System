# NeoStudy × NeoReader — avaliação e ajuste do gerador

Data: 07/12/2026 · America/Sao_Paulo. Escopo esclarecido pelo usuário: melhorar
o gerador de design systems a partir da comparação, sem redesenhar os dois HTMLs.

Método: duas avaliações independentes autorizadas pelo usuário. A avaliou direção
visual e experiência antes de receber qualquer achado do detector; B coletou
evidências de implementação, navegador e detector sem consultar A. A síntese
abaixo foi feita depois de A concluir. Não é uma auditoria completa de produção.

## Resultado da comparação

O NeoReader apresenta melhor variedade e consulta visual. O NeoStudy preserva
melhores cuidados de teclado, mobile e honestidade das demonstrações, mas sua
apresentação ficou mais próxima de um manual com uma pequena aplicação do que
de uma biblioteca visual. A cor ciano e a fonte Roboto não explicam essa diferença.

| Dimensão | NeoStudy | NeoReader | O que mudar no gerador |
| --- | --- | --- | --- |
| Componentes | Famílias aparecem espalhadas pela conversa, biblioteca e aula; contratos explicam o que existe | Variantes de botões, tamanhos, badges e campos aparecem juntas | Planejar famílias × variantes × estados × contextos; mostrar amostras comparáveis antes das cenas de produto |
| Documentação | Metadados, ressalvas e contratos extensos ocupam a leitura principal | Amostras lideram e os metadados são próximos e curtos | Preservar o detalhe técnico com divulgação progressiva e registro complementar, sem ocultar avisos essenciais |
| Composição | Linhas de percurso, textos ciano e superfícies próximas repetidos | Imagens, escala editorial e materiais oferecem mais contraste entre regiões | Decidir direção de arte, imagem/grafismo, tipografia, materiais e ritmo, além dos tokens |
| Layout | Grid e espaçamento existem no CSS, com pouca demonstração de suas relações | Layout e espaçamentos são apresentados visualmente | Tornar container, grid, agrupamento, largura de leitura e organização estreita consultáveis |
| Aceite | Verificações técnicas numerosas, sem diagnóstico suficiente da pobreza de apresentação | Acabamento mais rico, apesar de problemas técnicos | Separar avaliação visual, testes funcionais e aceite humano; nenhum comprova os demais |

Medições no estado inicial desktop 1440×1000: NeoStudy tem 4.332 palavras visíveis,
194 parágrafos e 19.674 px de altura; NeoReader, 1.060 palavras, 57 parágrafos e
12.709 px. São evidências de densidade e exposição serial, não metas automáticas.
Tipografia e cores ocupam aproximadamente 46% da altura do NeoStudy. NeoReader
mostra 18 grupos rotulados de exemplos de componentes; grupos não equivalem a
famílias únicas. Não se deve exigir essa quantidade de todo design system.

As escalas do NeoStudy existem: hero de 80 px, títulos de seção de 32 px,
subtítulos recorrentes de 24 px e corpo de 16 px no desktop. O problema não é
simplesmente aumentar títulos ou trocar de fonte: falta contraste de composição,
repertório comparável e melhor hierarquia da informação fora da abertura.

### Evidência visual

Componentes do NeoStudy:

![Abertura da seção de componentes do NeoStudy](../.cache/neostudy-vs-neoreader/a/neostudy-desktop-componentes.png)

Componentes do NeoReader:

![Amostras comparáveis de componentes do NeoReader](../.cache/neostudy-vs-neoreader/a/neoreader-desktop-components.png)

Paleta NeoStudy:

![Paleta em linhas documentais do NeoStudy](../.cache/neostudy-vs-neoreader/a/neostudy-desktop-cores.png)

Paleta NeoReader:

![Paleta agrupada para comparação no NeoReader](../.cache/neostudy-vs-neoreader/a/neoreader-desktop-colors.png)

### O que preservar e o que não copiar

Preservar do NeoStudy a entrada por conversa, a legibilidade, a revisão explícita,
o foco, o modal com Escape/retorno, os labels, os recursos locais e a preferência
por menos movimento. O pedido de um produto agêntico não autoriza alegar um
backend inexistente. Estados de elaboração, resposta parcial, interrupção ou erro
podem ser amostras controláveis e identificadas do catálogo, sem falsa espera.

Do NeoReader, herdar a capacidade de mostrar possibilidades e a composição
editorial. Roxo, serifas, vidro, brilho, fotografia e loops não viram padrões da
skill. Também não herdar suas falhas: overflow mobile de 448 px em viewport 390,
navegação cortada, modal sem contenção de foco/Escape, campos textuais sem labels
associados e problemas de contraste/tamanho. Há ainda pôsteres de séries em cards
com nomes de livros: a imagem de “The Kominsky Method” aparece sob “1984” e a de
“Money Heist” sob “O Problema dos 3 Corpos”. Disponibilidade de um asset não
comprova adequação ao conteúdo do novo sistema.

O detector estruturado de B produziu duas ocorrências no NeoStudy e 126 no
NeoReader. Há falsos positivos, repetições e alertas estéticos, além de falhas
reais. A hierarquia supostamente inteira em 16 px é contradita pelos estilos
computados; a contagem de travessões inclui prefixos CSS. Esses totais não são
ranking de qualidade. O detector não identificou a principal diferença de
consulta visual nem a incoerência semântica das capas.

## Alterações aplicadas ao gerador

O fluxo responsável pelo NeoStudy é a skill de composição, que escreve em
`design-system/new/`. O extrator determinístico de uma captura escreve em
`design-system/original/` e tem outra responsabilidade; seu código não foi
alterado para tentar resolver um problema de síntese.

- [SKILL.md](../.agents/skills/design-system-compose/SKILL.md): definiu o resultado
  como catálogo visual comparável, melhorou o uso opcional de `exemplo-de-saida`,
  acrescentou `contexto-de-uso` sem exigir nova entrevista e separou biblioteca
  visual de protótipo de produto. Não adicionou preferência cromática ou estética.
- [Direção e qualidade](../.agents/skills/design-system-compose/references/direcao-e-qualidade.md):
  nova referência sobre tese visual, composição, recursos pertinentes, papéis
  tipográficos, superfícies, variantes observáveis, documentação progressiva e
  estados de domínio. Sete dimensões permitem registrar insuficiente/adequado/forte
  com evidência, sem nota estética automática ou cotas de efeitos/componentes.
- [Etapas](../.agents/skills/design-system-compose/references/etapas.md): cobertura
  e esquemas de composição na análise; relações de layout demonstráveis; comparação
  visual da abertura; fundamentos com amostras primeiro; biblioteca de variantes
  antes das cenas; revisão final em eixos visual e técnico separados. Preservados
  os limites de fontes, o trabalho incremental e as aprovações entre etapas.
- [README](../README.md): distinguiu o extrator de captura e a composição por
  agente e documentou as entradas e o novo critério de qualidade.

As mesmas instruções foram sincronizadas nas instalações já existentes:
`.agents/skills/design-system-compose`, `.claude/skills/design-system-compose` e
`C:/Users/johns/.codex/skills/design-system-compose`. O `agents/openai.yaml` foi
preservado. A skill não ganhou dependência obrigatória de Impeccable, subagentes,
biblioteca, serviço remoto ou ferramenta de imagem.

## Verificação e limites

- As três instalações passaram no `quick_validate.py` do Skill Creator. O primeiro
  uso do Python local encontrou PyYAML ausente; a validação foi executada com
  `uv run --locked --with pyyaml`, sem alterar as dependências do projeto.
- Conferidos os hashes das quatro partes da skill entre as três instalações e
  15 links locais. O estado anterior foi preservado em `.cache` para revisão.
- [Validação da sincronização](../.cache/neostudy-vs-neoreader/skill-validation.json).
- Ensaio comportamental da Etapa 0 em outro domínio: portal de arquivos
  históricos com consulta clara, Prime/FIAP como fontes e NeoReader como exemplo.
  A skill produziu uma tese de documento/proveniência, galeria comparável,
  cobertura de estados e plano de layout, sem importar o tema escuro, roxo,
  ciano, chat ou streaming. Respeitou a referência legada já aceita e parou antes
  do HTML. [Plano do ensaio](../.cache/neostudy-vs-neoreader/forward-test/Acervo/plano-etapa-0.md)
  e [resultados](../.cache/neostudy-vs-neoreader/forward-test/Acervo/referencias-e-progresso.md).
  O avaliador identificou uma tensão entre lista fixa de famílias e seleção
  contextual; a Etapa 4 foi corrigida para implementar a matriz aprovada,
  justificando ausências em vez de inventar funções.
- [Avaliação A](../.cache/neostudy-vs-neoreader/a/assessment-a.md): screenshots,
  parecer visual, forças, cinco problemas prioritários e heurísticas do catálogo.
- [Avaliação B](../.cache/neostudy-vs-neoreader/b/assessment-b.md): métricas,
  detector, falsos positivos, verificação de modal/labels e problemas da referência.
- As duas avaliações usaram Chromium novo em desktop 1440×1000 e mobile emulado
  390×844. Browsers fechados ao fim; o servidor temporário NeoReader foi encerrado
  pelo PID da própria execução. A prévia pré-existente NeoStudy foi preservada.
- As imagens e os JSONs são evidências locais. Não houve auditoria completa de
  WCAG, leitor de tela, aparelho físico, todas as interações ou performance por
  frame. Nenhum HTML do NeoStudy/NeoReader foi redesenhado nesta entrega.

O ajuste foi validado estruturalmente e em um ensaio de planejamento em outro
domínio; a qualidade visual de uma nova geração precisa ser observada no resultado
gerado. Esta entrega não usa os
106 testes anteriores do NeoStudy como comprovação de que o gerador agora
produzirá uma aparência melhor.
