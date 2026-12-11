# Handoff — feature003 implementada

Concluída em 07/12/2026, em modo contínuo autorizado pelo usuário. Workspace sem Git. Não reiniciar o trabalho como planejamento ou tratar contratos como stubs/vermelhos.

- `tasks.md`: 29/29; backlog Implementada. `plan.md`: checkpoints das seis fases e estado final.
- `verification.md`: resultados, limites, hashes, medições e prova pública. Aceite humano pendente.
- Suíte final127/127, complementares10, smokes de download/geração/três abas aprovados; três locks íntegros.
- Benchmark off37,547 →30,531s (-18,69%), cobertura equivalente. Auto em fixture estática30,391s; não é prova de custo em cena animada nem de auto mais rápido que off.
- Aura:36 efeitos com gatilho/interpolação verificados offline na derivação local;33 evidências e5 não verificados. Verdant: nenhuma animação do conteúdo comprovada nessa janela. Ambas as capturas públicas parciais.

## Arquivos e evidências

`website_downloader/capture_jobs.py`, `browser_session.py`, `browser_capture.py`,
`browser_scripts.py`, `motion.py`, `motion_runtime.js`, `capture.py`, `offline.py`,
`validation.py`, `app.py` e UI. Contratos003 travados em
`tests/test_capture_motion_contract.py`; complementares em
`tests/test_capture_motion.py`; E2E em `tests/smoke_capture_motion.py`.

`.cache/capture-motion/` guarda baseline imutável, benchmarks, logs, smokes,
hashes e capturas públicas. `public/reviewed-result.json` aponta as derivações
finais; os relatórios originais de aquisição estão em `public/captures/` e em
`provenance/acquired-report.json` de cada revisão. Nenhum acervo legado foi
substituído. Não regravar contratos para contornar falha.

## Invariantes para manutenção

Uma sessão/loop/browser por captura; contexto isolado por URL/modo. Fechar
adaptador também em uso direto. Fila web começa prazo de aquisição só ao liberar
vaga; processos CLI separados não compartilham scheduler.

Scripts da origem continuam removidos. Replay usa dados permitidos e runtime
autoral, sem eval/Function/requisições de negócio. Frames locais sanitizados têm
sandbox controlado; frames/srcdoc e object/embed sem cópia sanitizada são
inativados. Direção de scroll é observada; falta de direção não é inferida.

Transições mantêm estado final sem handlers originais. Históricos que disputam
propriedades são acionados separadamente. Menos movimento mostra conteúdo útil.
Validação de replay é separada do pixel diff JS-off, exige gatilho e mudança real;
recursos bloqueados continuam lacuna global. `reproduced` não significa clone
integral nem aceite humano.

Não houve deploy ou reinício do servidor já existente. Reiniciar uma instância
já aberta é necessário para carregar o novo código. Próxima ação é a avaliação
do resultado pelo usuário; `sdd-converge` pode ser solicitado separadamente.
