# Bug Assessment: Fontes corrompidas na captura com MIME textual

- **Veredito**: valid
- **Severidade**: high
- **Data**: 2026-12-08
- **Origem**: validação em Chromium de https://verdant-saas-21.aura.build/ pedida pelo usuário.

## Sintoma e evidências

- Na cópia, `Inter` 400/500/600 ficam com `FontFace.status = error`; o texto usa fonte substituta e a página mede 3299 px contra 3378 px na origem.
- `fonts.gstatic.com/l/font?kit=...` responde `Content-Type: text/html`. O próprio Chromium carrega a fonte, mas `response.body()` do Playwright devolve bytes decodificados como texto (19.945 `EF BF BD`); um pedido direto devolve o arquivo íntegro.
- Reproduzido em servidor local com WOFF2 válido rotulado `text/html`: 48.256 bytes viram 87.282. Fonte inválida e PNG chegam intactos.
- Acervo: `verdant-saas-21.aura.build` (2 arquivos), `aura.build_templates_verdant_saas_21-both` (6) e `aura.build_templates_ai_agents_saas_16-both` (4) têm fontes corrompidas.

## Causa

`website_downloader/browser_capture.py`, função `save`: usa `response.body()` para qualquer tipo de recurso.

## Proposed Remediation

Para recurso `font` com MIME `text/*`, pedir os bytes de novo por `context.request.get` (mesmos cabeçalhos, prazo limitado) e corrigir o `content_type` pela assinatura do arquivo. Se o novo pedido falhar, não salvar bytes corrompidos: registrar `response_failed`.

## Files likely to change

- website_downloader/browser_capture.py
- tests/test_modern_resources.py

## Tests to add or update

Captura Chromium de fixture local com fonte do sistema servida como `text/html`: bytes idênticos e `content_type` de fonte.

## Risks & Considerations

- O novo pedido não passa pelo `context.route`; é um GET de um recurso que a página já pediu.
- Capturas já salvas continuam corrompidas; é preciso recapturar.
