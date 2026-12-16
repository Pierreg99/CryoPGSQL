#!/bin/sh
# Unsigned macOS component package; Python 3.10+ is an external prerequisite.
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
out="${1:-$root/dist}"
mkdir -p "$out"
out=$(CDPATH= cd -- "$out" && pwd)
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT HUP INT TERM
mkdir -p "$stage/usr/local/lib/sqlom" "$stage/usr/local/bin"
cp -R "$root/cryopgsql" "$stage/usr/local/lib/sqlom/"
find "$stage" -name __pycache__ -type d -prune -exec rm -rf {} +
cat > "$stage/usr/local/bin/cryopgsql" <<'EOF'
#!/bin/sh
PYTHONPATH=/usr/local/lib/sqlom exec python3 -m cryopgsql.cli "$@"
EOF
chmod 0755 "$stage/usr/local/bin/cryopgsql"
pkgbuild --root "$stage" --identifier it.cryopg.sqlom --version 0.1.0 --install-location / "$out/sqlom-0.1.0.pkg"
