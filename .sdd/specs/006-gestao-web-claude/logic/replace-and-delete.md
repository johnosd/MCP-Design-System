# Lógica — exclusão, substituição e ocupação

Estas regras protegem o acervo (constitution II). Não simplificar.

## Ocupação (`website_downloader/busy.py`)

Travas em **arquivo**, para valer entre o servidor e o CLI, com leitores e escritor
por chave. `msvcrt` não tem trava compartilhada, então cada leitor tem o seu arquivo:

```
pasta: <root>/.cache/library/locks/<chave>/        chaves: site-<item_id>, ds-<ds_id>
hold(root, keys, exclusive) -> token              # tudo ou nada; BusyError se não der
release(token)

leitor:  trava w.lock (LK_NBLCK; falhou -> BusyError) -> cria e trava r-<uuid>.lock
         -> solta w.lock
escritor: trava w.lock e mantém -> para cada r-*.lock: tenta travar;
          conseguiu = leitor morto, apagar; falhou = BusyError (soltar tudo)
```

O sistema operacional solta a trava quando o processo morre, então queda não deixa
item preso. Mesmo padrão `msvcrt`/`fcntl` de `publication.py:transaction`. O CLI
(`__main__.py:operations_main`, `reprocess` e `complement`) toma a trava
compartilhada na captura de origem e sai com código 2 se ela estiver ocupada.

| Operação | Trava |
| --- | --- |
| reprocessar, complementar, gerar DS, Claude | compartilhada na captura de origem |
| Claude | exclusiva em `ds:<id>` (versão) |
| recapturar, excluir captura | exclusiva na captura |
| excluir DS | exclusiva em `ds:<id>` + `publisher.transaction(site_key)` |

Quem roda em thread recebe o `release` e o chama em `finally` (inclusive em
`process_download`, `GenerationJobs._run` via `on_finish`, e no job do Claude).

## Publicação interrompida

Pasta com `.publishing` cujo `mtime` passa de 5 minutos é listada como `incomplete`
e só pode ser excluída (publicar leva segundos). Mais nova que isso: oculta, pois
pode ser uma captura em andamento em outro processo.

## Excluir

```
resolve item pelo id varrendo os filhos diretos da raiz (nunca montar caminho com texto do cliente)
recusar se o próprio item for link/junction
hold exclusivo (e dos design systems marcados: TODOS antes de apagar qualquer um)
retrying_replace(item, .cache/library/trash/<uuid>)   # atômico: some inteiro ou não some
    PermissionError persistente -> 409, item intacto e visível
shutil.rmtree(trash, onexc=limpar_somente_leitura)    # não segue junctions no 3.12
    falhou -> fica para purge_trash() no startup; a exclusão já valeu
remover entrada de sites/.library.json
```

## Troca de pasta (`website_downloader/dirswap.py`)

Usada pela recaptura e pela publicação da versão do Claude.

```
swap(new_dir, target, work=.cache/library/swap):
    tx = uuid4
    journal {tx, target, new_dir, backup, phase:"prepared"}   # atomic_json
    se target existe: retrying_replace(target, backup); phase="old_moved"
    retrying_replace(new_dir, target); phase="committed"
    except: se backup existe e target não: os.replace(backup, target); relançar
    rmtree(backup); apagar journal

recover():                       # no startup e antes de listar
    para cada journal:
        target ausente e backup presente -> os.replace(backup, target)
        target presente e backup presente e phase=="committed" -> rmtree(backup)
        apagar journal e sobra em rc/<tx>
```

`os.replace` exige origem e destino no mesmo volume: tudo sob `<root>`.

## Recapturar

```
opções = report antigo["options"] (CaptureOptions.from_dict), com parallelism das configurações atuais
legado sem report: settings.capture + URL conhecida (override ou corpo) + mode de capture.json
contextos de complementação NÃO se aplicam: é uma captura nova completa
hold exclusivo; enfileirar pelo mesmo _enqueue (vaga, logs, SSE)
runner:
    staging = .cache/library/rc/<tx8>/sites
    result = capture_with_options(opções, sites_dir=staging,
                                  cache_dir=.cache/website-downloader,   # parâmetro novo
                                  log_callback=log, capture_id=cid)
    se result.output_dir is None -> devolver result (anterior intacta; diagnóstico persistido)
    swap(result.output_dir, sites/<nome_antigo>)
    devolver CaptureResult com output_dir=sites/<nome_antigo> e report_path atualizado
```

“Conteúdo útil” é exatamente `output_dir is not None` (complete ou partial). Parcial
substitui: decisão do usuário. Exceção, cancelamento ou queda antes do `swap` não
tocam a anterior. A captura nova nunca aparece em `sites/` antes da troca.

## Publicação do design system sobre catálogo antigo

`generate_design_system` preserva arquivos não gerados, mas `design-system.html` é
fixo e **é sobrescrito**. A UI pede confirmação quando `replaces_manual` for true.
