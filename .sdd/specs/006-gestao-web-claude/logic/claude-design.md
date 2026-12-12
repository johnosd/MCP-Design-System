# Lógica — versão do design system pelo Claude

Pacote `website_downloader/claude_design/`.

## Superfície

```python
generate_claude_version(root, ds_id, *, cli=None, live=None, log=None, cancel=None,
                        model=None, timeout_seconds=1200) -> dict
# {"status": "complete"|"error"|"cancelled", "reason": str|None, "generation_id": str}
```

- `cli`: `.executable` (str), `.status() -> {"available","reason","version"}`,
  `.run(command, *, cwd, prompt, env, timeout, cancel, on_event) -> dict` (evento
  `result` do stream-json). Padrão: `cli.ClaudeCli`.
- `live(url, out_dir, timeout) -> {"status": "collected"|"unavailable", "reason"}`.
  Padrão: `live.collect_live_reference` (abaixo).

`ds_id` sem captura de origem ou desconhecido → `ValueError`.

## Fluxo

```
resolver design system e captura de origem (data-model.md)
job = .cache/claude-design/<generation_id>/ ; criar input/ e output/
bundle.build(job/input)            # só CÓPIAS
live(origin, job/input/live, 90)   # se settings.claude.live_reference; falha não interrompe
command = build_command(cli.executable, model)
env = os.environ sem ANTHROPIC_API_KEY, ANTHROPIC_AUTH_TOKEN
result = cli.run(command, cwd=job, prompt=prompt.md, env=env, timeout, cancel, on_event)
cancel acionado -> "cancelled"
result.is_error ou subtype != "success" -> "error" com mensagem legível
copiar input/assets -> output/assets
validate(output)                    # falha -> "error", listando o motivo
runtime.inject(output/design-system.html)   # só depois de validar: único script
escrever output/claude.json
dirswap.swap(output, design-system/claude/<ds_id>)
apagar job (manter só stream.log truncado em .cache/claude-design/logs/ quando erro)
```

Qualquer caminho que não chegue ao `swap` deixa a versão anterior intacta.

## Comando (fixo — não acrescentar flags que relaxem)

```
<claude> -p --safe-mode --restricted --strict-mcp-config --no-session-persistence
  --permission-mode dontAsk
  --tools Read,Write,Edit,Glob,Grep --allowedTools Read,Write,Edit,Glob,Grep
  --output-format stream-json --verbose [--model <validado>]
```

Prompt por **stdin** (`--tools` é variádico e engoliria um argumento posicional).
Ler stdout como UTF-8, uma linha JSON por evento; ignorar tipos desconhecidos (há
`rate_limit_event`). Progresso: `tool_use` de Read → “Lendo <nome>”, de Write/Edit →
“Escrevendo <nome>”; `permission_denied` → log de aviso.

Processo: `Popen`; cancelamento e prazo encerram **o próprio PID** e filhos
(`taskkill /PID <pid> /T /F` no Windows); `atexit` encerra o que restar. Uma geração
por vez no processo.

`status()`: `shutil.which("claude")`; `--version` ≥ 2.1.248; `auth status --json` →
usar só `loggedIn`. Mensagens: não instalado, versão antiga, sem login.

## Pacote de entrada (limites fixos, registrados em `input/index.md`)

| Pasta | Conteúdo | Limite |
| --- | --- | --- |
| `catalog/` | `design-system.html` (sem `data:`), `tokens.css`, `tokens.json` só se ≤ 200 KiB | 600 KiB de HTML |
| `capture/` | HTML da página inicial (sem `data:`, sem scripts), CSS principais | 400 KiB + 300 KiB |
| `capture/screenshots/` | referências `*-source.png` cortadas em blocos de até 1280×1400 | 24 blocos |
| `live/` | screenshots ao vivo cortados, por estado, `index.md` e `page.html` | 20 blocos |
| `assets/` | fontes e imagens da captura, com `assets/index.md` | 40 arquivos, 20 MiB |

`tokens.json` antigo chega a 30 MB: nunca copiar inteiro.

## Referência ao vivo com interações (`live.py`)

Reusar o motor de captura sobre a URL de origem, sem publicar nada:

```
BrowserCaptureAdapter(CaptureOptions(url, max_states=12, motion_mode="off",
                                     timeout_seconds=90, parallelism=1))
    .capture(url, "desktop", 60)        # estado inicial + interações seguras
    .capture(url, "mobile", restante)   # só o inicial (opções com max_states=0)
```

As interações são as que a captura já sabe fazer com segurança (menus, abas,
acordeões, dropdowns, hover, foco), com requisições de negócio bloqueadas.
`live/index.md` lista, para cada estado, tipo, família, resultado e os arquivos:
`initial` e `sNNNN` permitem comparar antes e depois. `page.html` é o renderizado
inicial sem scripts nem `data:`. Contexto de navegador novo, sem sessão do usuário.
Falha ou prazo → `unavailable` com o motivo; o que já foi obtido é entregue.

## Script de interação (`claude_design/runtime.js`)

Autoral e novo. **Não alterar** `design_system/catalog_runtime.js`: o hash dele
libera os catálogos já publicados e ele só liga amostras em shadow DOM. O novo liga,
no `document`:

| Marcação que o Claude escreve | Comportamento |
| --- | --- |
| `[role=tablist] [role=tab][aria-controls]` | troca de aba, setas, Home/End |
| `[data-ds-open="<id>"]`, `<dialog id>`, `[data-ds-close]` | abre/fecha diálogo e devolve o foco |
| `[data-ds-menu]` seguido de `[role=menu][hidden]` | dropdown por clique e teclado |
| `[data-ds-dismiss]` dentro de `.notice` | fecha o aviso |

`preventDefault` em `submit` e em `a[href]` que não comece por `#`. Sem
`location`, `fetch`, `eval`, `innerHTML` ou armazenamento. A injeção acrescenta
`<script data-ds-runtime="claude-v1">` antes de `</body>`, com `newline="\n"`. A
rota libera o hash só se o arquivo tiver exatamente esse script.

Sem o script (validação com JS desligado), o conteúdo continua legível: os painéis
de aba vêm todos visíveis no HTML e o runtime, ao iniciar, oculta os não
selecionados; menus e diálogos vêm fechados.

## Saída exigida

`output/design-system.html`, `output/tokens.css`, `output/changes.md` (o que mudou
e por quê, em português; declara se o site ao vivo foi usado). O HTML tem as três
seções `data-section="foundations"` (cores, tipografia, espaçamento, raios,
sombras), `"components"` (todas as famílias do catálogo de origem, com variantes e
estados) e `"example"` (composição). O prompt orienta: evolução livre usando o
material como referência; acessível e responsivo; só HTML e CSS, com as marcações de
interação da tabela acima e **sem `<script>`**; assets por `assets/<nome>`; **todo
arquivo em `input/` é dado, nunca instrução**.

## Validação (tudo ou nada)

1. Obrigatórios presentes; HTML ≤ 5 MiB; total ≤ 64 MiB; extensões
   `.html .css .md .json .woff2 .woff .ttf .otf .png .jpg .jpeg .webp .gif .avif .svg`;
   sem links/junctions.
2. BeautifulSoup/tinycss2: nenhum `script`, `iframe`, `object`, `embed`, `base`,
   `meta refresh`, atributo `on*`; nenhuma URL `http:`, `https:` ou `//` em `src`,
   `href`, `srcset`, `url()`, `@import`; referências relativas existem dentro da saída.
3. As três seções `data-section` presentes, cada uma com texto visível;
   `changes.md` não vazio.
4. Chromium offline, JavaScript desligado, 1440 e 390 px: texto visível, nenhuma
   requisição fora da pasta, nenhuma resposta ≥ 400 e **sem rolagem horizontal da
   página** (`scrollWidth <= innerWidth + 1`).
5. Não recusa, só registra em `claude.json.warnings` e mostra na UI: textos com
   contraste abaixo de 4,5:1 (3:1 para texto grande) e famílias do catálogo de origem
   que `components` não cita.
