# Verificação — 001-website-downloader-captura-completa

A implementação usa Python 3.12, Flask, Playwright/Chromium 1.57, tinycss2 e Pillow. Execute na raiz `J:\MCP Design System`.

## Preparar

```powershell
uv sync --locked
uv run --locked python -m playwright install chromium
```

Preservar o acervo existente. Os testes usam TemporaryDirectory ou nomes de fixture exclusivos; o E2E limpa apenas os destinos cuja origem corresponde ao UUID da própria execução. Não encerrar serviços alheios para liberar portas.

## Gates reproduzíveis

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 001-website-downloader-captura-completa
uv run --locked python -m unittest discover -s tests -p test_capture_complete_contract.py -v
npm.cmd test
npm.cmd run test:download
```

Os cinco contratos cobrem snapshots fornecidos por adaptador sintético: preservação/CSS, frames/bases, concorrência, parcial/erro e crawl/both. Não editar testes/fixture/trava. A suíte completa acrescenta aquisição real local, controles por classe, CSSOM/shadow/canvas, isolamento offline, API e CLI. Não existem comandos atuais de lint/tsc/build: não aplicáveis. Hardware físico não é gate.

## E2E local

`tests/smoke_download.py` inicia servidores em portas livres e usa Chromium real:

1. CLI padrão e interface: JavaScript renderizado, CSS, imagens, repetição preservada e ZIP.
2. DOM inicialmente vazio: aguarda renderização útil.
3. Prazo curto real: guarda referência útil parcial, com `time_limit`.
4. Interface com ambos, páginas internas, limite 2 e estados 2 apenas na fixture: duas URLs compartilhadas, desktop/mobile separados.
5. Raw/rendered/offline, frames srcdoc aninhados, estados/screenshot/estilos, hashes de originais, shadow aberto e canvas.
6. Reabertura HTTP isolada, relatório de comparação e recurso ausente.
7. Expiração de sessões, consulta persistente, ZIP e reinício real de outro processo Flask.
8. HTTP 404: erro e relatório persistente sem site útil.
9. Evidências desktop/mobile e cópia completa da captura local em `.cache/website-downloader/evidence/complete/`.

A ordem das etapas é técnica; um resultado parcial da fixture rica é esperado, pois ela inclui faltas e limites intencionais. Não equivale a falha do teste.

## Revisão manual

```bash
bash .tools/start.sh
# Sem abrir navegador:
OPEN_BROWSER=0 bash .tools/start.sh
```

Abra http://127.0.0.1:5001. Confira desktop padrão, páginas internas desmarcadas e limites 5/1/600/20. Selecione a referência desejada e examine `index.html`, documentos por estado, screenshots, styles/tokens e `capture-report.json`. A interface oferece relatório e downloads dos artefatos. Capture novamente para obter outro destino, sem sobrescrita.

```powershell
uv run --locked python -m website_downloader https://exemplo.com --mode both --include-internal --max-pages 5 --max-depth 1 --timeout-seconds 600 --max-states 20
```

O comando acima é para a referência que o usuário escolher; não integra os testes automáticos locais. Casos reais permanecem evidência separada. Mobile é emulação. O usuário dá o aceite final, sem amostra obrigatória de cinco sites ou limiar de similaridade automático.

## Limitações explícitas

A cópia é referência visual com estados separados. Ações de negócio e formulários não são explorados. Shadow fechado, frames inacessíveis, rotas hash não reconhecidas, virtualização e recursos não obtidos aparecem no diagnóstico. Canvas é visual_only. Validador omitido na API de baixo nível é not_run/parcial; a produção fornece o validador real. Saldo inferior a um segundo não inicia Chromium. O serviço e seus relatórios persistentes são locais.

Os checkpoints de execução e comandos/resultados estão em plan.md e tasks.md. Aceite humano permanece pendente até decisão explícita.
