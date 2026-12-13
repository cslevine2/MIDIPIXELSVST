from pathlib import Path
import os
root=Path(os.environ["MPX_SRC"])
for name in ["test_view.h","test_view.cpp","test_controller.h","test_controller.cpp","CMakeLists.txt"]:
    p=root/name
    print("\\n========== "+name+" ==========")
    lines=p.read_text(encoding="utf-8").splitlines()
    for i,line in enumerate(lines,1):
        print(f"{i:04d}: {line}")
