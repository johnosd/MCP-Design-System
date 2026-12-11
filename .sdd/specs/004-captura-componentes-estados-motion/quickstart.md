# Quickstart de verificação — feature004

Este roteiro é gate para execução, não afirma que as funcionalidades004 já existem. Planejamento deixa cinco contratos vermelhos e stubs não integrados.

## Preparação

1. Usar `J:\MCP Design System`, Python3.12+, ambiente `uv sync --locked` já existente e Chromium instalado. Sem serviço remoto/credencial/LLM.
2. Ler spec/plan/tasks/handoff e constitution. Conferir hashes/locks; preservar fontes e acervo. Não reiniciar nem encerrar a instância do usuário como parte dos testes.
3. Usar servidores efêmeros e diretórios próprios de teste. Registrar versões/configuração/horário. Scripts que criam saídas usam `.cache/capture-components/` e pastas temporárias da execução.
4. Relê a baseline004 em `.cache/sdd-plan-004/baseline-location.json`; não sobrescrever. Fixture003 histórica e benchmarks anteriores permanecem intactos.

## Contratos e regressões

```powershell
uv run --locked python -m unittest discover -s tests -p test_component_evidence_contract.py -v
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .planning/scripts/powershell/check-contract-tests.ps1 -Slug 004-captura-componentes-estados-motion
```

No planejamento:4 NotImplementedError e1 AssertionError esperados. Na conclusão:5/5 verdes e lock íntegro. Conferir locks001/002/003 pelo mesmo wrapper. Rodar `npm.cmd test` na conclusão; scripts build/lint/typecheck não existem no projeto e não são gates inventados.

## Fluxo ponta a ponta após implementação

1. Fixture local de shell faz leitura GET e cria frame tarde. Capturar desktop e mobile com limites declarados; abrir menu por clique, mover foco por teclado e explorar hover onde aplicável. Reordenar frames/irmãos/IDs duplicados em fixture complementar; alvo certo ou lacuna, nunca primeiro nó arbitrário. Servidor registra zero mutações e zero GET de negócio decorrentes da exploração.
2. Conferir captura inicial + estados, pacote004/hash, relação de disparador/alvo, fontes/ícones locais, estrutura de hero/grid e variantes. Original conserva seus bytes; IDs da derivação não são inseridos no original.
3. Observar transição de250ms, atraso, reversão, loop, SVG stroke e pseudo opacity/transform. Verificar tempos e limites globais de motion; fases não obtidas são lacunas. Sequência igual/única não é prova de mudança.
4. Gerar DS pelo botão após captura e pela seleção de captura salva. Nada visita o site. Catálogo tem estáticos lado a lado e iframe animado: play, pause, replay e menos movimento funcionam no browser real e por teclado. Script original malicioso não executa; runtime não lê pai/armazenamento da aplicação nem acessa rede.
5. Mover o diretório gerado para pasta de teste, servir por HTTP local e bloquear qualquer rede fora desse servidor. Fontes, recursos, exemplos e controles continuam utilizáveis. Conferir CSP/manifest hash e que documentos estáticos mantêm script-none. Não exigir file:// como forma não documentada.
6. Fixture de iframe longo: comparar início/meio/fim ou reportar áreas não observadas. Remover região abaixo da dobra, trocar fonte e alterar timing/repouso: validação detecta ou declara que não verificou; interpolação isolada não aprova timing.
7. Reprocessar material salvo localmente; observar zero aquisição externa, novo ID/provenance e original intacto. Complementar gap pelo botão explícito: novos escopo/limites e observação própria; não misturar conteúdo ou regenerar DS automaticamente.
8. Dois jobs ativos, terceiro em fila e falha isolada: capacidade2, fila não gasta prazo, liberação em finally. Reprocess/complement não criam pool independente; CLI separado continua sem coordenação entre processos.
9. Gerar B após A para mesmo site, interromper antes da publicação e conferir arquivo alheio: único destino ativo, falha preserva A, sucesso útil substitui somente arquivos gerados. Legado continua utilizável com limitações explícitas.

## Comandos reais do gate final

```powershell
npm.cmd test
npm.cmd run test:download
uv run --locked python tests/smoke_design_system.py
uv run --locked python tests/smoke_capture_motion.py
uv run --locked python tests/smoke_component_capture.py
uv run --locked python tests/benchmark_component_capture.py --baseline <baseline004> --runs 3
```

Os dois últimos runners serão criados nas tasks. Novos arquivos não travados não substituem os cinco contratos; o executor não pode editar contrato/fixtures travadas. E2E deve verificar artefatos e eventos, não apenas screenshots ou API mockada. Para browser real, usar as ferramentas/servidores já existentes no projeto; nenhuma interação com serviço público é necessária.

## Checklist transversal

- Etapas/story concluídas e evidências ligadas às tasks; todo FR/SC rastreado.
- Contratos004 verdes e quatro locks íntegros; regressão existente verde.
- Runtime/dependências/navegador verificados; erros de ambiente separados de defeitos.
- Baseline/after com escopo e coverage equivalentes; custo novo separado; não somar etapas inclusivas.
- Sem domínios/classes/templates particulares em política do motor; cada classe reproduzida em fixture e com contraprova.
- Hashes de originais, acervos não alvo, spec/contratos antigos preservados; limpeza só da execução.
- Inspeção visual das imagens/páginas em desktop/mobile emulado, foco/teclado/menos movimento, sem ocultar gaps; não declarar leitor de tela/dispositivo físico sem prova.
- README e backlog coerentes com implementação; locais de capturas/relatórios/ZIP persistentes consultáveis após reinício de **servidor de teste**.
- Relatório diferencia testes sintéticos, Chromium local, provas públicas e aceite humano. Aceite final continua com o usuário.
