# Direção visual e qualidade do catálogo

Leia na síntese e use para avaliar a abertura e o conjunto. O resultado esperado
é um catálogo que mostre uma linguagem própria, com exemplos comparáveis e
acabamento coerente com as fontes e o uso. A organização dos exemplos também é
parte do design; documentação correta não compensa uma vitrine visual pobre.

## Transformar referências em decisões

- Identifique o que dá força a cada referência: enquadramento, escala e contraste
  tipográfico, relação entre imagem e texto, densidade, ritmo, materiais,
  navegação, repertório de componentes e resposta à interação. Cores isoladas
  não descrevem essa linguagem.
- Defina uma ideia visual que conecte esses mecanismos ao produto e explique
  quais foram adaptados ou descartados. Faça escolhas suficientes para que a
  composição não possa receber outro nome e continuar parecendo a mesma marca.
- Quando houver exemplo de saída, confronte abertura, fundamentos e componentes
  em tamanhos equivalentes. Distingua a qualidade a alcançar dos detalhes que
  pertencem só àquele produto. Não copie seus problemas técnicos.
- Planeje o uso dos assets disponíveis. Escolha fontes pela voz e pelos papéis,
  não apenas pelo primeiro arquivo fácil de carregar. Uma família pode resolver
  o sistema; várias só se justificam quando criam funções claras.
- Decida o papel de imagem, ilustração ou grafismo. Use recursos locais adequados
  ao assunto e registre a origem. Não descarte toda imagem por ser trabalho extra,
  nem trate uma linha, monograma ou gradiente genérico como substituto automático
  de direção de arte. Uma composição sem imagens também precisa ser intencional.
- Se faltar um recurso decisivo, exponha a lacuna e proponha uma alternativa
  coerente dentro do escopo. Um exemplo de saída não autoriza copiar seus assets;
  não introduza dependências remotas ou novas fontes sem tratar sua necessidade
  e respeitar as autorizações existentes.

## Projetar a biblioteca e sua apresentação

Organize cada família para que a pessoa veja, compare e experimente antes de ler
o detalhe técnico. Por exemplo, ações com hierarquias/tamanhos/estados distintos,
campos com ajuda/erro/indisponibilidade, cards com conteúdos e funções diferentes,
e amostras de cor agrupadas por papel. Escolha o repertório a partir das fontes e
do contexto; não acrescente componentes só para aumentar a contagem.

Variações devem ser visíveis, não apenas mencionadas em um contrato. Declare
quais amostras são estáticas e quais respondem à interação. Uma jornada integrada
é útil para demonstrar aplicação, mas não deve esconder as peças reutilizáveis
ou exigir completar um fluxo para conhecer os estados da biblioteca.

Planeje também os estados que caracterizam o domínio. Em uma experiência com
processamento assíncrono, por exemplo, resultado parcial, interrupção, falha e
recuperação podem precisar de amostras próprias, conforme o escopo. Apresente
esses estados em cenas de demonstração controláveis e identificadas; não simule
uma integração real, invente percentuais ou imponha demora a uma ação local
imediata para dar aparência de atividade.

Use a hierarquia de informação para equilibrar visual e documentação:

- Na primeira leitura: nome, amostra, diferença relevante e uso breve.
- Junto da família ou em detalhes expansíveis: tokens, dimensões, acessibilidade
  e regras que ajudam a reutilização. Preserve acesso por teclado e mobile.
- No registro de progresso: histórico, testes extensos, hashes, limitações das
  capturas e decisões de implementação. Deixe no catálogo os avisos necessários
  para compreender uma demonstração; evite repetir o mesmo aviso em cada peça.

O catálogo precisa mostrar também aplicação de layout: relações entre container,
grid, espaçamento e densidades, além dos componentes isolados. A seção pode ser
própria ou integrada aos exemplos, desde que o sistema seja visível e consultável.
Elementos de marca, ícones, superfícies e motion devem seguir a mesma linguagem.
Não existe obrigação de fundo escuro, serifas, vidro, brilho, gradientes,
fotografia, animação contínua ou número fixo de fontes.

## Avaliar o que foi renderizado

Na Etapa 2, avalie a composição protagonista; na Etapa 6, abertura, fundamentos,
famílias de componentes e aplicação conjunta. Use capturas desktop/mobile
comparáveis às referências ou ao exemplo de saída, quando disponíveis. Registre
cada dimensão como insuficiente, adequada ou forte, com evidência e consequência:

| Dimensão | O que observar |
| --- | --- |
| Identidade e síntese | Há decisões reconhecíveis do produto e das referências, além de trocar cores? |
| Composição e tipografia | Existe foco claro, contraste entre papéis, boa quebra de linhas e ritmo entre regiões? |
| Imagem, grafismo e superfícies | Os recursos sustentam o assunto, a profundidade e o acabamento propostos? |
| Repertório e comparação | As variações necessárias podem ser vistas e comparadas sem caçar estados em uma jornada? |
| Informação e layout | As amostras lideram; o detalhe é acessível; a densidade ajuda a consultar o sistema? |
| Interação e movimento | Estados, feedback e motion tornam as peças compreensíveis, sem espera ou progresso fictícios? |
| Coerência entre tamanhos | A intenção visual sobrevive ao mobile com legibilidade, foco e navegação? |

Não transforme as dimensões em nota estética automática, cota de componentes ou
meta de altura da página. Uma versão mais curta pode continuar vazia; uma mais
longa pode ser justificada pela variedade. Julgue o que se consegue ver e usar.

Agrupe a inspeção em uma rodada desktop/mobile, corrija os problemas encontrados
em conjunto e confirme em uma segunda rodada quando necessário. Se o problema
for a própria direção, registre a necessidade de revê-la em vez de acumular
efeitos cosméticos. A solicitação de aprovação deve mostrar o resultado visual
e os pontos em aberto. Aprovação técnica, avaliação visual e aceite humano são
conclusões diferentes; a passagem por uma não comprova as demais.
