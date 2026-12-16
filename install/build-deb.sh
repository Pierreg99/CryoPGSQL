#!/bin/sh
# Build an unsigned, architecture-independent Debian package. No root required.
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
out="${1:-$root/dist}"
mkdir -p "$out"
out=$(CDPATH= cd -- "$out" && pwd)
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT HUP INT TERM
mkdir -p "$stage/DEBIAN" "$stage/usr/bin" "$stage/usr/lib/cryopgsql"
cp -R "$root/cryopgsql" "$stage/usr/lib/cryopgsql/"
find "$stage" -name __pycache__ -type d -prune -exec rm -rf {} +
cat > "$stage/DEBIAN/control" <<'EOF'
Package: cryopgsql
Version: 0.1.0-1
Section: database
Priority: optional
Architecture: all
Depends: python3 (>= 3.10)
Maintainer: SQL-OM maintainers
Description: Experimental local SQL engineering lab
 Read-only demo studio, CLI and experimental relational engine.
EOF
cat > "$stage/usr/bin/cryopgsql" <<'EOF'
#!/bin/sh
PYTHONPATH=/usr/lib/cryopgsql exec /usr/bin/python3 -m cryopgsql.cli "$@"
EOF
chmod 0755 "$stage/usr/bin/cryopgsql"
dpkg-deb --root-owner-group --build "$stage" "$out/cryopgsql_0.1.0-1_all.deb"
