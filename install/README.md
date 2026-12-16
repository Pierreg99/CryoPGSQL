# Install scripts / Installationsskripte

Linux/macOS: `sh install/install.sh` (Python 3.10+, venv and pip).
Windows PowerShell: `./install/install.ps1` (Python on PATH, local execution policy applies).
Override CRYOPGSQL_VENV to choose a dedicated directory. Uninstall by removing only that dedicated environment after confirming the path. Do not execute as administrator. Scripts are not signed native installers. Android, MSI, PKG, DEB, RPM, Flatpak and native desktop builds are NOT_RUN / open.

## Wave 09 package gates
Windows x64: Python 3.10+ and WiX 4.0.5 CLI; python install/build-msi.py. MSI contains application files and a CMD launcher, not Python itself. macOS: sh install/build-pkg.sh (pkgbuild, existing Python 3.10+). Both unsigned. CI uses administrative extraction for MSI and full PKG expansion, not actual end-user installations. No signature or notarization claim. Android debug build and emulator gates are in CI; no production signing or publishing.
