# Lógica — amostras vivas, variantes e estados

## 1. Coleta no navegador (`snapshot.py`)

Na mesma página já aberta por `BrowserInspector`, sem novo download e com JavaScript do site desligado:

```text
1. ler transições e animações declaradas no elemento
2. injetar estilo que zera transition e animation        # senão o estado forçado é lido no meio
3. ocultar overlays (seção 2)
4. escolher candidatos (seção 3)
5. para cada candidato: árvore + screenshot de referência
6. para cada estado: forçar alvo E ancestrais, ler só diferenças, restaurar e conferir o repouso
7. remover estilos injetados
```

Árvore: no máximo 160 elementos e 12 níveis; acima disso, `issue = "complexity_limit"`. Shadow roots abertos são achatados na árvore. Guarde uma propriedade quando difere do padrão do navegador para a tag e, se herdável, também do pai. O padrão vem de um elemento igual em um documento vazio da mesma sessão.

Normalizações para reutilizar fora da página:

- Largura computada só é mantida em mídia, ícones e controles com largura declarada; nos demais, `max-width` com a largura medida.
- `grid-template-columns` com trilhas iguais vira `repeat(n, minmax(0, 1fr))`.
- `margin` externo da raiz vira zero; `position` da raiz vira `static`, ou `relative` se houver filho absoluto.
- URLs `http://127.0.0.1:48999/…` viram caminhos relativos do pacote; as demais são removidas.

`::before`/`::after` entram como regras próprias. Texto de campo digitado nunca entra; `placeholder` sim.

## 2. Overlays

É overlay o elemento `fixed`/`sticky` que cobre conteúdo e não é navegação (sem `nav`/`header` e sem ≥ 3 links em linha no topo), e todo `role=dialog|alertdialog` não aberto por uma ação capturada. Oculte com `visibility:hidden` ao fotografar **outro** componente. Não decida por texto como "cookies".

## 3. Famílias

Use função e estrutura. Nome de classe só desempata candidatos já válidos por outro critério.

| Família | Critério |
| --- | --- |
| `button` | `button`, `role=button`, `input` de ação, ou `a` com preenchimento e (fundo ou borda) |
| `link` | `a` sem aparência de botão |
| `field`, `choice` | Campos de texto e seleção; checkbox, radio, `role=switch` |
| `nav` | `nav`/`role=navigation`, ou ≥ 3 links irmãos alinhados |
| `card` | Superfície própria (fundo, borda ou sombra) + conteúdo composto; reforço se irmãos repetem a estrutura |
| `badge` | Texto ≤ 24 caracteres, altura ≤ 32 px, superfície própria, não interativo |
| `list`, `table`, `tabs`, `accordion`, `dropdown`, `progress`, `modal` | Semântica HTML/ARIA |
| `grid` | Contêiner grid/flex com ≥ 3 filhos de mesma estrutura |
| Ícone | SVG ou glifo ≤ 64 px, inclusive dentro de componente encapsulado: **não é componente**, vai para a galeria |

Um elemento pertence à família mais específica. Contêiner cujo único conteúdo é outra amostra é descartado.

## 4. Variantes

```text
assinatura = família + fundo + texto + borda + raio + sombra + peso + decoração + tamanho
cores: grupo OKLab (0,02); raio: passo da escala; tamanho: faixa de altura/fonte
```

Classes, ids, textos e posição ficam fora da assinatura. Equivalentes somam em `occurrences`, e o exemplar vem do caso com texto mais completo, sem corte e no modo desktop. Desktop e mobile da mesma assinatura são uma variante.

Nomes por regra: hierarquia (`Primário` = fundo de destaque; `Secundário` = outro fundo; `Contorno`; `Discreto`), tamanho (`Pequeno`, `Médio`, `Grande`, só quando há mais de um) e, se ainda repetir, um sufixo descritivo (`com ícone`, `cantos retos`).

Exiba até oito variantes por família, por uso; o restante fica em "Mais variantes". Nada é descartado do modelo.

## 5. Estados

Ordem de prova: capturado pela feature 004 > forçado por regra local > derivado. Forçado sem nenhuma diferença visual **não** é estado extraído. `origin` é por estado: variante extraída pode ter `disabled` derivado.

A amostra `default` leva as regras reais de `:hover`, `:focus-visible` e `:active` no CSS do shadow root. As demais mostram o estado congelado, sem depender do mouse.

## 6. Palco e fidelidade

O palco usa a superfície medida sob o elemento. Só troque se o contraste do texto for < 4,5 **e** outra superfície do site resolver; se não houver, mantenha a original e registre.

Compare a amostra renderizada isolada com `shot`. Valores iniciais: diferença de tamanho ≤ 4 px e ≥ 92% dos pixels dentro de 24 níveis por canal. Reprovou: tente uma vez com largura fixa; se persistir, use `image` e `image_reason`. Ajuste os valores com as quatro capturas e registre em R-004, sem exceção por site.

## 7. Sem `ui`

Com inspetor injetado ou inspeção interrompida, monte variantes a partir de `samples`: uma raiz com `properties` e o texto do `fragment`. O texto do hero e dos controles precisa estar no HTML do catálogo (contrato 002).
