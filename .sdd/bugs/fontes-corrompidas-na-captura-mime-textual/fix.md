# Bug Fix: Fontes corrompidas na captura com MIME textual

- **Status**: applied
- **Data**: 2026-12-08

## Mudanças

- `website_downloader/browser_capture.py`: recurso `font` com MIME `text/*` é pedido novamente por `context.request.get`; o `content_type` passa a vir da assinatura do arquivo. Falha no novo pedido vira `response_failed`, sem salvar bytes corrompidos.
- `tests/test_modern_resources.py`: `MislabelledFontTests` (usa fonte do sistema; é pulado se não houver).

## Deviations from Assessment

Nenhuma.
