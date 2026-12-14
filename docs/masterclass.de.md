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
