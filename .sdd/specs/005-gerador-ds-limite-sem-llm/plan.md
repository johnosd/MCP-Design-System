# Implementation Plan: Gerador de design system no limite sem LLM, com camada opcional de LLM

**Spec:** [spec.md](spec.md) | **Data:** 2026-12-10 | **Slug:** `005-gerador-ds-limite-sem-llm`

## Summary

Evoluir o gerador da feature 002 para entregar, só com regras, um catálogo com a identidade visível do site, poucos tokens nomeados por papel, componentes vivos por variante e estado, e um conjunto base derivado com selo. Depois do aceite desse limite, acrescentar uma camada opcional de LLM pelo agente do usuário.

Três mudanças sustentam o resto:

1. A inspeção em Chromium passa a medir o que é **visto** (superfície, destaque, árvore do componente, estados forçados), não só o que é declarado.
2. Um **modelo determinístico** do catálogo separa decisão de apresentação. O HTML é função pura do modelo.
3. Derivação, autoverificação e camada LLM trabalham sobre o modelo, nunca sobre o HTML.

## Technical Context

- **Linguagem:** Python ≥ 3.12 (3.12.12 no ambiente); JavaScript sem build para o runtime do catálogo e a interface.
- **Dependências:** Flask 3.1.2, Playwright 1.57.0 com Chromium 143, BeautifulSoup 4.14.3, tinycss2 1.5.1 e Pillow 13.0.0. **Nenhuma nova.**
- **Storage:** arquivos. Saída em `design-system/original/<site>/`; temporários, travas e pedidos LLM em `.cache/design-system/`.
- **Testes:** `unittest`, com Chromium real contra fixtures locais; smokes em `tests/smoke_*.py`. Sem lint, tipos ou build.
- **Plataforma:** Windows local, um usuário, Flask em 127.0.0.1:5001.
- **Performance:** dentro do limite padrão de 300 s. Linha de base em [research.md](research.md): 54,7 s a 138,2 s nas quatro capturas do aceite.
- **Constraints:** sem rede, sem script do site, capturas somente leitura, CSP com hash, contratos 001 a 004 travados.
- **Escala:** até 80 contextos, 200 exemplos, 2.000 elementos por documento e 512 MiB de saída.
- **ADRs:** não existem no repositório; nenhuma decisão aqui exige uma.
- **Git:** o diretório não é um repositório Git. A preservação é conferida por hash.

Nada ficou como `NEEDS CLARIFICATION`.

## Decisões Invariantes

- **I-01:** O fluxo completo funciona sem LLM. Nenhum módulo chama provedor nem lê chave.
- **I-02:** `render_catalog(model, layer)` é pura. Correções, curadoria e LLM mudam o modelo ou a camada, nunca o HTML pronto.
- **I-03:** O tema vem do conteúdo principal visível. Cor apenas declarada nunca vira destaque.
- **I-04:** `tokens.json`/`tokens.css` têm no máximo 150 tokens por papel. Tudo o que foi encontrado fica em `tokens-inventory.json`.
- **I-05:** Extraído prevalece sobre derivado, e a origem é registrada por variante **e** por estado.
- **I-06:** Derivados usam só tokens do site. Literal visual em modelo de componente é defeito.
- **I-07:** Nenhuma regra depende de domínio, texto, classe, id ou template específico. Nome de classe só desempata.
- **I-08:** Scripts do site nunca executam. O catálogo tem um único script autoral, liberado por hash; `evidence.html` não tem nenhum.
- **I-09:** Pastas, transação, recuperação, identidade por site e `report["components"]` das features 002/004 permanecem.
- **I-10:** Os novos arquivos são opcionais na publicação; `FIXED` continua com quatro nomes.
- **I-11:** A camada LLM só altera `design-system.html`, `evidence.html` e `ds-llm/`. Sem ela, os bytes voltam ao original.
- **I-12:** A US5 só começa depois que o usuário avaliar as quatro capturas sem LLM. Vale também em modo contínuo.
- **I-13:** Testes e revisão usam pasta temporária ou `.cache/ds-limit/`. O acervo só muda quando o usuário gera pela interface.

## Constitution Check

| Princípio | Pré-Design | Pós-Design | Evidência |
| --- | --- | --- | --- |
| I. Escopo e decisões explícitos | Conforme | Conforme | Mudanças sobre 002/004 estão na tabela da spec; combinação de sites fora do escopo |
| II. Preservação de dados e originais | Conforme | Conforme | I-09, I-11, I-13; contratos 4 e 5 comparam hashes; linha de base com hashes do acervo |
| III. Separação de responsabilidades | Conforme | Conforme | Coleta, decisão, derivação, apresentação e camada em módulos; regras puras testáveis sem navegador |
| IV. Qualidade verificável e limitações honestas | Conforme | Conforme | Cinco contratos em Chromium real, selos de origem, evidências e aceite humano em T053 |
| V. Simplicidade e reutilização | Conforme | Conforme | Sem dependência ou serviço novo; publicação, jobs, assets e motion reaproveitados; módulos justificados abaixo |
| VI. Evolução geral da captura | Conforme | Conforme | I-07; fixtures locais reproduzem a classe do problema; motor de captura não muda |

## Project Structure

```text
website_downloader/
├── __main__.py                  # CLI; ganha `design-system llm-*`
├── motion.py, offline.py, validation.py
├── static/design-system.js      # painel da interface
├── templates/index.html
└── design_system/
    ├── api.py                   # orquestra a geração
    ├── source.py, assets.py     # entrada e cópias inertes
    ├── inspect.py               # Chromium: observations, samples e agora ui
    ├── extract.py               # valores e evidências
    ├── render.py                # exports, exemplos e fontes
    ├── catalog.py               # passa a renderizar o modelo
    ├── motion.py, motion_runtime.js
    ├── validation.py, publication.py, jobs.py, web.py
    ├── refine.py                # STUB criado no planejamento
    ├── snapshot.py              # NOVO: paint, árvores e estados
    ├── identity.py              # NOVO: cor, contexto principal, tema, destaque
    ├── lean_tokens.py           # NOVO: escalas, papéis e inventário
    ├── families.py              # NOVO: classificação, variantes e nomes
    ├── derive.py                # NOVO: linguagem formal e lacunas
    ├── base_components.py       # NOVO: modelos autorais
    ├── model.py                 # NOVO: CatalogModel e camada aplicada
    ├── evidence_page.py         # NOVO
    ├── quality.py               # NOVO: autoverificação
    └── catalog.css, catalog_runtime.js   # NOVOS
tests/
├── ds_limit_fixtures.py, test_ds_limit_contract.py   # TRAVADOS
├── test_ds_*.py, smoke_design_system.py, smoke_component_capture.py
└── review_ds_limit.py           # NOVO: folha de revisão das quatro capturas
.agents/skills/, .claude/skills/ # design-system-compose; NOVA design-system-refine
```

**Structure Decision:** manter o pacote `website_downloader/design_system/` e seus pontos de entrada.

## Complexity Tracking

| Violação | Por que é necessária | Alternativa mais simples rejeitada porque |
| --- | --- | --- |

Nenhuma violação. Os nove módulos novos substituem decisões hoje misturadas em `catalog.py` (494 linhas que medem, escolhem e escrevem HTML). Mantê-las ali impediria testar regras sem navegador (princípio III) e desfazer a camada LLM byte a byte.

## Estratégia de Testes

Prioridade: regras puras → contrato/integração em Chromium local → smoke → revisão manual.

```powershell
uv run --locked python -m unittest discover -s tests -p test_ds_limit_contract.py -v
npm.cmd test
uv run --locked python tests/smoke_design_system.py
uv run --locked python tests/smoke_component_capture.py
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 005-gerador-ds-limite-sem-llm
```

Contratos: `tests/test_ds_limit_contract.py` (5) e `tests/ds_limit_fixtures.py` (0), travados por SHA256 em `contract-tests.lock`.

| Teste | Cobre | Fase | Vermelho confirmado em 2026-12-10 |
| --- | --- | --- | --- |
| `test_us1_visible_identity_lean_tokens_and_separate_evidence` | US1/AC1-3/5 | 2 | `AssertionError: 1557 not less than or equal to 150` |
| `test_hosted_content_drives_identity_and_generation_is_deterministic` | Casca externa, FR-036, II, VI | 3 | `AssertionError`: faltam `evidence.html` e `tokens-inventory.json` |
| `test_us2_live_variants_merge_duplicates_and_expose_declared_states` | US2/AC1-4 | 3 | `AssertionError: 0 != 2` variantes |
| `test_us3_base_set_is_derived_in_site_language_and_works_by_keyboard` | US3/AC1-5 | 4 | `AssertionError`: 13 famílias-base ausentes |
| `test_us5_refinement_layer_is_validated_typed_and_byte_reversible` | US5/AC1-3 | 7 | `NotImplementedError: feature 005 / US5` |

US4 não tem contrato: é majoritariamente visual e usa testes adicionais e a revisão. O quinto contrato vale mais na reversibilidade, onde o erro é silencioso.

Após o stub, 63 testes da área passaram (inclui contratos 002 e 004) e as cinco travas estão íntegras. A suíte completa não foi repetida no planejamento; está em T001.

**Testes existentes que mudarão por decisão da spec** (não travados): `test_ds_presentation.py`, `test_ds_curation.py`, `test_ds_catalog.py`, `test_ds_web.py`, `test_ds_motion.py` e `smoke_design_system.py`. Eles fixam títulos de seção, `.hero-reference`, `.demo`, `script-src 'none'` no catálogo e o valor declarado `#abcdef` em `tokens.json`. Atualize a expectativa mantendo a intenção; não apague a verificação.

## Estado Atual

Status: Implementada. As nove fases estão concluídas (68 de 68 tarefas; falta só o aceite final do usuário). A Phase 9 veio do `sdd-converge`.

| Área | Estado |
| --- | --- |
| Identidade, tokens e evidências | Prontos e em uso na geração |
| Componentes vivos por variante e estado | Prontos; estados capturados pela 004 (hover e foco) vencem os forçados pelo CSS local, e cada estado diz a origem |
| Conjunto base derivado e interações | Pronto: 13 famílias, selos, seletor, runtime por hash `catalog-v5` |
| Layout, ícones e movimento | Prontos: contêiner, escalas, composições com esquema e foto, ícones e marca, durações e curvas, exemplos da 004 em "Movimento" |
| Camada LLM | Pronta: pedido, validação por item, aplicar, ligar/desligar por tipo, remover, CLI, HTTP e skill |
| Tempo de geração | Verdant 105 s e Visual-Collaborat 172 s, contra 55 s e 116 s antes (R-013) |

## Riscos e Decisões

- **R-001 — Tempo:** *Parcialmente resolvido em T007: Netflix caiu de 138,2 s para 101,5–119,6 s.* Árvores, estados e autoverificação custam no Chromium, e a Netflix já usa 138 s de 300 s. Reaproveitar contextos de navegador na validação antes de acrescentar etapas (T007), limitar candidatos e medir por fase.
- **R-002 — Contratos 002/004 usam inspetor sintético:** `ui` pode faltar. O modelo precisa do caminho de `samples`, com o texto do hero e dos controles no HTML e as cores de desktop e mobile em `tokens.json`. *Resolvido: `fallback_nodes` cobre o inspetor sintético; contratos 002 e 004 verdes na convergência.*
- **R-003 — Hover de grupo:** forçar só o alvo perde regras de ancestral. Forçar a cadeia inteira e zerar transições antes de ler. *Resolvido: `test_ds_snapshot.py` cobre hover de grupo, `@media (hover)` e pseudo-elemento.*
- **R-004 — Fidelidade das amostras:** os limiares iniciais (4 px, 92%, 24 níveis) são hipóteses. Calibrar com as quatro capturas e registrar; nunca por site. *Resolvido: calibração registrada em `verification.md`; a falha restante (portfólio) é a R-016.*
- **R-005 — Script no catálogo:** amplia a superfície protegida até hoje com `script-src 'none'`. Liberar só com papel `catalog-v5`, hash do arquivo e hash do runtime; catálogos antigos seguem sem script. *Resolvido: o servidor só emite `script-src 'sha256-…'` quando papel, hash do runtime e `is_authored_catalog` concordam; senão `'none'`. `test_ds_web.py` cobre papel ausente e runtime trocado.*
- **R-006 — Classificação por regra erra:** nomes e famílias podem sair imprecisos. Nome genérico correto vale mais que nome específico errado; tudo fica nas evidências.
- **R-007 — Derivado confundido com real:** selo por variante e estado, seletor para ocultar e origem nos tokens. *Resolvido na Phase 4 (selo, seletor e regra na página de evidências).*
- **R-008 — Resposta da LLM é entrada hostil:** lista permitida, validação por item e nenhuma execução. Texto da captura no pedido vai rotulado como dado. *Resolvido: 30 componentes hostis recusados um a um em `test_ds_refine.py`; contrato `us5` verde.*
- **R-009 — Consumidores de tokens:** a skill de composição lê `tokens.json`. Atualizar as instruções e aceitar catálogos antigos (T049). *Resolvido: skill atualizada nas duas pastas do repositório e na cópia global (sincronizada em 2026-12-11, mesmo SHA256).*
- **R-010 — Determinismo:** data, id de geração ou ordem de dicionário no HTML quebra SC-010 e a reversão. Eles ficam só em `generation-report.json` e no manifesto. *Resolvido: duas gerações do portfólio iguais em todos os arquivos; ordem de escalas fixada no catálogo e nas evidências.*
- **R-011 — Licença e marca:** imagens, fontes e logotipos são referência local, como nas features anteriores. O catálogo continua dizendo que não é o design system oficial.
- **R-013 — Tempo após as Phases 2–3:** a medição de componentes, as fotos de referência e a verificação de fidelidade somaram cerca de 50 s por captura (Verdant 55→105 s; Visual-Collaborat 116→172 s). Netflix (desktop + mobile) ainda não foi medido com o código novo e tinha 101–138 s: pode passar de 300 s. Mitigar na Phase 6 (T047/T051): limitar fotos a variantes únicas, medir mobile só se o desktop não bastar, e registrar o tempo por etapa.
- **R-016 — Fidelidade em captura com layout absoluto:** no portfólio, links (1/4), cards (4/8) e lista (0/1) viram imagem de referência porque a árvore capturada perde posicionamento absoluto e a largura do contexto. Declarado com motivo por variante; SC-007 não atendido nessa captura. Caminho se o usuário quiser fechar: guardar `position`/`inset` e largura de blocos filhos na coleta e comparar de novo. Aguarda a decisão do usuário em T053.
- **R-014 — Nomes de variantes:** páginas com muitas variações geram nomes como "Link cantos retos pequeno 1". São únicos e honestos, mas longos; revisar na T051 com as quatro capturas.
- **R-015 — Identidade em `page_identity.py`:** a regra de cor da página saiu de `identity.py` (puro) para um módulo próprio, para manter `identity.py` testável sem página. Sem mudança de comportamento previsto.
- **R-012 — `rename` negado pelo Windows (anterior à feature):** a publicação falhou com WinError 5 em 2 de 20 tentativas, tanto no código original quanto no atual, com um pacote de 349 arquivos. O resultado anterior é preservado, mas a geração se perde. Causa provável, não comprovada: outro processo lendo a pasta recém-escrita. Aguarda decisão do usuário; não foi corrigido.

## Execution Notes

| Data | Fase/Story | Resumo | Pendência Principal |
| --- | --- | --- | --- |
| 2026-12-10 | Phase 1 | Base do modelo e validação mais rápida, com resultados equivalentes por exemplo | Decisão sobre R-012 |
| 2026-12-10 | Phases 2–3 | Identidade, tokens enxutos, catálogo e evidências; componentes vivos com estados e fidelidade; R-012 corrigido com novas tentativas no rename | T026 e tempo (R-013) |
| 2026-12-11 | Phase 4 | Conjunto base derivado (13 famílias), linguagem formal, selos e seletor, runtime autoral com CSP por hash; 248 testes, só o contrato us5 vermelho | Fidelidade do botão do fixture quadrado (R-004) |
| 2026-12-11 | Phase 5 | Layout medido (contêiner, composições com foto, ícones e marca) e seções Layout, Ícones e Movimento; exemplos da 004 passam a ser desenhados pelo modelo; 257 testes, só o contrato us5 vermelho | Calibrar heurísticas de layout em T051 |
| 2026-12-11 | Phases 7–8 | Camada opcional de LLM (pedido, validação, aplicar, ligar/desligar, remover, CLI, HTTP, skill), smoke ampliado, README, acervo por hash, rastreabilidade; 284 testes e três smokes verdes | Aceite final; R-016; T026 |
| 2026-12-11 | Phase 9 | Convergência: derivados e interface a 4,5:1 no Visual-Collaborat (0 pendências), estados capturados pela 004 (T026); 295 testes e dois smokes verdes; cópia global da skill de composição sincronizada | Aceite final; R-016; R-012 |
| 2026-12-11 | Phase 6 | Autoverificação (`quality.py`), resumo na interface, skill atualizada, script de revisão e calibração geral com as quatro capturas; 57–165 s | Portão T053 e SC-007 no portfólio (R-016) |

PRÓXIMO: nenhum. Convergida e aceita pelo usuário em 2026-12-11, com R-016 e R-012 como limitações conhecidas. Qualquer fechamento dessas duas é trabalho novo (`sdd-bugfix` ou nova feature).

## Arquivos Principais

- Layout e ícones: `snapshot.py` (`LAYOUT_SCRIPT`), `foundations.py`, renderizadores em `catalog.py`. Autoverificação: `quality.py` (Phase 6).
- Derivação: `derive.py` (linguagem, `--c-*`, estados com contraste garantido por `readable_on`, completar famílias), `base_components.py` (13 modelos só com `var()`), `catalog_runtime.js`.
- Estados capturados: `families.py` (`captured_state_index`, `states_with_basis`), `snapshot.py` (`capture_ref`), `catalog_model.py` e `evidence_page.py` ("Origem dos estados").
- Catálogo: `catalog.py` (HTML puro do modelo, CSP, `is_authored_catalog`), `catalog.css`, `catalog_model.py`, `families.py`, `fidelity.py`, `evidence_page.py`.
- Publicação: `publication.py` (papel `catalog-v5` no manifesto), `web.py` (CSP por papel).
- Testes: `test_ds_derive.py`, `test_ds_runtime.py`, `test_ds_web.py`, `test_ds_motion.py`.

## Cuidados para Retomada

- Página reaproveitada: fotografar um elemento maior que a janela altera o viewport por um instante e recria animações sob `min-width`. Pause de novo antes de cada foto.
- `choose_contexts` espera `ui.content.frame_cover` no contexto **filho** (fração da janela que ele ocupa no pai), além de `text_chars`.
- Acervo: confira com `bash .cache/ds-limit/check_acervo.sh`. Hash feito sem `LC_ALL=C` muda com o idioma do terminal e parece alteração.

- `page.add_style_tag` nunca resolve com o JavaScript da página desligado; use `snapshot.inject` (evaluate).
- As cópias inspecionadas têm `body inert`: `elementsFromPoint` e testes de colisão ignoram esse conteúdo. `collect_ui` remove o `inert` antes de medir a pintura.
- A pasta `.ds-tmp/` do pacote guarda fotos de referência só durante a geração; `fidelity.verify` a remove. Nunca publicar.
- Estados forçados por CDP incluem o contorno padrão do navegador (`outline-style: auto`); ele é filtrado.
- `report["contexts"]` não leva `ui`: seria dezenas de MB.
- Windows: `Path.write_text` converte `\n` em `\r\n`. O hash do runtime no catálogo só confere com `newline="\n"`; `is_authored_catalog` também normaliza CRLF. Qualquer reescrita do `design-system.html` deve usar `newline="\n"`.
- `unittest` só acha os helpers de teste com `-s tests`; rode `uv run --locked python -m unittest discover -s tests -p <arquivo>`, nunca `-m unittest tests.<módulo>`.
- Uma amostra congelada tem `inert` no host (`[data-ds-sample]`), só a `default` fica viva.
- Evidência da 004: o `property_delta` de cada observação é encadeado ao contexto **anterior**, não ao inicial. Para obter o estado, compare as `properties` completas da observação com a do contexto `initial` da mesma instância. A ação (`element_ref`) é o `node_ref` local da observação, e `data-capture-node` do HTML copiado é o mesmo valor.
- Texto de um estado derivado é julgado sobre o fundo que o estado de fato tem (o do próprio controle, senão o palco). Julgar contra o palco quando o controle tem fundo foi a causa do último derivado abaixo de 4,5:1. Texto do catálogo precisa ler também sobre `--panel`, não só sobre `--bg` e a superfície.
- Revisão de uma captura: `uv run --locked python tests/review_ds_limit.py --sites visual --determinism none --no-sheet` (cerca de 170 s) e leia `quality.pending` no `generation-report.json`.

## Resultado Final

Convergida em 2026-12-11, depois de uma passada de `sdd-converge` com duas correções (Phase 9) e uma segunda passada sem achados acionáveis.

**O que foi construído.** O gerador sem LLM produz, para um único site capturado, um catálogo com tema e destaque medidos na página, 69 a 85 tokens por captura com nomes por papel (inventário completo em arquivo separado), componentes vivos por variante e estado, as 13 famílias-base derivadas com selo, layout, ícones, marca e movimento, e uma página de evidências ligada a cada item. A autoverificação (`quality.py`) corrige por regra ou registra o que restou. A camada opcional de LLM (`refine.py`) funciona só pelo agente do usuário: pedido pequeno, validação por item como dado hostil, aplicar, ligar e desligar por tipo e remover pela transação de publicação existente. Nenhum provedor é chamado e nenhuma chave é lida.

**Desvios em relação ao plano original.**
- A regra de cor da página saiu de `identity.py` para `page_identity.py` (R-015); `add_motion_catalog` foi removida porque o movimento passou a ser desenhado pelo modelo.
- O tempo subiu de 55 s e 116 s para até 170 s por captura (R-013), ainda dentro dos 300 s.
- O runtime autoral do catálogo é liberado por hash e papel `catalog-v5` (R-005); catálogos antigos seguem com `script-src 'none'`.
- A falha intermitente de `rename` no Windows (R-012), anterior à feature, foi mitigada com novas tentativas, não eliminada.
- Na Phase 9: estados derivados e a interface passaram a garantir 4,5:1 sobre o fundo que de fato têm, e os estados capturados pela feature 004 entram antes dos declarados no CSS local (T026), com a origem de cada estado nas evidências.

**Limitações que continuam abertas e declaradas.** SC-007 no portfólio (links 1/4, cards 4/8, lista 0/1 como imagem de referência, R-016), aceita pelo usuário em T053. Textos de componentes do próprio site abaixo de 4,5:1 no Visual-Collaborat e no Verdant, mantidos fiéis por decisão da spec. Uso com LLM real não provado (os testes usam respostas gravadas). A reversão da camada é byte a byte só dentro da mesma versão do gerador. Estados capturados pela 004 foram provados em captura local de fixture; as quatro capturas do aceite não têm essas evidências. O aceite final continua sendo do usuário.
