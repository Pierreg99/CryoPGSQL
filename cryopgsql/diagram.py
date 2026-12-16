"""Read-only schema graph on a dedicated trusted SQLite catalog connection."""
def graph(conn):
    tables=conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND substr(name,1,7)!='sqlite_' ORDER BY name LIMIT 101").fetchall()
    nodes,edges=[],[]
    for (name,) in tables[:100]:
        cols=conn.execute("SELECT name,type,pk FROM pragma_table_info(?) ORDER BY cid LIMIT 129",(name,)).fetchall()
        fk=conn.execute('SELECT "table","from","to" FROM pragma_foreign_key_list(?) LIMIT 129',(name,)).fetchall()
        nodes.append({"name":name,"columns":[{"name":n,"type":t,"pk":bool(p)} for n,t,p in cols[:128]],"truncated":len(cols)>128 or len(fk)>128})
        edges.extend({"source":name,"target":t,"from":f,"to":c} for t,f,c in fk[:128])
    return {"nodes":nodes,"edges":edges,"truncated":len(tables)>100}
