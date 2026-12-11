# Bug Test: Captura serializa conteúdo rotativo no meio do fade

- **Result**: verified
- **Data**: 2026-12-08

| Checagem | Resultado |
| --- | --- |
| `RotatingContentTests` com código antigo / novo | 2 falharam / 2 passaram |
| Suíte `unittest discover -s tests` | 134 OK |
| Smoke `tests/smoke_capture_motion.py` | passed |
| Contratos 001, 002, 003 | 5/5 cada, SHA256 íntegro |
| Site real (visual-collaborat), serialização forçada durante o fade, 3 vezes | origem 0,10–0,16; cópia visual 1 |
| Recaptura pelo servidor local (`sites/visual-collaborat.aura.build-2`) | depoimento visível; 35 elementos revelados materializados; comparação em 9 posições de rolagem sem conteúdo oculto só na cópia |
| Verdant e portfolio `/work` (pasta temporária) | nenhum ajuste aplicado; mesma altura; sem perda de conteúdo (só um `span` vazio difere de instante no portfolio) |
| Aceite humano | pendente do usuário |

A recaptura completa não caiu no meio do fade; a prova do caso é a serialização forçada e o teste local. Os dois outros sites não acionaram a lógica nova: mostram ausência de regressão neles, não cobertura geral.
