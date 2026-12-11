# Lógica — reutilização, benchmark e operações

## Deduplicação com versões

Não remover interceptação para recuperar cache HTTP. O cache é privado à captura/contexto e evita rede em leituras elegíveis de restauração. Variação por URL/método/partição/headers relevantes e sequência de versão impede servir bytes errados. Vary desconhecido, `no-store`, resposta de serviço sem chave exata ou corpo ambíguo não autoriza cache de rede genérico. Para bootstrap já gravado, replay é reprodução daquela observação, identificado como tal, não nova resposta da origem.

Persistir uma vez cada blob original por hash e reutilizar referências; não regravar a cada registro. Asset transformado considera base/política/contexto. Índices por chave e listas `used_by` permitem compartilhar sem perder variantes. Parse de CSS pode ser memoizado por bytes e versão do parser; resolução de URLs por base/contexto continua separada. Agregar issues por `(code,resource_identity,context,cause)` com count/occurrences e limite explícito de detalhe, mantendo reasons legíveis.

## Reprocessar sem reaquisição

`operations.py` expõe `reprocess_capture(source,operation,*,sites_dir,limits,validator,log)` e `complement_capture(source,gap_ids,*,limits,adapter,validator,log)`. Fonte vem do registry de IDs, nunca path arbitrário da API. Reutilizar ArtifactStore para destino exclusivo; novo relatório anota source fingerprint/parent e arquivos reaproveitados. Copiar/linkar somente arquivos declarados e verificados, sem symlink/junction e sem copiar workspaces/acervos inteiros.

Transform usa rendered/visual existentes e inventário de recursos; analyze usa observações/declarações disponíveis; validate usa referências já observadas. Se não existem regiões/tempos, não criá-los como prova. Não executar scripts da origem em nenhum reprocess. Nova geração continua API002 e não precisa criar outra captura para existir.

Complement escolhe gaps do relatório, deriva plano de URLs/modos somente da fonte e executa observação nova sob scheduler existente. Não trocar a entrada automaticamente do gerador nem publicar DS como efeito colateral. Reuso de dados antigos consta em provenance; nenhuma associação temporal/instância entre sessões é promovida sem evidência.

## Benchmark fixado antes da implementação

1. Preservar fixture003 estática/hash e suas baseline/after históricas; não sobrescrever esses arquivos. Novo runner `tests/benchmark_component_capture.py` escreve exclusivamente `.cache/capture-components/benchmark/<run-id>/`.
2. Registrar baseline do motor atual antes de integrar os stubs: warmup1 e3 execuções medidas do cenário estático equivalente, com2 páginas, ambos modos,2 estados adicionais e motion off. Reutilizar bytes da fixture de `tests/benchmark_capture.py`, mantendo o runner antigo intocado. O runner novo pode importar suas constantes/helper de cobertura, mas não chamar seu `main`, que sobrescreve os caminhos antigos.
3. Cenários novos separados: shell/frame com payload; clique/painel de250ms com reversão/loop; frame longo com reveal. Os hashes e configurações ficam fixos no início. Cobertura inclui famílias, estados úteis, documentos, versões de recursos, fases, validações e falhas, não apenas número de arquivos.
4. Após otimizações, repetir condições e3 rodadas; mediana inferior no cenário equivalente sem perda de cobertura/fidelidade é o gate SC-012. Mostrar dispersão e não alegar significância se a diferença estiver dentro da variação; repetir justificadamente se não houver evidência clara. Não escolher a rodada favorável ou contar abandono como ganho.
5. Para novos detalhes, medir custo incremental e diversidade dentro do mesmo orçamento separadamente. Sob um/dois jobs, registrar elapsed, pico RSS/CPU quando medível e I/O/bytes/contadores do pipeline; limitação da medição deve ficar explícita. Não introduzir dependência de monitoramento obrigatória.

O baseline atual da feature004 não é o número histórico de18,69%. É o artefato novo criado antes da alteração do motor. Testes sintéticos não substituem benchmark real local, e benchmark local não promete desempenho público universal.

## Capacidade

Manter padrão de um contexto ativo por captura e scheduler web com duas vagas. Reprocess/complement participam da mesma admissão; geração mantém exclusão por site já existente. Não compartilhar BrowserCaptureAdapter entre threads ou loops. CLI separado continua sem coordenação global distribuída; explicitar isso no README.

Paralelismo interno é uma hipótese a experimentar depois das otimizações, sob flag técnica de ensaio e nunca ativada automaticamente. Se o ganho não for demonstrado com cobertura equivalente sob um/dois jobs, manter sequencial e registrar a decisão. O10 continua exigindo operações locais/complementação e capacidade testadas, não mais threads.
