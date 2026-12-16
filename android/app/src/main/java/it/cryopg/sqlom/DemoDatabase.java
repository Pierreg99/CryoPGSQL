package it.cryopg.sqlom;

import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;

/** In-memory demo only. Fixed statements and bound search parameters. */
public final class DemoDatabase implements AutoCloseable {
    private final SQLiteDatabase db;
    public DemoDatabase() {
        db = SQLiteDatabase.create(null);
        db.execSQL("CREATE TABLE projects(id INTEGER PRIMARY KEY, name TEXT NOT NULL, status TEXT NOT NULL)");
        db.execSQL("INSERT INTO projects VALUES(1,'CryoPGSQL','active'),(2,'CryoPG-Katalog','active'),(3,'CryoPG-Routines','planned')");
    }
    public String projects(String status) {
        if (!status.equals("all") && !status.equals("active") && !status.equals("planned")) {
            throw new IllegalArgumentException("Invalid filter");
        }
        String sql = "SELECT id,name,status FROM projects";
        String[] params = null;
        if (!status.equals("all")) { sql += " WHERE status=?"; params = new String[]{status}; }
        sql += " ORDER BY id LIMIT 100";
        StringBuilder out = new StringBuilder("ID | NAME | STATUS\n");
        try (Cursor cursor = db.rawQuery(sql, params)) {
            while (cursor.moveToNext()) {
                out.append(cursor.getInt(0)).append(" | ").append(cursor.getString(1))
                    .append(" | ").append(cursor.getString(2)).append('\n');
            }
        }
        return out.toString();
    }
    public String plan() {
        StringBuilder out = new StringBuilder();
        try (Cursor cursor = db.rawQuery("EXPLAIN QUERY PLAN SELECT * FROM projects WHERE id=?", new String[]{"1"})) {
            while (cursor.moveToNext()) out.append(cursor.getString(3)).append('\n');
        }
        return out.toString();
    }
    @Override public void close() { db.close(); }
}
