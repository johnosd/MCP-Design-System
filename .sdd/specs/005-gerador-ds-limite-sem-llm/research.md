# Research — feature 005

Provas locais de 2026-12-10 em Chromium 143.0.7499.4 e Playwright 1.57.0, sem rede. Context7 só tinha a documentação da versão 1.58 e não cobria estes comandos CDP; as decisões se apoiam nas provas, não nela.

## R1 — Como obter hover e foco de uma captura que só tem o estado inicial

- **Decisão:** forçar pseudoclasses por CDP (`CSS.forcePseudoState`) na cópia local inerte e ler os estilos computados.
- **Justificativa:** com `java_script_enabled=False`, a prova devolveu a cor de hover sob `@media (hover:hover)`, o contorno de `:focus-visible` e a restauração exata ao repouso. O navegador resolve cascata, variáveis e especificidade.
- **Armadilha comprovada:** forçar hover só no alvo não aplica regras de ancestral (`.g:hover .in`). É preciso forçar o alvo e todos os ancestrais, como o mouse real faz.
- **Alternativas:** interpretar seletores `:hover` no CSS (reimplementaria a cascata); mover o mouse de verdade (afetado por sobreposição e rolagem).

## R2 — Como mostrar componentes vivos sem misturar estilos

- **Decisão:** shadow DOM declarativo (`<template shadowrootmode="open">`) por amostra, com a árvore do componente e só as propriedades computadas que diferem do padrão.
- **Justificativa:** na prova, uma regra hostil do catálogo (`button{border:9px solid red}`) não vazou para a amostra, e as variáveis `--color-*` do `:root` chegaram a ela. Funciona em `file://` e em resposta com CSP e sandbox, sem JavaScript.
- **Alternativas:** iframe por amostra (pesado e com o CSS inteiro do site); prefixo de classes (não isola seletores globais); imagem (estado atual, rejeitado na spec).

## R3 — Interação simples com o catálogo protegido

- **Decisão:** `<dialog>` para modal, `<details>` para accordion e um único script autoral inline, liberado pelo hash na CSP. O selo de exibir derivados usa só CSS (`:has`).
- **Justificativa:** na prova, com `sandbox allow-scripts` e `script-src` por hash, o modal abriu por Enter, fechou por Escape e devolveu o foco, sem erros no console.
- **Alternativas:** catálogo sem script (não cumpre FR-025); liberar scripts inline em geral (reduz a proteção atual).

## R4 — De onde vem o tema

- **Decisão:** escolher primeiro o contexto que contém o conteúdo principal e depois medir a superfície vista, combinando pixels da página com a cor computada do elemento que a pinta.
- **Justificativa:** a linha de base mostrou Verdant e Visual-Collaborat com tema `rgb(255,255,255)`/`rgb(23,23,23)` lido do documento `main`, que é só a casca de hospedagem; o conteúdo está em `frame0001`.
- **Alternativas:** cor do `body` (causa do defeito); frequência no CSS (trouxe o azul nunca aplicado).

## R5 — Comparação de cores

- **Decisão:** OKLab em função pura própria, com distância euclidiana, sem dependência nova.
- **Justificativa:** são poucas linhas de aritmética e evitam agrupar cores por RGB, que não acompanha a percepção.
- **Alternativas:** biblioteca de cor (constitution V); RGB/HSL (agrupamentos ruins em tons escuros).

## R6 — Camada LLM reversível

- **Decisão:** publicar um modelo determinístico (`catalog-model.json`) e tratar o HTML como função pura de modelo + camada. Ligar, desligar ou remover apenas renderiza de novo e republica pela transação existente.
- **Justificativa:** garante retorno byte a byte (contrato 4) sem inspecionar a captura outra vez.
- **Alternativas:** editar o HTML (irreversível); dois catálogos (contraria a decisão do usuário).

## Linha de base

Geração atual em pasta temporária, com os limites padrão:

| Captura | Tempo | Componentes | Tamanho | Tema lido |
| --- | --- | --- | --- | --- |
| Verdant | 54,7 s | 36 | 26,4 MB | Casca branca |
| Visual-Collaborat | 116,2 s | 50 | 37,0 MB | Casca branca |
| Netflix Media (desktop + mobile) | 138,2 s | 56 | 58,8 MB | `rgb(229, 229, 229)` |
| Portfólio minimalista | 60,7 s | 45 | 21,2 MB | `rgb(255, 255, 255)` |

As quatro saíram parciais e atingiram o limite de tokens. São medições únicas nesta máquina, não um benchmark. Catálogos e hashes do acervo estão em `.cache/ds-limit/baseline/`.
