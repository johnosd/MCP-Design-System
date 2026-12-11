## Atualização após execução — 2026-12-06

**Implementada, 40/40 tarefas.** npm.cmd test: 55/55; contratos 5/5 com trava íntegra; npm.cmd run test:download aprovado com Chromium local e reinício real. Código testado identificado por SHA256 em .cache/sdd-execution/. Aceite humano pendente, sem captura pública nesta execução.

Leia agora plan.md, tasks.md, verification.md e quickstart.md. Próximo estágio: $sdd-converge 001-website-downloader-captura-completa. Os trechos abaixo preservam o handoff histórico do planejamento e não representam o estado atual.

---

## Contexto

Repositório: `J:\MCP Design System`; não há Git/branch neste diretório. Stack local: Python 3.12, Flask, Playwright 1.57/Chromium e arquivos em disco. Backlog: **Planejada, 0/40 tarefas**. Constitution 1.0.0 criada por entrevista; a stack pode mudar com justificativa, mas este plano a mantém.

Próximo comando: `/sdd-execute 001-website-downloader-captura-completa`.

Os arquivos produtivos antigos, README, index.html e spec permaneceram intactos por SHA256; releia os novos documentos, `capture.py` e a ferramenta de trava. O `index.html` da raiz pertence ao acervo, fora desta feature.

## O que a feature entrega

- **US1/P1:** originais imutáveis e cópia offline fiel, sem colisão de tokens ou sobrescrita.
- **US2/P1:** conteúdo tardio/frames renderizados, bases corretas e orçamento limitado.
- **US3/P2:** estados isolados com HTML, screenshots e estilos; não exigir interatividade offline.
- **US4/P2:** CSS/recursos modernos, shadow aberto e representações de canvas com limitações explícitas.
- **US5/P2:** verificação offline, relatório persistente e evidências; o usuário dá o aceite final.
- **US6/P3:** páginas internas opcionais, navegação local e limites compartilhados.

Padrões aprovados: desktop, opção mobile/both; uma URL, expansão opt-in para até cinco páginas/profundidade um/600 segundos. Preservar parcial útil; erro sem conteúdo. Sem amostra obrigatória de cinco páginas públicas.

## Leitura obrigatória, em ordem

Todos os documentos da feature ficam em `.sdd/specs/001-website-downloader-captura-completa/`:

1. `spec.md`: escopo, seis decisões do usuário, FR/SC.
2. `plan.md`: invariantes D-001 a D-012, riscos, módulos e gates.
3. `tasks.md`: T001–T040 por história; registros de fase ainda vazios.
4. `research.md`: versões, CSS, comparação e runner.
5. `data-model.md`: snapshots, layout e relatório v1.
6. `contracts/capture-api.md` e `logic/capture-pipeline.md`: compatibilidade e algoritmos obrigatórios.
7. `quickstart.md`: verificação local e roteiro de revisão.
8. `.planning/memory/constitution.md` na raiz: cinco princípios e gates.

## Testes de contrato

`tests/test_capture_complete_contract.py`: cinco casos. C1/C3 (originais/CSS e concorrência) ficam verdes na fase2; C2/C4 (frames e parcial/erro por orçamento) na fase3; C4 é consolidado na fase6; C5 (crawl/both/limites) na fase7. `tests/capture_complete_fixtures.py` também está travado, com zero casos próprios. Não há travas de outras features observadas.

Da raiz:

```powershell
uv run --locked python -m unittest discover -s tests -p test_capture_complete_contract.py -v
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 001-website-downloader-captura-completa
```

Estado entregue: **5 erros NotImplementedError esperados**, sem erro de importação/sintaxe; **17/17 testes antigos verdes**; trava SHA256 íntegra. Não editar testes/fixture/trava ou contornar a ferramenta para obter verde.

## Stubs criados

`website_downloader/capture.py`: opções, snapshots, protocolos CaptureAdapter/CaptureValidator, resultado e `capture_site` lançando NotImplementedError. Ainda não está ligado ao fluxo atual. O validador é opcional na fronteira pública; sem ele, registrar não verificado/parcial. `body_path` é extensão compatível prevista em T023, ainda não implementada.

O wrapper PowerShell existente agora tem backend `scripts/check-contract-tests.cjs` e adaptador `.tools/check_contract_tests.py`, com contagem unittest e rejeição de adulteração/skips/mais de cinco casos.

## Armadilhas já mapeadas

- `include_shadow` não existe em 1.57; a opção é de 1.64. Usar o desenho compatível, sem upgrade implícito. [Documentação oficial](https://playwright.dev/python/docs/api/class-frame#frame-content).
- O construtor legado apaga output_dir: receber apenas staging próprio, nunca pasta persistente.
- Both não duplica a contagem de páginas nem o orçamento; index.html de entrada precisa continuar contendo conteúdo real.
- SSE legado termina complete para parcial útil; a qualidade vai em campo separado. Aceite sempre pendente.
- O fixture fornece DOM pronto e não prova navegação/JavaScript reais. Integração com Chromium e E2E local continuam obrigatórios.
- Criar os módulos indicados no plano; T009 extrai aquisição básica para US1, T011–T017 ampliam para US2. Mocks antigos destravados podem ser adaptados preservando cenários.
- tinycss2/Pillow entram em T002; não foram instalados no planejamento. Corpos grandes não devem voltar a um cache integral em memória.

## Pendências do Analyze

Nenhuma. Os cinco princípios passaram nos gates pré/pós-design; os 33 FR e 11 SC possuem tarefas rastreáveis. Analyze não equivale à implementação nem ao aceite.

## Gate de pronto

Contratos 5/5 verdes, trava íntegra, `npm.cmd test`, `npm.cmd run test:download` com Chromium local, quickstart e documentação/backlog atualizados. Não há tsc/lint/build atuais: não aplicáveis. Hardware físico não é gate; sites reais são evidência separada. Apresentar os resultados ao usuário para aceite final.
