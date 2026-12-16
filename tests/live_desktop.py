import tkinter as tk
from cryopgsql.desktop import build

root=tk.Tk()
try:
    execute,output=build(root)
    root.update()
    execute()
    assert "CryoPGSQL" in output.get("1.0","end")
    execute(True)
    assert "plan" in output.get("1.0","end")
    print("NATIVE_TK_SMOKE_OK")
finally:
    root.destroy()
