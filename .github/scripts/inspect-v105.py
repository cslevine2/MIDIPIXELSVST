from pathlib import Path
import os, re
root=Path(os.environ["MPX_SRC"])
names=["NotePixelWH","SharpPixelShift","PercuPixelWH","PercuSharpPixelShift","pitchbendrange","Background","FirstNote","LastNote","LineThickness","InterlinesH","LinesColor","LinesMiddleC3color","LinesCOctavesCcolor","DisplayRowX","DisplayRowY","FooterY","AppNameFontSize","AppNameColor"]
for p in sorted(root.rglob("*")):
    if p.is_file() and p.suffix.lower() in {".h",".cpp"}:
        lines=p.read_text(encoding="utf-8",errors="replace").splitlines()
        hits=[i for i,line in enumerate(lines) if any(n.lower() in line.lower() for n in names)]
        if hits:
            print("\\n===== "+str(p.relative_to(root))+" =====")
            shown=set()
            for i in hits:
                for j in range(max(0,i-2),min(len(lines),i+3)):
                    if j not in shown:
                        print(f"{j+1}: {lines[j]}")
                        shown.add(j)
