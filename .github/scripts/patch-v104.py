from pathlib import Path
import os

root = Path(os.environ["MPX_SRC"])
if not root.is_dir():
    raise RuntimeError(f"Source directory not found: {root}")

def read(name):
    return (root / name).read_text(encoding="utf-8")

def write(name, text):
    (root / name).write_text(text, encoding="utf-8", newline="")

def replace_once(name, old, new):
    text = read(name)
    count = text.count(old)
    if count != 1:
        raise RuntimeError(
            f"{name}: expected exactly one patch anchor, found {count}: {old[:100]!r}"
        )
    write(name, text.replace(old, new))

# Preserve the v0.1.02 sources; only update bundle identity and displayed version.
for path in root.rglob("*"):
    if path.is_file() and path.suffix.lower() in {".cpp", ".h", ".txt"}:
        text = read(path.name)
        updated = text.replace("MIDIPIXELS_VST", "MIDIPIXELSVST")
        if updated != text:
            write(path.name, updated)

replace_once("CMakeLists.txt", "VERSION 0.1.02", "VERSION 0.1.04")

entry = read("test_entry.cpp")
if '"0.1.01"' not in entry:
    raise RuntimeError("test_entry.cpp: expected original 0.1.01 version string")
write("test_entry.cpp", entry.replace('"0.1.01"', '"0.1.04"'))

replace_once("test_view.cpp", 'L"v0.1.02"', 'L"v0.1.04"')

# Add the twelve INI-loaded colors to the controller's existing per-instance state.
replace_once(
    "test_controller.h",
    '#include "pluginterfaces/vst/ivsteditcontroller.h"\n',
    '#include "pluginterfaces/vst/ivsteditcontroller.h"\n#include <array>\n',
)
replace_once(
    "test_controller.h",
    '    int32 percussionColor_ = static_cast<int32>(0x00FFFFFF);\n',
    '    int32 percussionColor_ = static_cast<int32>(0x00FFFFFF);\n'
    '    std::array<int32, 12> noteColors_{};\n',
)

replace_once(
    "test_controller.cpp",
    '''        int32 percussionColor;
    };
    constexpr int32 kStateMagic = 0x4D505832; // "MPX2"
    constexpr int32 kHasGeometry = 1;
    constexpr int32 kHasPercussionColor = 2;
    const PluginState saved{
        kStateMagic, 2, kHasGeometry | kHasPercussionColor,
        editorWidth_, editorHeight_, percussionColor_
    };''',
    '''        int32 percussionColor;
        std::array<int32, 12> noteColors;
    };
    constexpr int32 kStateMagic = 0x4D505832; // "MPX2"
    constexpr int32 kHasGeometry = 1;
    constexpr int32 kHasPercussionColor = 2;
    constexpr int32 kHasNoteColors = 4;
    const PluginState saved{
        kStateMagic, 3, kHasGeometry | kHasPercussionColor | kHasNoteColors,
        editorWidth_, editorHeight_, percussionColor_, noteColors_
    };''',
)
replace_once(
    "test_controller.cpp",
    "saved.version != 2)",
    "saved.version != 2 && saved.version != 3)",
)
replace_once(
    "test_controller.cpp",
    '''    if ((saved.flags & 2) != 0)
        percussionColor_ = saved.percussionColor;
    return kResultOk;''',
    '''    if ((saved.flags & 2) != 0)
        percussionColor_ = saved.percussionColor;
    if (saved.version == 3 && (saved.flags & 4) != 0) {
        std::array<int32, 12> colors{};
        bytesRead = 0;
        if (state->read(colors.data(), static_cast<int32>(sizeof(colors)), &bytesRead) == kResultOk &&
            bytesRead == static_cast<int32>(sizeof(colors)))
            noteColors_ = colors;
    }
    return kResultOk;''',
)
replace_once(
    "test_controller.cpp",
    "    percussionColor_ = getIniPercussionColor();\n",
    "    percussionColor_ = getIniPercussionColor();\n"
    "    noteColors_ = getIniNoteColors();\n",
)
replace_once(
    "test_controller.cpp",
    "return new TestView(editorWidth_, editorHeight_, percussionColor_);",
    "return new TestView(editorWidth_, editorHeight_, percussionColor_, noteColors_);",
)

# Pass the controller's saved colors to this instance's view; no other view behavior changes.
replace_once("test_view.h", "#include <windows.h>\n", "#include <windows.h>\n#include <array>\n")
replace_once(
    "test_view.h",
    "namespace Steinberg { int32 getIniPercussionColor(); }",
    "namespace Steinberg {\nint32 getIniPercussionColor();\n"
    "std::array<int32, 12> getIniNoteColors();\n}",
)
replace_once(
    "test_view.h",
    "TestView(int32& savedWidth, int32& savedHeight, int32& savedPercussionColor);",
    "TestView(int32& savedWidth, int32& savedHeight, int32& savedPercussionColor,\n"
    "             std::array<int32, 12>& savedNoteColors);",
)
replace_once(
    "test_view.h",
    "    int32& savedPercussionColor_;\n",
    "    int32& savedPercussionColor_;\n"
    "    std::array<int32, 12>& savedNoteColors_;\n",
)
replace_once(
    "test_view.cpp",
    '''int32 getIniPercussionColor() {
    return static_cast<int32>(settings().percussionColor);
}

TestView::TestView(int32& savedWidth, int32& savedHeight, int32& savedPercussionColor)
    : CPluginView(), savedWidth_(savedWidth), savedHeight_(savedHeight),
      savedPercussionColor_(savedPercussionColor) {''',
    '''int32 getIniPercussionColor() {
    return static_cast<int32>(settings().percussionColor);
}

std::array<int32, 12> getIniNoteColors() {
    std::array<int32, 12> colors{};
    for (size_t i = 0; i < colors.size(); ++i)
        colors[i] = static_cast<int32>(settings().noteColors[i]);
    return colors;
}

TestView::TestView(int32& savedWidth, int32& savedHeight, int32& savedPercussionColor,
                   std::array<int32, 12>& savedNoteColors)
    : CPluginView(), savedWidth_(savedWidth), savedHeight_(savedHeight),
      savedPercussionColor_(savedPercussionColor), savedNoteColors_(savedNoteColors) {''',
)
replace_once(
    "test_view.cpp",
    "        s.percussionColor=static_cast<COLORREF>(self ? self->savedPercussionColor_ : RGB(255,255,255));\n",
    "        s.percussionColor=static_cast<COLORREF>(self ? self->savedPercussionColor_ : RGB(255,255,255));\n"
    "        if (self) {\n"
    "            for (size_t i = 0; i < s.noteColors.size(); ++i)\n"
    "                s.noteColors[i] = static_cast<COLORREF>(self->savedNoteColors_[i]);\n"
    "        }\n",
)

print("v0.1.04: minimal 12-color per-instance persistence patch applied.")
