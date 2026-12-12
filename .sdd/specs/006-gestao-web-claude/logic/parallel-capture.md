# Lógica — captura paralela

Regra de ouro (FR-019): o grau muda **quando** o trabalho acontece, nunca **o que**
sai. Resultados são integrados na ordem original (página, modo, ação), não na ordem
de conclusão.

## Grau

- `CaptureOptions.parallelism`: inteiro 1–6, padrão 3. **1 = caminho sequencial
  atual**, na mesma página e contexto de hoje.
- É o total de contextos de navegador ativos de uma captura: um
  `asyncio.Semaphore(grau)` compartilhado por jobs de página/modo e lanes de estado.
- Teto da máquina: `threading.BoundedSemaphore(6)` no processo. Cada captura sempre
  tem 1 e toma extras sem bloquear; o efetivo vai para
  `performance.counters['parallelism_effective']`.

## 1. Páginas e modos

`BrowserCaptureAdapter.capture_many(jobs, remaining_seconds) -> [PageSnapshot]`,
com `jobs=[(url, mode)]`, via `asyncio.gather` no runner do próprio adaptador.

Todo o estado por captura é atributo de `self`, redefinido no começo de `_capture`.
Cada job roda em `fork = copy.copy(self)`, compartilhando `_session`,
`_playwright`, `performance` e a pasta de corpos.

**Armadilhas:** criar `_body_dir` **antes** de copiar (senão cada fork cria a sua e
`close()` não limpa); dar `_ready_cache` próprio a cada fork.

`_acquire` usa `capture_many` só quando o adaptador o tem e grau > 1 (fakes dos
testes continuam sequenciais). Lote = próximas URLs da fila, sem passar de
`max_pages`. `page_id`, `visited`, origem, issues e links são tratados **ao
processar** os resultados, na ordem da fila, com o mesmo código de hoje; um item
cujo destino final já foi visitado por um anterior do lote é descartado sem contar.

## 2. Estados

Antes de despachar (tudo determinístico):

1. `selected, omitted = select_actions(...)` como hoje.
2. Orçamento de motion decidido por ação: as primeiras ações de cada par
   `(frame_ref, kind)`, em ordem, recebem imagens enquanto
   `len(frames)+2 <= max_motion_frames`; cada uma recebe
   `segundos_restantes / vagas`. Os bytes restantes são divididos igualmente.
3. `storage = await context.storage_state()` (cookies e localStorage).

Lane (`K = min(grau, len(selected))`, K>1): `copy.copy(run)` com contexto e página
próprios (`storage_state=storage`, mesmos init scripts, `route`, guarda CDP e
handler de resposta, extraídos para `_open_page`), consumindo ações em ordem.
`READ_ONLY` só entra na exploração, como hoje.

Cada ação produz um `LaneResult`: state snapshot, issues, resources, checkpoints,
representations e chamadas de evidência. `_styles` e `_collect_action_motion`
escrevem em `self._evidence`: a lane usa um gravador com a mesma superfície
(`add`, `bundle`, `mode`) e a integração reaplica no coletor real.

Integração, na ordem das ações:

```
breaker = RestorationFailures()
para action, result em ordem:
    se breaker.blocked(action.frame_ref):
        estado = ignored/restoration_repeated_failure (+ mesma issue de hoje); descartar result
        continuar
    aplicar result (states, issues, resources, checkpoints, representations, evidência, motion)
    registrar ou zerar breaker conforme result
```

Assim o circuito dá o mesmo veredito que a execução sequencial. A integração roda em
`finally`: estourado o prazo, o que terminou é preservado, na ordem.

## 3. Transformação offline

Com grau > 1 e 4 ou mais documentos, `rewrite_html` roda em
`ProcessPoolExecutor(max_workers=min(grau, max(1, cpu-1)))`. Worker é função de
módulo (Windows usa spawn) e devolve `(html, issues, transformations)`.

`rewrite_html` hoje não repete `resource_missing` de um mesmo `resource_url` porque
recebe a lista compartilhada: a integração repete essa regra ao juntar. Falha do
pool (`BrokenProcessPool`) → refazer sequencialmente. A escrita dos arquivos fica no
processo principal, em ordem.

## 4. Validação offline

`OfflineValidator`: contextos de estado em `asyncio.gather` com semáforo; cada um
com listas próprias de `blocked_requests`, `missing_files`, `errors`; concatenar na
ordem original. Motion continua sequencial. Grau lido de
`report["options"].get("parallelism", 1)`.

## Testes que o executor escreve (além do contrato)

- `tests/test_capture_parallel.py`: breaker reproduzido em ordem com resultados
  fora de ordem; lote de páginas respeita `max_pages` e redirect duplicado; dedupe
  de issues na transformação; prazo estourado preserva estados concluídos; pasta de
  corpos única removida no `close()`.
- `tests/benchmark_parallel.py`: cenários A (3 páginas, desktop+mobile) e B (1
  página desktop, 8 estados), atraso de 300 ms por resposta, aquecimento + 3 rodadas
  de grau 1 e 3; falha se a cobertura diferir; reporta medianas. Metas: A ≥ 40%
  (SC-005), B ≥ 20% (SC-006). Se não atingir, registrar os números e **não**
  afrouxar cobertura, prontidão ou validação.
