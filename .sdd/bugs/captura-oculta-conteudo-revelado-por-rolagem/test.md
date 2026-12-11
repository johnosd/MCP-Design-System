# Bug Test: Captura oculta conteúdo revelado por rolagem

- **Result**: verified
- **Data**: 2026-12-08

| Checagem | Resultado |
| --- | --- |
| `ScrollRevealTests` com código antigo / novo | falhou / passou |
| Suíte `unittest discover -s tests` | 132 OK |
| Smoke `tests/smoke_capture_motion.py` | passed |
| Contratos 001, 002, 003 | 5/5 cada, SHA256 íntegro |
| Recaptura pública (pasta temporária): cards de "Features", "How it works" e templates x site, 1920x1080 | equivalentes; 35 elementos materializados |
| `css-transition` artificiais no manifesto | 15 antes, 0 depois |
| Etapa de rolagem | 1,2 s antes, 3,0 s depois |
| Animação do topo ("CANVAS") na cópia | roda |
| Aceite humano | pendente do usuário |

## Achado separado

Corrigido em seguida, no mesmo dia: `.sdd/bugs/captura-serializa-carrossel-no-meio-fade/`.

O card de depoimento é um carrossel (`setInterval` de 4,5 s) que faz `opacity: 0`, troca o texto e volta. A recaptura de teste serializou o card no meio desse fade (`opacity: 0`); a captura anterior do usuário o pegou visível. É intermitente, depende do instante da captura e não foi introduzido por esta correção.
