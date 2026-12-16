#!/bin/sh
# Unsigned noarch RPM; build without root on a host with rpmbuild.
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
out="${1:-$root/dist}"
mkdir -p "$out"
out=$(CDPATH= cd -- "$out" && pwd)
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT HUP INT TERM
mkdir -p "$stage"/BUILD "$stage"/BUILDROOT "$stage"/RPMS "$stage"/SOURCES "$stage"/SPECS "$stage"/SRPMS "$stage"/payload
cp -R "$root/cryopgsql" "$stage/payload/"
find "$stage/payload" -name __pycache__ -type d -prune -exec rm -rf {} +
tar -C "$stage/payload" -czf "$stage/SOURCES/sqlom-0.1.0.tar.gz" cryopgsql
cat > "$stage/SPECS/sqlom.spec" <<'EOF'
Name: cryopgsql
Version: 0.1.0
Release: 1
Summary: Experimental local SQL engineering lab
License: LicenseRef-Undeclared
BuildArch: noarch
Requires: python3 >= 3.10
Source0: sqlom-0.1.0.tar.gz
%description
Local read-only demo studio and experimental relational engine.
No production release or license grant is implied.
%prep
%setup -q -c -T
tar -xzf %{SOURCE0}
%build
%install
mkdir -p %{buildroot}/usr/lib/cryopgsql %{buildroot}/usr/bin
cp -R cryopgsql %{buildroot}/usr/lib/cryopgsql/
cat > %{buildroot}/usr/bin/cryopgsql <<'SCRIPT'
#!/bin/sh
PYTHONPATH=/usr/lib/cryopgsql exec /usr/bin/python3 -m cryopgsql.cli "$@"
SCRIPT
chmod 0755 %{buildroot}/usr/bin/cryopgsql
%files
/usr/lib/cryopgsql
/usr/bin/cryopgsql
EOF
rpmbuild -bb --define "_topdir $stage" "$stage/SPECS/sqlom.spec"
cp "$stage"/RPMS/noarch/cryopgsql-*.rpm "$out/"
