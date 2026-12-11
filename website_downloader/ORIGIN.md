# Origem

Motor `downloader.py` e template de interface incorporados de `J:\Website-Downloader` em 2026-12-06. O projeto de origem foi preservado. Seu README declara: "Uso pessoal e educacional."

Dependências e versões resolvidas foram mantidas a partir de `pyproject.toml` e `uv.lock` da origem. A integração adiciona destino persistente em `sites`, nomes sem sobrescrita, CLI e interface local. O motor também recusa páginas de erro HTTP ou falhas de navegação sem conteúdo para evitar salvar uma captura de erro como concluída.

## Evolução em 2026-12-06

A feature 001 substituiu o motor monolítico incorporado por uma pipeline compartilhada de aquisição, persistência, transformação, análise e validação. WebsiteDownloader permanece como fachada compatível e recusa destinos já existentes. O projeto de origem não foi alterado. tinycss2 e Pillow foram acrescentados; as versões anteriores de Flask, Playwright, BS4 e requests foram preservadas.
