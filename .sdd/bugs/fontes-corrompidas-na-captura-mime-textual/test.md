# Bug Test: Fontes corrompidas na captura com MIME textual

- **Result**: verified
- **Data**: 2026-12-08

| Checagem | Resultado |
| --- | --- |
| `MislabelledFontTests` com código antigo / novo | falhou / passou |
| Suíte `unittest discover -s tests` | 131 OK |
| Recaptura pública de Verdant: Inter 400/500/600 na cópia | loaded (antes: error) |
| Layout origem x cópia a 1600x900, 193 elementos | só 2 diferenças: invólucro do ícone do logo, 30 px x 24 px |
| Hover/transition origem x cópia | 18/18, sem divergência |
| Comparação visual do topo da página | equivalente |
| Aceite humano | pendente do usuário |

Capturas já salvas no acervo continuam com as fontes corrompidas até serem refeitas.
