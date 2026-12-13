from pathlib import Path
import os

root = Path(os.environ["MPX_SRC"])
def read(n): return (root/n).read_text(encoding="utf-8")
def write(n,s): (root/n).write_text(s,encoding="utf-8",newline="")
def once(n,a,b):
    s=read(n); c=s.count(a)
    if c!=1: raise RuntimeError(f"{n}: expected one anchor, found {c}: {a[:90]!r}")
    write(n,s.replace(a,b))
def all_occurrences(n,a,b):
    s=read(n); c=s.count(a)
    if c<1: raise RuntimeError(f"{n}: expected at least one anchor: {a[:90]!r}")
    write(n,s.replace(a,b))

# Apply the proven v0.1.04 patch first, preserving its 12-color persistence.
exec(compile(Path(".github/scripts/patch-v104.py").read_text(encoding="utf-8"),
             ".github/scripts/patch-v104.py", "exec"))

# Correct the v4 stream reader: the twelve v3 note colors still precede the new layout block.
once("test_controller.cpp",
     "saved.version == 3 && (saved.flags & 4) != 0",
     "(saved.version == 3 || saved.version == 4) && (saved.flags & 4) != 0")

# Advance all user-visible and bundle version identifiers from the v0.1.04 base.
once("CMakeLists.txt", "VERSION 0.1.04", "VERSION 0.1.05")
all_occurrences("test_entry.cpp", '"0.1.04"', '"0.1.05"')
once("test_view.cpp", 'L"v0.1.04"', 'L"v0.1.05"')

# The 18 INI keys map to 16 integer values (two WH pairs) and five COLORREF values.
once("test_controller.h",
     "    std::array<int32, 12> noteColors_{};\n",
     "    std::array<int32, 12> noteColors_{};\n"
     "    std::array<int32, 16> layoutValues_{};\n"
     "    std::array<int32, 5> layoutColors_{};\n")
once("test_view.h",
     "#include <array>\n",
     "#include <array>\n")
once("test_view.h",
     "namespace Steinberg {\nint32 getIniPercussionColor();\n"
     "std::array<int32, 12> getIniNoteColors();\n}",
     "namespace Steinberg {\nint32 getIniPercussionColor();\n"
     "std::array<int32, 12> getIniNoteColors();\n"
     "std::array<int32, 16> getIniLayoutValues();\n"
     "std::array<int32, 5> getIniLayoutColors();\n}")
once("test_view.h",
     "std::array<int32, 12>& savedNoteColors);",
     "std::array<int32, 12>& savedNoteColors,\n"
     "             std::array<int32, 16>& savedLayoutValues,\n"
     "             std::array<int32, 5>& savedLayoutColors);")
once("test_view.h",
     "    std::array<int32, 12>& savedNoteColors_;\n",
     "    std::array<int32, 12>& savedNoteColors_;\n"
     "    std::array<int32, 16>& savedLayoutValues_;\n"
     "    std::array<int32, 5>& savedLayoutColors_;\n")

# Extend the existing state stream with a version-4 tail, retaining v2/v3 compatibility.
once("test_controller.cpp",
     "    const tresult result = state->write(\n"
     "        const_cast<PluginState*>(&saved),\n"
     "        static_cast<int32>(sizeof(saved)), &written);\n"
     "    return result == kResultOk && written == static_cast<int32>(sizeof(saved))\n"
     "        ? kResultOk : kResultFalse;",
     "    tresult result = state->write(\n"
     "        const_cast<PluginState*>(&saved),\n"
     "        static_cast<int32>(sizeof(saved)), &written);\n"
     "    if (result != kResultOk || written != static_cast<int32>(sizeof(saved)))\n"
     "        return kResultFalse;\n"
     "    struct LayoutState { std::array<int32,16> values; std::array<int32,5> colors; };\n"
     "    const LayoutState layout{layoutValues_, layoutColors_};\n"
     "    written = 0;\n"
     "    result = state->write(const_cast<LayoutState*>(&layout), static_cast<int32>(sizeof(layout)), &written);\n"
     "    return result == kResultOk && written == static_cast<int32>(sizeof(layout)) ? kResultOk : kResultFalse;")
once("test_controller.cpp",
     "kStateMagic, 3, kHasGeometry | kHasPercussionColor | kHasNoteColors,",
     "kStateMagic, 4, kHasGeometry | kHasPercussionColor | kHasNoteColors,")
once("test_controller.cpp",
     "saved.version != 2 && saved.version != 3)",
     "saved.version != 2 && saved.version != 3 && saved.version != 4)")
once("test_controller.cpp",
     "    return kResultOk;\n}\n\ntresult PLUGIN_API TestController::initialize",
     "    if (saved.version == 4) {\n"
     "        struct LayoutState { std::array<int32,16> values; std::array<int32,5> colors; } layout{};\n"
     "        bytesRead = 0;\n"
     "        if (state->read(&layout, static_cast<int32>(sizeof(layout)), &bytesRead) == kResultOk &&\n"
     "            bytesRead == static_cast<int32>(sizeof(layout))) {\n"
     "            layoutValues_ = layout.values;\n"
     "            layoutColors_ = layout.colors;\n"
     "        }\n"
     "    }\n"
     "    return kResultOk;\n}\n\ntresult PLUGIN_API TestController::initialize")
once("test_controller.cpp",
     "    noteColors_ = getIniNoteColors();\n",
     "    noteColors_ = getIniNoteColors();\n"
     "    layoutValues_ = getIniLayoutValues();\n"
     "    layoutColors_ = getIniLayoutColors();\n")
once("test_controller.cpp",
     "return new TestView(editorWidth_, editorHeight_, percussionColor_, noteColors_);",
     "return new TestView(editorWidth_, editorHeight_, percussionColor_, noteColors_, layoutValues_, layoutColors_);")

# Provide INI defaults with exact native Settings member types, then overlay the saved values per instance.
once("test_view.cpp",
     "TestView::TestView(int32& savedWidth, int32& savedHeight, int32& savedPercussionColor,\n"
     "                   std::array<int32, 12>& savedNoteColors)\n"
     "    : CPluginView(), savedWidth_(savedWidth), savedHeight_(savedHeight),\n"
     "      savedPercussionColor_(savedPercussionColor), savedNoteColors_(savedNoteColors) {",
     "std::array<int32, 16> getIniLayoutValues() {\n"
     "    const auto& s = settings();\n"
     "    return {s.notePixelW,s.notePixelH,s.sharpPixelShift,s.percussionPixelW,s.percussionPixelH,\n"
     "        s.percussionSharpPixelShift,s.pitchBendRange,s.displayRowX,s.displayRowY,s.firstNote,\n"
     "        s.lastNote,s.lineThickness,s.interlinesH,s.footerY,s.appNameFontSize,0};\n"
     "}\n"
     "std::array<int32, 5> getIniLayoutColors() {\n"
     "    const auto& s = settings();\n"
     "    return {static_cast<int32>(s.background),static_cast<int32>(s.linesColor),\n"
     "        static_cast<int32>(s.middleCColor),static_cast<int32>(s.octaveCColor),\n"
     "        static_cast<int32>(s.appNameColor)};\n"
     "}\n\n"
     "TestView::TestView(int32& savedWidth, int32& savedHeight, int32& savedPercussionColor,\n"
     "                   std::array<int32, 12>& savedNoteColors,\n"
     "                   std::array<int32, 16>& savedLayoutValues,\n"
     "                   std::array<int32, 5>& savedLayoutColors)\n"
     "    : CPluginView(), savedWidth_(savedWidth), savedHeight_(savedHeight),\n"
     "      savedPercussionColor_(savedPercussionColor), savedNoteColors_(savedNoteColors),\n"
     "      savedLayoutValues_(savedLayoutValues), savedLayoutColors_(savedLayoutColors) {")
once("test_view.cpp",
     "        if (self) {\n"
     "            for (size_t i = 0; i < s.noteColors.size(); ++i)\n"
     "                s.noteColors[i] = static_cast<COLORREF>(self->savedNoteColors_[i]);\n"
     "        }\n",
     "        if (self) {\n"
     "            for (size_t i = 0; i < s.noteColors.size(); ++i)\n"
     "                s.noteColors[i] = static_cast<COLORREF>(self->savedNoteColors_[i]);\n"
     "            const auto& v = self->savedLayoutValues_;\n"
     "            s.notePixelW=v[0]; s.notePixelH=v[1]; s.sharpPixelShift=v[2];\n"
     "            s.percussionPixelW=v[3]; s.percussionPixelH=v[4]; s.percussionSharpPixelShift=v[5];\n"
     "            s.pitchBendRange=v[6]; s.displayRowX=v[7]; s.displayRowY=v[8];\n"
     "            s.firstNote=v[9]; s.lastNote=v[10]; s.lineThickness=v[11];\n"
     "            s.interlinesH=v[12]; s.footerY=v[13]; s.appNameFontSize=v[14];\n"
     "            const auto& c = self->savedLayoutColors_;\n"
     "            s.background=static_cast<COLORREF>(c[0]); s.linesColor=static_cast<COLORREF>(c[1]);\n"
     "            s.middleCColor=static_cast<COLORREF>(c[2]); s.octaveCColor=static_cast<COLORREF>(c[3]);\n"
     "            s.appNameColor=static_cast<COLORREF>(c[4]);\n"
     "        }\n")
print("v0.1.05: extended 18 INI-key per-instance persistence patch applied.")
