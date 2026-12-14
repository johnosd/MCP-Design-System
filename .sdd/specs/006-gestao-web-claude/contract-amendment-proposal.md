# Emenda de C4 — aprovada e aplicada

Observado em 12/12/2026, checkout `J:\MCP Design System`.

## Decisão registrada

Recomendação: adicionar uma segunda página filha independente à fixture de
`tests/test_parallel_capture_contract.py` e ajustar `max_pages` de 2 para 3.
O patch revisável está em [contract-amendment-proposal.patch](contract-amendment-proposal.patch).
Mantém intactas as três asserções: grau 1 sem sobreposição, grau 3 com
sobreposição e igualdade completa do conteúdo observado.

O usuário aprovou explicitamente a proposta em 12/12/2026 (“aprovado”). Patch aplicado e trava 006 regravada: mesmos quatro arquivos e cinco casos, somente SHA256 de C4 alterado. A trava anterior está em `.cache/verification-006/contract-tests-006-before-approved-amendment.lock`. Primeiro C4 aprovado em 50,191s; execução contínua retomada. A evidência abaixo descreve o diagnóstico anterior à emenda.

Alternativa: voltar ao planejamento para trocar a medição HTTP por uma medição
de trabalho concorrente. Isso exige revisar qual unidade e qual instrumentação
o contrato deve observar.

## Evidência do conflito

- `tests/test_parallel_capture_contract.py:30,39,81` limita a fixture a `/` e
  `/b`: a segunda URL só é descoberta depois de receber a primeira.
- `tests/test_parallel_capture_contract.py:88` exige pico de pelo menos dois
  documentos simultâneos no servidor de origem.
- `.sdd/specs/006-gestao-web-claude/logic/parallel-capture.md` exige que lanes
  restaurem a referência por replay local. `website_downloader/browser_state.py`
  e `resource_ledger.py` preservam esse mecanismo: restaurar um documento já
  conhecido não requer novo GET de origem.
- Logo, duas páginas em cadeia não oferecem dois documentos de origem
  independentes. Requisições extras só para elevar o contador comprometeriam o
  mecanismo de replay e não seriam uma implementação válida.

| Verificação real | Grau 1 | Grau 3 | Conteúdo |
| --- | --- | --- | --- |
| Mesma fixture de C4: estados ativos | 1 | 3 | Idêntico; nenhum estado falhou |
| Mesma fixture: contextos ativos | 1 | 3 | Dentro do teto configurado |
| Mesma fixture: GETs de origem ativos | 1 | 1 | Replay local preservado |
| Fixture adicional com `/b` e `/c` independentes: GETs ativos | 1 | 2 | Idêntico, páginas em ordem `/`, `/b`, `/c` |

Testes adicionais, fora da trava:

```powershell
uv run --locked python -m unittest discover -s tests -p 'test_capture_parallel.py' -k replayed -v
uv run --locked python -m unittest discover -s tests -p 'test_capture_parallel.py' -k independent -v
```

Ambos passaram (25,849s e 17,478s). O teste de estados também confirmou remoção
da pasta de corpos no fechamento. Dados temporários; nenhuma operação sobre o
acervo real. Evidências:

- `.cache/verification-006/us5-state-evidence.log`
- `.cache/verification-006/us5-pages-evidence.log`
- `.cache/verification-006/us5-contract-diagnostic.json`
- `.cache/verification-006/us5-contract-blocker.log`

Comando do contrato (vermelho no diagnóstico anterior; agora aprovado):

```powershell
uv run --locked python -m unittest discover -s tests -p 'test_parallel_capture_contract.py' -v
```

Saída: `AssertionError: 1 not greater than or equal to 2`, linha 88.

## Estado preservado para retomada

Estado no momento da proposta: 47/57 tasks concluídas. Fundação e US1–US4 concluídas; há prova real do Claude.
T040 passou pela suíte completa: 340/341 verdes, somente C4 vermelho esperado,
em 885,741s (`us5-open-page-suite.log`). T043/T044 passaram nos três testes
específicos de processos/validação. Lanes e lotes implementados e demonstrados,
mas T041/T042 continuam abertos porque seu gate C4 permanece vermelho.

Padrão continua em grau 1; T045 não foi antecipada. Faltam os testes restantes
de T046, benchmark final, suíte integrada, smokes finais e Polish. As seis travas
001–006 foram verificadas por SHA256 e permanecem íntegras. Nenhum commit feito.
SC-007 permanece aceite humano; R-012 permanece uma instabilidade aberta.

A parada segue `.agents/skills/sdd-execute/SKILL.md`, passo 5b: “pare e reporte,
sem editar o teste”; esse gate continua valendo em modo contínuo.
