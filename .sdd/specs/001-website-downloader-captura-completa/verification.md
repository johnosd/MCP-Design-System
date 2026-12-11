# Evidências da execução — captura completa

Data: 2026-12-06. Escopo: implementação local de 001-website-downloader-captura-completa. Aceite humano: **pendente**. Git/branch indisponíveis neste diretório; estado testado identificado em `.cache/sdd-execution/code-final-sha256.json`.

## Gates

**Resultados finais:** 55/55 testes, incluindo cinco contratos; trava SHA256 íntegra; E2E Chromium local aprovado; start.sh e dependências verificados. O checkpoint Phase 8 de tasks.md e os logs abaixo contêm os comandos reproduzíveis:

```powershell
npm.cmd test
npm.cmd run test:download
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 001-website-downloader-captura-completa
uv sync --locked
uv run --locked python .cache/sdd-execution/check_start.py
```

- `.cache/sdd-execution/unit-final.log`: suíte completa, incluindo os cinco contratos.
- `.cache/sdd-execution/e2e-final.log`: UI/CLI com Chromium real e servidores locais.
- `.cache/sdd-execution/startup.json`: start.sh real, cwd externo, HTTP 200, sem abertura automática no teste.
- `.cache/sdd-execution/preservation.json`: SHA256 de spec, index raiz, start.sh e manifestos Node; versões observadas e diretórios do acervo.
- `.cache/website-downloader/evidence/complete/result.json`: resumo do E2E e identificação da captura local.
- `.cache/website-downloader/evidence/complete/capture/`: cópia revisável dos artefatos da fixture rica.
- `.cache/website-downloader/evidence/complete/ui-{desktop,mobile}.png`: interface nos dois tamanhos.

Não existem gates de lint/tsc/build nesta stack. A sintaxe Python e Bash foi verificada. A trava original foi conferida sem regravação; arquivos de contrato/fixture não foram alterados.

## WD-01 a WD-10

| Item | Implementação | Prova principal |
| --- | --- | --- |
| WD-01 — originais e referência | capture.py, ArtifactStore; raw/rendered/visual/offline separados | C1/C2; teste Chromium de JS; hashes de todos os recursos no E2E. |
| WD-02 — fidelidade/tokens | offline.py com tinycss2; analysis.py separado | C1; CSS media/import/escapes; teste de fonte com comparação idêntica; cadeia de redirecionamento CSS local. |
| WD-03 — frames | árvore, hosts gerados, bases por documento, srcdoc renderizado | C2; RichBrowserTests; iframe/nested reais no E2E. |
| WD-04 — prontidão/rolagem | sinais de conteúdo/fontes/imagens e estabilidade; containers e checkpoints | RichBrowserTests; SPA inicialmente vazia; prazo curto real; BudgetTests. |
| WD-05 — estados | reload por ação; descoberta conservadora; HTML/screenshot individual; modos separados | StateTests cobre menu/aba/accordion/dropdown/hover/foco; nenhum POST; E2E both. |
| WD-06 — estilos | propriedades computadas, pseudo-elementos e grupos inferidos com origem | StyleTests; AnalysisTests; styles/tokens no E2E e downloads pela UI. |
| WD-07 — recursos modernos | corpos em disco; versões e aliases por contexto; shadow/CSSOM/canvas | ModernTests; fonte real do pacote Playwright; canvas tainted real; imports cíclicos/srcset; teste de CSS redirecionado. |
| WD-08 — validação offline | servidor próprio, rede externa/SW bloqueados, imagens/diff por contexto | ValidationTests: caso idêntico, remoto bloqueado, arquivo local ausente, dimensões diferentes; E2E. |
| WD-09 — páginas internas | BFS, origem final, queries, âncoras e limites compartilhados | C5; GraphTests/ApprovedLimitTests (5 páginas); ApprovedBudgetTests (600s compartilhados); redirect externo bloqueado antes do envio. |
| WD-10 — diagnóstico | relatório durável, partial/error, pendências, transformações, acceptance.pending | C4; API/CLI; expiração, ZIP, reinício real e comparação de todos os arquivos do ZIP com disco no E2E. |

## SC-001 a SC-011

| Critério | Evidência |
| --- | --- |
| SC-001 | Tabela WD acima e Coverage FR/SC em tasks.md. |
| SC-002 | Contratos C1/C2/C3; hashes dos recursos e invariância de originais; reabertura visual sem colisões. |
| SC-003 | Chromium local: inserção tardia, wrapper, srcdoc/nested e container rolado; conteúdos esperados afirmados, não apenas falha relatada. |
| SC-004 | StateTests por classe; todo estado captured contém documentos e PNG; observações ligadas a página/modo/estado/frame/elemento. |
| SC-005 | Shadow aberto e cor computada conferidos offline; CSSOM e CSS em cadeia; fonte usada; srcset; canvas exportável e screenshot por origem cruzada. |
| SC-006 | C5 e E2E: duas URLs, cada uma desktop/mobile, artefatos distintos. |
| SC-007 | Default single URL; limite padrão 5; depth1; relógio de 600 com saldo 600/260 entre modos; timeout real de 3s; nenhuma espera de dez minutos necessária ao teste de regra. |
| SC-008 | Contextos, bloqueios, arquivos ausentes e screenshots/diffs persistidos; diferenças tornam parcial, sem nota de aceite. |
| SC-009 | Contrato C4, faltas intencionais, timeout útil e HTTP404; nomes exclusivos, acervo preservado. |
| SC-010 | Reinício de outro processo Flask; relatório e ZIP reconstruídos do disco, com os arquivos conferidos byte a byte. |
| SC-011 | Interface/CLI exibem caminhos, razões e evidências; acceptance.pending. Decisão humana ainda não recebida. |

## Correções encontradas pelos testes

- Escapes da fixture CSS adicional e busca de texto também presente no script foram corrigidos nos testes destravados; nenhum contrato foi editado.
- Nome de pasta foi restabelecido na convenção anterior (caminho limpo até 30 caracteres).
- Navegação redirecionada escapava da interceptação comum: passou a ser bloqueada em Fetch.requestPaused/CDP; o servidor externo local recebe zero requisições no teste.
- Raiz de rolagem aparecia duas vezes: passou a ser deduplicada para evitar falsas lacunas.
- Fonte real revelou alteração de quirks/standards e encoding: doctype original preservado na cópia visual e UTF-8 declarado na cópia offline; a comparação voltou a ser idêntica.
- Recursos redirecionados preservam aliases e usam a base final da folha, com isolamento por contexto.
- Capturas úteis e estados já concluídos sobrevivem ao deadline; estado sem screenshot não é rotulado captured. Saldo inferior a 1s não lança Chromium.

## Limites da prova

Mocks/contratos são prova de regras; Chromium local prova os casos controlados. Nenhuma captura pública foi executada nesta entrega. Mobile é emulação, sem prova em dispositivo físico.

A ferramenta produz referência visual, sem backend/interatividade offline equivalentes. Roots fechados, conteúdo inacessível, rotas hash não reconhecidas, limites e virtualização ficam explícitos. Comparação de pixels é diagnóstico, não aceite. A fixture rica é propositalmente parcial. Testes aprovados não significam cobertura universal dos sites nem aprovação do usuário.

## Revisão e próximo estágio

Abrir `bash .tools/start.sh` e escolher as referências para avaliação humana. A pasta de evidências local também pode ser revisada sem coletar sites externos. O próximo estágio técnico é `$sdd-converge 001-website-downloader-captura-completa`; esta execução não o marcou automaticamente nem deu aceite.

Sugestão de agrupamento caso o projeto passe a usar Git: `feat: ampliar captura visual e diagnóstico do Website Downloader`, incluindo módulos, testes e documentação. Nenhum commit foi criado.
