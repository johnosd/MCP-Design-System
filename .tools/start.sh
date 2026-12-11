#!/usr/bin/env bash
set -euo pipefail

# Resolve the repository even when invoked from another directory.
PROJECT_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

if ! command -v uv >/dev/null 2>&1; then
    printf '%s\n' 'Erro: instale o uv e disponibilize-o no PATH.' >&2
    exit 127
fi

printf '%s\n' 'Website Downloader: http://127.0.0.1:5001' 'Downloads salvos automaticamente em sites/.'

# Set OPEN_BROWSER=0 to run only the server (for example, in automation).
if [[ "${OPEN_BROWSER:-1}" == "0" ]]; then
    exec uv run --locked python -m website_downloader.app
fi
exec uv run --locked python -m website_downloader.app --open-browser
