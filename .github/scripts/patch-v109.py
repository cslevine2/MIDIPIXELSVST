from pathlib import Path
import os

root = Path(os.environ["MPX_SRC"])
view = root / "test_view.cpp"
src = view.read_text(encoding="utf-8")

old = """std::array<int32, 16> getIniLayoutValues() {
    const auto& s = settings();
    return {s.notePixelW,s.notePixelH,s.sharpPixelShift,s.percussionPixelW,s.percussionPixelH,
        s.percussionSharpPixelShift,s.pitchBendRange,s.displayRowX,s.displayRowY,s.firstNote,
        s.lastNote,s.lineThickness,s.interlinesH,s.footerY,s.appNameFontSize,0};
}"""
new = """std::array<int32, 16> getIniLayoutValues() {
    const auto& s = settings();
    return {s.notePixelW,s.notePixelH,s.sharpPixelShift,s.percussionPixelW,s.percussionPixelH,
        s.percussionSharpPixelShift,s.pitchBendRange,s.displayRowX,s.displayRowY,s.firstNote,
        s.lastNote,s.lineThickness,s.interlinesH,s.footerY,s.appNameFontSize,
        static_cast<int32>(s.velocityCurve * 1000.0f)};
}"""
if src.count(old) != 1:
    raise RuntimeError(f"getIniLayoutValues anchor expected once, found {src.count(old)}")
src = src.replace(old, new)

old = """        Settings cur=settings();
        cur.percussionColor=static_cast<COLORREF>(self->savedPercussionColor_);
        for(size_t i=0;i<12;++i) cur.noteColors[i]=static_cast<COLORREF>(self->savedNoteColors_[i]);
        const auto& v=self->savedLayoutValues_; cur.notePixelW=v[0]; cur.displayRowX=v[7]; cur.displayRowY=v[8]; cur.firstNote=v[9]; cur.lastNote=v[10]; cur.lineThickness=v[11]; cur.interlinesH=v[12]; cur.footerY=v[13];"""
new = """        // Start from neutral struct defaults, then rebuild the complete live instance state.
        // Never seed a partial INI load from settings() (global startup defaults).
        Settings cur{};
        cur.percussionColor=static_cast<COLORREF>(self->savedPercussionColor_);
        for(size_t i=0;i<12;++i) cur.noteColors[i]=static_cast<COLORREF>(self->savedNoteColors_[i]);
        const auto& v=self->savedLayoutValues_;
        cur.notePixelW=v[0]; cur.notePixelH=v[1]; cur.sharpPixelShift=v[2];
        cur.percussionPixelW=v[3]; cur.percussionPixelH=v[4]; cur.percussionSharpPixelShift=v[5];
        cur.pitchBendRange=v[6]; cur.displayRowX=v[7]; cur.displayRowY=v[8];
        cur.firstNote=v[9]; cur.lastNote=v[10]; cur.lineThickness=v[11];
        cur.interlinesH=v[12]; cur.footerY=v[13]; cur.appNameFontSize=v[14];
        if(v[15]>0) cur.velocityCurve=static_cast<float>(v[15])/1000.0f;
        const auto& c=self->savedLayoutColors_;
        cur.background=static_cast<COLORREF>(c[0]); cur.linesColor=static_cast<COLORREF>(c[1]);
        cur.middleCColor=static_cast<COLORREF>(c[2]); cur.octaveCColor=static_cast<COLORREF>(c[3]);
        cur.appNameColor=static_cast<COLORREF>(c[4]);
        const auto& ec=self->savedExtraColors_;
        cur.midiControlsColor=static_cast<COLORREF>(ec[0]); cur.panCenterColor=static_cast<COLORREF>(ec[1]);
        cur.instrumentFontColor=static_cast<COLORREF>(ec[2]);
        cur.instrumentFontSize=self->savedExtraValues_[0];
        cur.velocityMinimum=static_cast<float>(self->savedExtraValues_[1])/1000.0f;"""
if src.count(old) != 1:
    raise RuntimeError(f"partial INI base anchor expected once, found {src.count(old)}")
src = src.replace(old, new)

old = """                self->savedLayoutValues_={updated.notePixelW,updated.notePixelH,updated.sharpPixelShift,updated.percussionPixelW,updated.percussionPixelH,updated.percussionSharpPixelShift,updated.pitchBendRange,updated.displayRowX,updated.displayRowY,updated.firstNote,updated.lastNote,updated.lineThickness,updated.interlinesH,updated.footerY,updated.appNameFontSize,0};"""
new = """                self->savedLayoutValues_={updated.notePixelW,updated.notePixelH,updated.sharpPixelShift,updated.percussionPixelW,updated.percussionPixelH,updated.percussionSharpPixelShift,updated.pitchBendRange,updated.displayRowX,updated.displayRowY,updated.firstNote,updated.lastNote,updated.lineThickness,updated.interlinesH,updated.footerY,updated.appNameFontSize,static_cast<int32>(updated.velocityCurve*1000.0f)};"""
if src.count(old) != 1:
    raise RuntimeError(f"INI state update anchor expected once, found {src.count(old)}")
src = src.replace(old, new)

old = """            s.interlinesH=v[12]; s.footerY=v[13]; s.appNameFontSize=v[14];"""
new = """            s.interlinesH=v[12]; s.footerY=v[13]; s.appNameFontSize=v[14];
            if(v[15]>0) s.velocityCurve=static_cast<float>(v[15])/1000.0f;"""
if src.count(old) != 1:
    raise RuntimeError(f"paint velocity curve anchor expected once, found {src.count(old)}")
src = src.replace(old, new)

old = """                InvalidateRect(hwnd,nullptr,TRUE);"""
new = """                RedrawWindow(hwnd,nullptr,nullptr,RDW_INVALIDATE|RDW_ERASE|RDW_UPDATENOW);"""
if src.count(old) != 1:
    raise RuntimeError(f"INI redraw anchor expected once, found {src.count(old)}")
src = src.replace(old, new)

view.write_text(src, encoding="utf-8", newline="")

# Version metadata only; do not touch controller state serialization.
cmake = root / "CMakeLists.txt"
c = cmake.read_text(encoding="utf-8")
if c.count("VERSION 0.1.08") != 1:
    raise RuntimeError("CMake v0.1.08 anchor missing or ambiguous")
cmake.write_text(c.replace("VERSION 0.1.08", "VERSION 0.1.09"), encoding="utf-8", newline="")

entry = root / "test_entry.cpp"
e = entry.read_text(encoding="utf-8")
if e.count('"0.1.08"') != 2:
    raise RuntimeError(f"test_entry expected two 0.1.08 fields, found {e.count(chr(34)+'0.1.08'+chr(34))}")
entry.write_text(e.replace('"0.1.08"', '"0.1.09"'), encoding="utf-8", newline="")

if 'v0.1.08' not in src:
    raise RuntimeError("v0.1.08 footer marker not found")
src = src.replace('v0.1.08', 'v0.1.09')
view.write_text(src, encoding="utf-8", newline="")

print("v0.1.09: partial INI loads now start from complete live instance state; redraw is immediate.")
