#!/bin/sh
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
prefix="${CRYOPGSQL_VENV:-$HOME/.local/share/cryopgsql/venv}"
python3 -m venv "$prefix"
"$prefix/bin/python" -m pip install "$root"
printf 'Run: %s/bin/cryopgsql studio\n' "$prefix"
