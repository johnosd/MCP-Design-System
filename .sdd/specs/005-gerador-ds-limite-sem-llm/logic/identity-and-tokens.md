# Lógica — identidade e tokens enxutos

Funções puras em `identity.py` e `lean_tokens.py`, testáveis sem navegador.

## 1. Contexto principal

```text
por página e modo, só estado initial:
  main tem frame com frame_cover >= 0.6 e o frame tem mais text_chars? → frame (repetir para aninhados)
  senão → main
entre páginas: a de entrada; entre modos: desktop, depois mobile, depois unknown
empate: menor context_id
```

Contextos que só hospedam o principal são `shell`: não geram variante, cor, fonte ou hero. Ficam nas evidências. Nunca use domínio, texto ou classe para reconhecer a casca.

## 2. Superfície e esquema

1. Amostre uma grade regular de pontos na página inteira, com overlays ocultos.
2. Em cada ponto, suba até o primeiro fundo opaco; se houver imagem ou gradiente antes dele, marque `source` e use a cor do pixel.
3. Agrupe por distância OKLab < 0,02. Vence a maior área; o valor publicado é um valor **real** do grupo, o mais frequente.
4. Se o vencedor for imagem ou gradiente, use a maior superfície de elemento com a mesma luminosidade. Sem nenhuma, derive da média e marque `derived`.
5. Escuro quando L < 0,5.

O texto do catálogo é a cor de texto mais usada sobre essa superfície com contraste ≥ 4,5. `--color-text-muted` segue a mesma regra; se o original não passar, a interface do catálogo usa uma mistura derivada, e o valor original continua na paleta.

## 3. Destaque

Candidatos: cores com croma OKLab ≥ 0,04 e uso visível no conteúdo principal.

```text
ordem: fundo de controle interativo > texto de link > borda de controle > ícone > outras superfícies
dentro da ordem: área visível, depois ocorrências, depois valor
```

- Declarada sem uso visível: só inventário.
- Nenhum candidato: `--color-accent` aponta para a cor de texto, com `accent_reason = "neutral"`. Não invente cor.
- Vários destaques distintos (> 0,08): `--color-accent-2`, `-3`…, até seis.
- `--color-on-accent`: texto medido no próprio controle; se ausente, o melhor contraste entre texto e fundo.

Sucesso, alerta e erro só são extraídos quando a cor aparece em elemento com semântica (`role=alert`, `aria-invalid`, campo `:invalid` capturado). Matiz sozinho não basta. Sem isso, derive: matiz fixo por papel, com luminosidade e croma do destaque, ajustando até contraste 4,5.

## 4. Escalas

Entrada: valores medidos no conteúdo principal, ponderados por uso. Declarados entram só como complemento, com peso menor.

| Escala | Limite | Regra |
| --- | --- | --- |
| Espaço | 12 | 1–200 px; junta diferença ≤ 1 px ou 4%; nomes ordinais `--space-1…` |
| Texto | 10 | Junta ≤ 0,5 px; `xs…6xl` com `base` no corpo mais usado |
| Raio | 6 | `sm…xl`; ≥ 999 px ou metade da altura vira `full`; zero predominante vira `--radius-none` |
| Sombra | 4 | Ignora `none` e variáveis não resolvidas; ordena por desfoque |
| Duração, curva | 4 cada | Ignora zero e valores acima de 2 s |
| Breakpoint | 7 | Junta `min`/`max` com diferença ≤ 1 px; `sm…3xl` |

O representante é sempre um valor existente, o mais usado do grupo. Informe "base 4" ou "base 8" só se ≥ 80% dos usos forem múltiplos.

## 5. Montagem

1. Gere o inventário com **todos** os valores antes de qualquer corte.
2. Monte os papéis na ordem: cores, tipografia, espaço, raio, borda, sombra, movimento, layout.
3. Remova repetição de `(role, value)`. Papéis diferentes podem ter o mesmo valor.
4. Garanta o teto de 150 cortando das pontas menos usadas, com registro.
5. Cada token leva os `evidence_ids` de todos os valores do grupo.

**Contrato 002:** cores observadas em modos diferentes da mesma página precisam aparecer em `tokens.json`. Desktop e mobile com textos distintos geram dois papéis (`color.text` e `color.text-2`), sem descartar o segundo.
