"""Native Tk desktop demo, no browser or network dependency."""
import json
from dataclasses import asdict
from contextlib import closing
from .core import demo, query
from .agents import advise

def build(root):
    import tkinter as tk
    from tkinter import ttk
    root.title("SQL-OM Desktop Studio")
    root.geometry("850x600")
    frame=ttk.Frame(root,padding=16)
    frame.pack(fill="both",expand=True)
    ttk.Label(frame,text="SQL-OM | Local read-only demo").pack(anchor="w")
    sql=tk.Text(frame,height=6,wrap="word")
    sql.pack(fill="x")
    sql.insert("1.0","SELECT * FROM projects")
    result=tk.Text(frame,wrap="word",state="disabled")
    def execute(plan=False):
        try:
            with closing(demo()) as conn:
                statement=sql.get("1.0","end-1c")
                data=advise(conn,statement) if plan else asdict(query(conn,statement))
            out=json.dumps(data,indent=2,default=str)
        except (ValueError, __import__("sqlite3").Error):
            out="Invalid or unauthorized SQL"
        result.configure(state="normal")
        result.delete("1.0","end")
        result.insert("1.0",out)
        result.configure(state="disabled")
    controls=ttk.Frame(frame)
    controls.pack(fill="x",pady=8)
    ttk.Button(controls,text="Execute",command=execute).pack(side="left")
    ttk.Button(controls,text="Explain",command=lambda:execute(True)).pack(side="left",padx=8)
    result.pack(fill="both",expand=True)
    sql.focus_set()
    return execute,result

def main():
    import tkinter as tk
    root=tk.Tk()
    build(root)
    root.mainloop()

if __name__=="__main__":
    main()
