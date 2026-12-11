# Verificação da feature003

Prerrequisitos: Python/uv e Chromium já instalados; dependências do lock atual.
Antes de executar, ler spec/plan/tasks e preservar o acervo e locks001/002/003.

Os scripts estão implementados. Consulte verification.md para os resultados atuais e suas limitações. Não regrave a baseline existente.

1. Executar baseline antes da otimização e registrar mesma fixture/escopo.
2. Iniciar a UI local, abrir duas abas e lançar duas URLs controladas; verificar
   logs/resultados separados, terceira aguardando e falha liberando vaga.
3. Capturar fixture com CSS, runtime, srcdoc tardio e scroll interno; reabrir o
   resultado em servidor local isolado com rede externa bloqueada.
4. Verificar play/pause/replay e menos movimento, sem esconder conteúdo; casos
   sem replay devem mostrar sequência com contexto e classe correta.
5. Exportar ZIP, conferir manifesto/imagens/runtime e caminhos relativos; validar
   acesso ao relatório depois da sessão sem ativar HTML na origem da UI.
6. Executar a suíte completa, smokes, benchmark e três verificações de lock.
7. Conferir desktop/mobile e dois sites Aura separadamente, anotando lacunas sem
   afirmar suporte a efeitos não observados. Não enviar formulários das origens.

Não há deploy, dispositivo físico, leitor de tela ou conta de fornecedor como
gate desta entrega. Mobile é emulação; aceitação visual final pertence ao usuário.

```powershell
uv run --locked python -m unittest discover -s tests -v
uv run --locked python tests/smoke_capture_motion.py
uv run --locked python tests/smoke_download.py
uv run --locked python tests/smoke_design_system.py
uv run --locked python tests/benchmark_capture.py --variant after
uv run --locked python tests/benchmark_capture.py --variant auto
```

O benchmark usa uma rodada de aquecimento e três medidas por variante. `off` compara escopo equivalente; `auto` mede separadamente a observação em fixture estática. A fixture de motion dos testes complementares demonstra o custo e comportamento em efeitos reais, sem extrapolar resultados para todos os sites. As provas públicas são opcionais para nova execução e não são acessadas pela suíte local.
