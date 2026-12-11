# Quickstart — feature 002

## Iniciar e usar

Na raiz do repositório:

```powershell
uv sync --locked
uv run --locked python -m playwright install chromium
npm.cmd start
```

Ou use `.tools/start.sh` no Git Bash. Abra http://localhost:5001.

1. Faça um download e use **Gerar design system desta captura**, ou selecione uma captura salva no painel **Design system da captura**.
2. Para uma captura antiga sem origem, informe a URL que identifica o site. Ela não será acessada.
3. Confira `design-system/original/<site>/`, o aviso de substituição e os limites. A geração nunca é automática.
4. Acompanhe etapas e tempo. Em queda dos logs, a consulta de status continua; isso não representa avanço da geração.
5. Abra catálogo e relatório. Tokens e exemplos têm links no catálogo. A lista **Design systems salvos** funciona depois de reiniciar o servidor.
6. Avalie os estados e exemplos: são estáticos, sem lógica JavaScript do site. Partial mostra faltas/diferenças; error conserva a saída anterior.

Mesmo site: um resultado, sem diretórios numerados. Nova saída útil parcial também substitui a anterior. Entradas, originais e arquivos não gerados no destino são preservados.

## Limites e evidências

Defaults: 300s / 80 contextos / 200 exemplos / 10.000 tokens / 512 MiB de saída / 64 MiB por arquivo / 20.000 arquivos / 2.000 elementos por contexto. Todos estão no painel e no relatório. O orçamento de tempo limita inspeção/validação; a finalização e publicação segura das evidências já obtidas podem ultrapassá-lo.

O catálogo usa fontes/cores locais e exemplares reais encontrados. Não identifica automaticamente toda a arquitetura da marca. Seletores incertos são context_only; legado sem modo permanece unknown. Falhas de isolamento visual, recursos ou validação ficam explícitas. A acessibilidade original dos exemplos não é redesenhada.

## Gates reproduzíveis

```powershell
npm.cmd test
npm.cmd run test:download
uv run --locked python tests/smoke_design_system.py
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 002-design-system-extracao-deterministica
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 001-website-downloader-captura-completa
```

Não há lint/tsc/build aplicáveis. Nenhuma nova dependência foi adicionada. Contratos/fixtures travados são imutáveis.

`smoke_design_system.py` usa raiz temporária e Chromium real: download desktop/mobile com estados, dois pontos de entrada, SSE/polling, fonte/CSS/imagem/pseudo-elemento, catálogo sandbox, saída movida HTTP/file, legado, A→B, erro vazio, lock entre processos, morte entre renames, reinício real e consulta persistente. Evidências em `.cache/design-system/evidence/002/`; resultado consolidado em [verification.md](verification.md).

## Aceite e retomada

Aceite final do usuário pendente. Testes locais não são prova em sites públicos. Para gerar a partir de uma captura real já salva, confira o destino: o derivado do mesmo site será substituído, conforme a decisão aprovada.

Para manutenção, leia plan/tasks e logic/publication.md. Não reinicie o serviço durante captura ativa. Não use o acervo real como fixture de testes nem remova dados alheios à execução.
