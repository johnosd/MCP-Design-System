# Gestão pela aplicação web — decisões de 12/12/2026

Fonte: entrevista em `.sdd/specs/006-gestao-web-claude/spec.md`.

- Excluir apaga de vez, sem lixeira. Recapturar substitui sempre que houver conteúdo útil, mesmo parcial; erro preserva. Exigiu a constitution 2.0.0.
- O app web aciona o Claude Code local (sem chave de API) para uma versão separada do design system, com evolução livre e acesso permitido ao site ao vivo. Muda a decisão das features 002/005 de o projeto não acionar LLM.
- O usuário quer saber a URL de origem de cada site; capturas antigas sem relatório precisam de preenchimento manual.
- Fato observado: a captura padrão é desktop com uma página, então paralelizar só páginas e modos não acelera o caso padrão; estados e verificações também precisam entrar.

## Planejamento da 006 (12/12/2026)

- Tempos reais nos relatórios: estados 62–105 s e reescrita offline 16–89 s dominam; a reescrita é CPU pura (BeautifulSoup), threads não ajudam.
- `claude -p --safe-mode --restricted --permission-mode dontAsk` (CLI 2.1.346) confina leitura e escrita ao `cwd` e usa o login do plano. Provado em pasta descartável. `--restricted` ignora o modelo do usuário; passar `--model`.
- `generation-report.json` chega a 145 MB e `/design-system-api/sites` o carrega inteiro; não reutilizar para listagens.
- Linha de base antes da 006: 295 testes em cerca de 13 min, travas 001–005 íntegras.
- Testes que trocam `web.threading.Thread` trocam o módulo `threading` global.
- Base de `tests/benchmark_parallel.py` em grau 1: A 75,5 s, B 19,4 s (dispersão < 2%).
