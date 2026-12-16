# SQL Engineering Masterclass — DE

Nur mit der Wegwerf-Demodatenbank üben.

1. Projektion: `cryopgsql query "SELECT id, name FROM projects"`. Nur benötigte Spalten auswählen.
2. Filter: `cryopgsql query "SELECT name FROM projects WHERE status='active'"`. Zwei Zeilen erwarten.
3. Aggregation: `cryopgsql query "SELECT status, count(*) FROM projects GROUP BY status"`. active=2, planned=1 erwarten.
4. Parameterbindung: Python `query(conn, "SELECT name FROM projects WHERE id=?", (1,))` auf einer neuen Demo-Verbindung. Keine fremden Eingaben in SQL einsetzen.
5. Optimierung: `cryopgsql explain "SELECT * FROM projects WHERE id=1"`. Mit vollständigem Scan vergleichen.
6. Sicherheit: DELETE in der Demo-CLI versuchen. Die Autorisierung muss die Änderung verweigern.
7. Engine: Engine instanziieren, Tabelle erzeugen, Zeile einfügen, SELECT mit WHERE-Parameter ausführen. Grenzen gegenüber SQLite erklären.
8. Wiederherstellung: Tests für Backup und Migrationsrollback mit Wegwerfdaten nachvollziehen.

Vertiefungen zu Joins, Window Functions, Transaktionen, verteilten Systemen und Datenbankadministration folgen als offene Roadmap-Punkte.

## Wave 05 — Vertiefungsübungen

- CSV-Import: lokale Testtabelle mit UNIQUE-Spalte erstellen; passende Kopfzeile importieren. Ein Duplikat provozieren und atomaren Rollback prüfen.
- Benchmark: `python -m cryopgsql.benchmark --rows 10000 --repeats 5`. Abfragepläne und Messwerte vergleichen; keine garantierte Beschleunigung.
- Freigabe: ApprovalQueue.propose, review und approve(confirmed=True) auf frischer Demo-Verbindung verwenden. DELETE bleibt auch nach Freigabe gesperrt.
- Plugins: vertrauenswürdiges Plugin mit API-Version 1 registrieren, aufrufen, deregistrieren; Start-/Stop-Ereignisse prüfen. Kein fremder Python-Code ohne Prüfung.
- Recovery: simulierten WAL-Endschaden in test_wave05.py nachvollziehen; keinen Stromausfalltest daraus ableiten.
- Paket: unsigned DEB auf Debian/Ubuntu mit install/build-deb.sh bauen, mit dpkg-deb --info prüfen und in ein temporäres Verzeichnis entpacken. Keine signierte Freigabe.

## Wave 06
SQL-Formatter für vier Zieldialekte vergleichen (eingeschränkte SELECT-Grammatik). Checkpoint ausschließlich mit Wegwerf-WAL testen. Das Schema-Diagramm im Demo-Studio erkunden. python -m cryopgsql.localapi startet eine lokale authentifizierte Lese-API; Token geheim halten. Der Ollama-Adapter benötigt ein separat bereitgestelltes lokales Modell und führt Vorschläge niemals automatisch aus.

## Wave 07
Native Tk-Oberfläche mit Demoabfragen nutzen. PostgreSQL-Read-only-Transaktionen und SQLite-Autorisierung vergleichen. Reader-/Analyst-Berechtigungen, Zertifikatsprüfung und WAL-Prozessabbruchtests nachvollziehen. Plugin-Prüfsummen sind keine Signaturen. Nur Wegwerfdaten verwenden.

## Wave 08
Android-Debug-App bauen und lokale SQLite-Demofilter untersuchen. Plattform-SQLite mit Python vergleichen. Marketplace-Metadaten nach expliziter Prüfung aufnehmen und manipulierte Dateien ablehnen. MySQL-Transaktionsschutz im Wegwerftest nachvollziehen. Unsigned RPM-Pakete nur in Testumgebung bauen und inspizieren. Nachweise siehe docs/wave-08.md.
