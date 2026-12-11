# Bug Test: Replay de motion bloqueia hover e transições nativas

- **Result**: verified (defeito genérico reproduzido no assessment)
- **Data**: 2026-12-08

| Checagem | Resultado |
| --- | --- |
| Fixture de captura real (reveal + hover), origem x cópia | passou: `scale(1.1)` nas duas |
| Efeitos da fixture na validação offline | 4/4 `reproduced` |
| `ReplayReleaseTests` com runtime antigo / novo | falhou / passou |
| Suíte `unittest discover -s tests` | antes 129 OK; depois 130 OK |
| `tests/smoke_capture_motion.py` | passed |
| Lock de contrato 003 | 5/5, SHA256 verificado |
| Recaptura pública de Verdant após a mudança | not-run: sem animação a verificar naquela URL |
| Aceite humano | pendente do usuário |
