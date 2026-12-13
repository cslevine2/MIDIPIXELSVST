from pathlib import Path
import os
root=Path(os.environ["MPX_SRC"])
for name in ["test_controller.h","test_controller.cpp","test_view.h"]:
 p=root/name
 print("\\n===== "+name+" =====")
 print(p.read_text(encoding="utf-8"))
p=root/"test_view.cpp"
lines=p.read_text(encoding="utf-8").splitlines()
for a,b in [(1,150),(285,315),(420,455)]:
 print(f"\\n===== test_view.cpp lines {a}-{b} =====")
 for i in range(a-1,min(b,len(lines))): print(f"{i+1}: {lines[i]}")
