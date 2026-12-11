# Handoff — 002-design-system-extracao-deterministica

## Contexto

Repositório: J:/MCP Design System, sem Git/branch inicializado. Stack mantida: Python 3.12, Flask, Playwright/Chromium, BS4, tinycss2 e arquivos locais.

Backlog: **Implementada**, 45/45 tarefas, com complemento de qualidade visual. Próximo passo sugerido: `sdd-converge 002-design-system-extracao-deterministica`; aceite final do usuário pendente.

Constitution preservada. Spec e travas001/002 íntegras; contratos verdes. Suíte completa 95/95 e arquivo afetado final 3/3, E2E de captura e geração aprovados. Evidências e limitações em verification.md. Releia o estado real antes de manutenção; não use o acervo como fixture.

## O que a feature entrega

- **US1/P1:** catálogo com identidade visual, fundamentos e hero/layouts reais.
- **US2/P1:** tokens CSS/JSON e exemplos HTML/CSS portáteis.
- **US6/P1:** **mesmo site sobrescreve; um único resultado**, inclusive quando a nova saída útil for parcial. Erro conserva o anterior; capturas e arquivos de referência permanecem.
- **US3/P2:** estados/modos encontrados lado a lado, sem recriar JavaScript do site.
- **US4/P2:** capturas antigas e parciais com limitações explícitas.
- **US5/P2:** botão após download ou seleção de captura salva, geração independente e progresso. Não gerar automaticamente; sem LLM ou rede externa.

## Leitura obrigatória, em ordem

Em .sdd/specs/002-design-system-extracao-deterministica/:

1. spec.md — decisões do usuário e critérios.
2. plan.md — arquitetura, invariantes, comandos e mapa FR/SC.
3. tasks.md — 40 tarefas, fases e registros a preencher.
4. logic/extraction.md — evidências, associação, sanitização e limites.
5. logic/publication.md — lock, ownership, journal e recuperação.
6. data-model.md — formatos públicos e identidades.
7. contracts/design-system-api.md — biblioteca, HTTP e jobs.
8. quickstart.md — verificação local e roteiro de aceite.
9. ../../../.planning/memory/constitution.md — gates obrigatórios do projeto.

research.md registra documentação consultada, probes e riscos. Não alterar a spec para acomodar implementação.

## Testes de contrato

Travados: tests/test_design_system_contract.py (**5 casos**) e tests/design_system_fixtures.py (**0 casos/helpers**). C1 fica verde na fase3, C2 na4, C3 na5, C4 na2 e C5 na6; nomes e comandos filtrados em plan/tasks.

```powershell
uv run --locked python -m unittest discover -s tests -p test_design_system_contract.py -v
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 002-design-system-extracao-deterministica
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 001-website-downloader-captura-completa
```

C1..C5 verdes na suíte completa. **Nunca editar contratos, fixtures ou regravar locks.** A fixture002 reutiliza PNG/ManualClock da fixture001, protegida pela outra trava. npm.cmd test inclui os contratos.

## Implementação

Pacote website_downloader/design_system/ completo; Blueprint registrado em app.py, painel e static/design-system.js integrados. tests/test_ds_*.py e smoke_design_system.py complementam contratos imutáveis.

## Armadilhas já mapeadas

- Não usar ArtifactStore.publish: ele gera sufixos; a regra nova exige substituição recuperável. Duas renames no Windows não são atômicas: recuperar antes de expor resultado.
- Preservar index.html/assets e arquivos não gerados. Limpeza só com paths absolutos/propriedade validados; testes em TemporaryDirectory.
- tag@index observado não é seletor CSS estável. Associações incertas permanecem context_only; medição local não vira observado original.
- FIAP tem ~845 MB e tokens inferidos ~84 MiB: não carregar/copiar tudo. Limites explícitos no modelo; assets portáteis e sem scripts.
- Sandbox pode afetar fontes: testar data URI/recursos com Chromium. Probes locais confirmaram inspeção sem scripts e primitiva de lock, não a feature completa.
- Blueprint recebe root_provider por requisição; capturar root no import pode ignorar patches e atingir o acervo real.
- Não reiniciar serviço do usuário durante captura. Rotas/CLI/start.sh e a trava001 continuam compatíveis.

## Pendências do Analyze

Nenhuma. Cobertura conferida: 34 FR, 11 SC, 40 tarefas, oito fases e cinco contratos; sem achados CRITICAL/HIGH.

## Gate de pronto

Contratos verdes e duas travas íntegras, além de:

```powershell
npm.cmd test
npm.cmd run test:download
uv run --locked python tests/smoke_design_system.py
```

smoke_design_system.py criado e aprovado em T038. Não há lint/tsc/build aplicáveis. Seguir quickstart; README, verification.md, memória e backlog atualizados em T039/T040. Browser local, reinício e recuperação de processo são obrigatórios; dispositivo físico/site público não são gates. **Aceite final continua com o usuário.**

ComplementoT041–T045 concluído: catalog.py separa apresentação do inventário; inspect.py equilibra exemplares. FIAP regenerada e QA final em quality-002/. Suíte104/104 e E2E final verdes; aceite pendente.

Complemento T046–T052 (Fase 10) concluído: catálogo no padrão Netflix/Prime Video/NeoReader, tokens com orçamento equilibrado, FIAP regenerada. Suíte109/109, smoke e travas verdes; aceite pendente.
