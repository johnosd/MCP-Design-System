# Handoff — feature004

**Contexto**

Repositório `J:\MCP Design System`, sem Git/branch. Python/Flask/Chromium, arquivos locais; sem dependências novas. Backlog: Planejada,0/66 tarefas em12 fases. Próximo comando: `/sdd-execute 004-captura-componentes-estados-motion`. Spec e fontes anteriores preservadas; reler os arquivos antes de executar, sem presumir que uma instância já aberta carregou código novo.

**O que a feature entrega**

- P1/US1: restauração de frames/alvos com replay de leituras conhecidas, sem serviços de negócio.
- P1/US2: identidade conservadora, famílias/variantes e proveniência entre estados.
- P1/US3: movimento por ação, disparador e alvo separados, fases/limites explícitos.
- P1/US4: catálogo com exemplos animados controláveis e estáticos ao lado, escolha explícita do usuário; incompatíveis ficam como evidência.
- P2/US5: descoberta diversa e estrutura responsiva observada.
- P2/US6: menos repetição/espera com medição equivalente.
- P2/US7: validação regional e temporal, incluindo interior de frames.
- P3/US8: mínimos SVG/pseudo e fallback honesto por categoria.
- P3/US9: reprocessar localmente e complementar por solicitação explícita; geração continua independente.

**Leitura obrigatória, em ordem**

`spec.md` (escopo/decisões); `plan.md` (invariantes/gates); `tasks.md` (66 tarefas pendentes); `research.md` (alternativas/provas); `data-model.md` (schema/extensão e interfaces); `contracts/capture-operations.md` (API/CLI); `logic/restoration-and-identity.md` (policy/matching); `logic/motion-and-validation.md` (budget/runtime/validação); `logic/reuse-and-operations.md` (reuso/baseline/operações); `quickstart.md` (E2E/release); `.planning/memory/constitution.md` (seis princípios).

**Testes de contrato**

`tests/test_component_evidence_contract.py`:5 casos; helper travado `tests/component_evidence_fixtures.py`:0. Reader e matcher ficam verdes na Phase1; restauração na Phase2; identidade integrada na Phase3; ação/motion na Phase4; gerador na Phase5. Não editar contrato/helper.

Rodar `uv run --locked python -m unittest discover -s tests -p test_component_evidence_contract.py -v`. Integridade: `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 004-captura-componentes-estados-motion`. Conferir também slugs001/002/003 pelo mesmo wrapper. Estado inicial:4 NotImplementedError e1 AssertionError por motion não consumido; imports funcionam. Regressão existente:134 verdes,209,315s. Discovery completo inclui os cinco vermelhos até implementação.

**Stubs criados**

`website_downloader/restoration.py`:RestorationPort/restore_state; `website_downloader/component_evidence.py`:match_instances/build_action_motion/read_component_evidence. Corpos ainda NotImplementedError, sem integração ao motor. O C4 usa generate_design_system existente e exige que os dados novos cheguem ao catálogo. T004–T007 implementam o fundamento; T009 inicia a restauração.

**Armadilhas já mapeadas**

- Bootstrap desconhecido não autoriza fetch/GET live; ledger exato e guard CDP de redirects preservados. Matching é único/contextual, nunca primeiro índice/clone.
- Relatório/schema1 e motion003 permanecem; extensão004 é opcional/hash. Defaults e orçamento global por página/modo não reiniciam por ação.
- AssetBundle aplica inert e remove scripts. Motion usa wrapper autoral separado, hash e sandbox sem allow-same-origin; não relaxar CSP global. Prova local em `.cache/sdd-plan-004/platform-probe.json` é viabilidade, não E2E final.
- Runtime não pode bloquear hover nativo após reveal; fontes e conteúdo abaixo da dobra de iframe precisam de verificação própria. Interpolação não comprova timing/fidelidade.
- Baseline imutável indicada em `.cache/sdd-plan-004/baseline-location.json`:mediana30,906s;2 páginas/4 modos/12 estados/12 recursos/12 documentos; motion off. Comparar escopo e dispersão, não alegar ganho agora.
- Novos módulos browser_state/resource_ledger/operations e design_system/motion/runtime ainda serão criados. Não usar5001/acervo real nos testes. CLI separado não compartilha capacidade entre processos; paralelismo interno permanece sequencial salvo benefício demonstrado.

**Pendências do Analyze**

Nenhuma. Checagem final somente-leitura sem achados;73FR/20SC e nove stories têm tarefas, cinco contratos têm origem e fases, seis princípios cobertos.

**Gate de pronto**

Cinco contratos verdes, quatro locks íntegros, `npm.cmd test`, `npm.cmd run test:download`, smokes `smoke_design_system.py`, `smoke_capture_motion.py` e novo `smoke_component_capture.py`; benchmark equivalente e quickstart aprovados. Atualizar README/backlog/verification, conferir preservação e revisar visualmente desktop/mobile emulado, teclado/menos movimento e portabilidade HTTP. Build/lint/typecheck não existem como scripts atuais. Dispositivo físico/prova pública não são gates; aceite humano final permanece com o usuário.
