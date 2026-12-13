from pathlib import Path
import os

root=Path(os.environ["MPX_SRC"])
def read(n): return (root/n).read_text(encoding="utf-8")
def write(n,s): (root/n).write_text(s,encoding="utf-8",newline="")
def once(n,a,b):
    s=read(n); c=s.count(a)
    if c!=1: raise RuntimeError(f"{n}: expected one anchor, found {c}: {a[:100]!r}")
    write(n,s.replace(a,b))
def allrep(n,a,b):
    s=read(n); c=s.count(a)
    if c<1: raise RuntimeError(f"{n}: anchor missing: {a[:100]!r}")
    write(n,s.replace(a,b))

# v0.1.06 operates from the exact v0.1.05 state layout and settings reader.
# Extend the instance state for all values the current renderer actually consumes.
once("test_controller.h",
"    std::array<int32, 5> layoutColors_{};\n",
"    std::array<int32, 5> layoutColors_{};\n"
"    std::array<int32, 5> extraColors_{}; // controls, pan center, instrument text, reserved, reserved\n"
"    std::array<int32, 2> extraValues_{}; // instrument font size, reserved\n")
once("test_view.h",
"std::array<int32, 5> getIniLayoutColors();\n",
"std::array<int32, 5> getIniLayoutColors();\n"
"std::array<int32, 5> getIniExtraColors();\n"
"std::array<int32, 2> getIniExtraValues();\n")
once("test_view.h",
"             std::array<int32, 5>& savedLayoutColors);",
"             std::array<int32, 5>& savedLayoutColors,\n"
"             std::array<int32, 5>& savedExtraColors,\n"
"             std::array<int32, 2>& savedExtraValues);")
once("test_view.h",
"    std::array<int32, 5>& savedLayoutColors_;\n",
"    std::array<int32, 5>& savedLayoutColors_;\n"
"    std::array<int32, 5>& savedExtraColors_;\n"
"    std::array<int32, 2>& savedExtraValues_;\n")
# Increase the state tail version to 5; retain old state stream readers.
once("test_controller.cpp",
"const LayoutState layout{layoutValues_, layoutColors_};",
"const LayoutState layout{layoutValues_, layoutColors_};")
once("test_controller.cpp",
"    result = state->write(const_cast<LayoutState*>(&layout), static_cast<int32>(sizeof(layout)), &written);\n"
"    return result == kResultOk && written == static_cast<int32>(sizeof(layout)) ? kResultOk : kResultFalse;",
"    result = state->write(const_cast<LayoutState*>(&layout), static_cast<int32>(sizeof(layout)), &written);\n"
"    if (result != kResultOk || written != static_cast<int32>(sizeof(layout))) return kResultFalse;\n"
"    struct ExtraState { std::array<int32,5> colors; std::array<int32,2> values; };\n"
"    const ExtraState extra{extraColors_, extraValues_}; written=0;\n"
"    result=state->write(const_cast<ExtraState*>(&extra),static_cast<int32>(sizeof(extra)),&written);\n"
"    return result==kResultOk && written==static_cast<int32>(sizeof(extra)) ? kResultOk : kResultFalse;")
once("test_controller.cpp",
"kStateMagic, 4, kHasGeometry | kHasPercussionColor | kHasNoteColors,",
"kStateMagic, 5, kHasGeometry | kHasPercussionColor | kHasNoteColors,")
once("test_controller.cpp",
"saved.version != 2 && saved.version != 3 && saved.version != 4)",
"saved.version != 2 && saved.version != 3 && saved.version != 4 && saved.version != 5)")
once("test_controller.cpp",
"    if (saved.version == 4) {",
"    if (saved.version >= 4) {")
once("test_controller.cpp",
"    return kResultOk;\n}\n\ntresult PLUGIN_API TestController::initialize",
"    if (saved.version >= 5) {\n"
"        struct ExtraState { std::array<int32,5> colors; std::array<int32,2> values; } extra{};\n"
"        bytesRead=0;\n"
"        if (state->read(&extra,static_cast<int32>(sizeof(extra)),&bytesRead)==kResultOk && bytesRead==static_cast<int32>(sizeof(extra))) {\n"
"            extraColors_=extra.colors; extraValues_=extra.values;\n"
"        }\n"
"    }\n"
"    return kResultOk;\n}\n\ntresult PLUGIN_API TestController::initialize")
once("test_controller.cpp",
"    layoutColors_ = getIniLayoutColors();\n",
"    layoutColors_ = getIniLayoutColors();\n"
"    extraColors_ = getIniExtraColors();\n"
"    extraValues_ = getIniExtraValues();\n")
once("test_controller.cpp",
"return new TestView(editorWidth_, editorHeight_, percussionColor_, noteColors_, layoutValues_, layoutColors_);",
"return new TestView(editorWidth_, editorHeight_, percussionColor_, noteColors_, layoutValues_, layoutColors_, extraColors_, extraValues_);")
# Update version metadata.
once("CMakeLists.txt","VERSION 0.1.05","VERSION 0.1.06")
allrep("test_entry.cpp",'"0.1.05"','"0.1.06"')
once("test_view.cpp",'L"v0.1.05"','L"v0.1.06"')

# Add runtime preset state and reload parser. Start from the instance's current Settings,
# so missing keys are deliberately left untouched.
once("test_view.cpp",
"    COLORREF appNameColor = RGB(10,10,10);\n};",
"    COLORREF appNameColor = RGB(10,10,10);\n"
"    std::wstring loadedPresetName;\n};")
once("test_view.cpp",
"const Settings& settings() {\n    static const Settings value = loadSettings();\n    return value;\n}",
"const Settings& settings() {\n    static const Settings value = loadSettings();\n    return value;\n}\n"
"\n"
"void applyPresetFile(const std::wstring& path, Settings& s) {\n"
"    if (path.empty() || GetFileAttributesW(path.c_str()) == INVALID_FILE_ATTRIBUTES) return;\n"
"    s.background=iniColor(path,L\"Interface\",L\"Background\",s.background);\n"
"    const wchar_t* keys[12]={L\"Notecol_C\",L\"Notecol_C_SHARP\",L\"Notecol_D\",L\"Notecol_D_SHARP\",L\"Notecol_E\",L\"Notecol_F\",L\"Notecol_F_SHARP\",L\"Notecol_G\",L\"Notecol_G_SHARP\",L\"Notecol_A\",L\"Notecol_A_SHARP\",L\"Notecol_B\"};\n"
"    for(int i=0;i<12;++i) s.noteColors[i]=iniColor(path,L\"Notes\",keys[i],s.noteColors[i]);\n"
"    s.percussionColor=iniColor(path,L\"Notes\",L\"PercussionColor\",s.percussionColor);\n"
"    iniPair(path,L\"Notes\",L\"NotePixelWH\",s.notePixelW,s.notePixelH);\n"
"    iniPair(path,L\"Notes\",L\"PercuPixelWH\",s.percussionPixelW,s.percussionPixelH);\n"
"    s.sharpPixelShift=iniInt(path,L\"Notes\",L\"SharpPixelShift\",s.sharpPixelShift);\n"
"    s.percussionSharpPixelShift=iniInt(path,L\"Notes\",L\"PercuSharpPixelShift\",s.percussionSharpPixelShift);\n"
"    s.pitchBendRange=(std::max)(0,iniInt(path,L\"Notes\",L\"pitchbendrange\",s.pitchBendRange));\n"
"    s.velocityMinimum=std::clamp(iniFloat(path,L\"Notes\",L\"VelocityMinimumPercent\",s.velocityMinimum),0.0f,100.0f);\n"
"    s.velocityCurve=std::clamp(iniFloat(path,L\"Notes\",L\"VelocityCurve\",s.velocityCurve),0.01f,8.0f);\n"
"    s.displayRowX=(std::max)(0,iniInt(path,L\"Display\",L\"DisplayRowX\",s.displayRowX));\n"
"    s.displayRowY=(std::max)(0,iniInt(path,L\"Display\",L\"DisplayRowY\",s.displayRowY));\n"
"    s.interlinesH=(std::max)(0,iniInt(path,L\"Display\",L\"InterlinesH\",s.interlinesH));\n"
"    s.footerY=(std::max)(1,iniInt(path,L\"FooterText\",L\"FooterY\",s.footerY));\n"
"    s.firstNote=std::clamp(iniInt(path,L\"Display\",L\"FirstNote\",s.firstNote),0,127);\n"
"    s.lastNote=std::clamp(iniInt(path,L\"Display\",L\"LastNote\",s.lastNote),0,127);\n"
"    if(s.lastNote<s.firstNote) std::swap(s.firstNote,s.lastNote);\n"
"    s.lineThickness=std::clamp(iniInt(path,L\"Display\",L\"LineThickness\",s.lineThickness),1,8);\n"
"    s.linesColor=iniColor(path,L\"Display\",L\"LinesColor\",s.linesColor);\n"
"    s.middleCColor=iniColor(path,L\"Display\",L\"LinesMiddleC3color\",s.middleCColor);\n"
"    s.octaveCColor=iniColor(path,L\"Display\",L\"LinesCOctavesCcolor\",s.octaveCColor);\n"
"    s.midiControlsColor=iniColor(path,L\"Display\",L\"MidiLinearControlsColor\",s.midiControlsColor);\n"
"    s.panCenterColor=iniColor(path,L\"Display\",L\"verticalPanCenterLine\",s.panCenterColor);\n"
"    s.instrumentFontColor=iniColor(path,L\"Display\",L\"InstrumentFontColor\",s.instrumentFontColor);\n"
"    s.instrumentFontSize=std::clamp(iniInt(path,L\"Display\",L\"InstrumentFontSize\",s.instrumentFontSize),6,48);\n"
"    s.appNameFontSize=std::clamp(iniInt(path,L\"FooterText\",L\"AppNameFontSize\",s.appNameFontSize),6,48);\n"
"    s.appNameColor=iniColor(path,L\"FooterText\",L\"AppNameColor\",s.appNameColor);\n"
"}")
# State for per-window dynamic settings; these don't change the persistent host controller layout.
once("test_view.h",
"    std::array<int32, 5>& savedLayoutColors_;\n",
"    std::array<int32, 5>& savedLayoutColors_;\n"
"    std::array<int32, 5>& savedExtraColors_;\n"
"    std::array<int32, 2>& savedExtraValues_;\n"
"    Settings* unusedSettingsForwardDeclarationGuard_ = nullptr;\n")
# Add members to class as plain runtime data (settings struct is local TU type, so store primitives directly).
once("test_view.h",
"    Settings* unusedSettingsForwardDeclarationGuard_ = nullptr;\n",
"    std::array<int32, 5>& savedExtraColors_;\n"
"    std::array<int32, 2>& savedExtraValues_;\n"
"    int32 loadedVelocityMinimum_ = 20;\n"
"    int32 loadedVelocityCurveMilli_ = 2000;\n"
"    std::wstring loadedPresetName_;\n")
# Header needs string include.
once("test_view.h","#include <array>\n","#include <array>\n#include <string>\n")
# Extend helpers/constructor
once("test_view.cpp",
"TestView::TestView(int32& savedWidth, int32& savedHeight, int32& savedPercussionColor,\n"
"                   std::array<int32, 12>& savedNoteColors,\n"
"                   std::array<int32, 16>& savedLayoutValues,\n"
"                   std::array<int32, 5>& savedLayoutColors)\n"
"    : CPluginView(), savedWidth_(savedWidth), savedHeight_(savedHeight),\n"
"      savedPercussionColor_(savedPercussionColor), savedNoteColors_(savedNoteColors),\n"
"      savedLayoutValues_(savedLayoutValues), savedLayoutColors_(savedLayoutColors) {",
"std::array<int32,5> getIniExtraColors() { const auto& s=settings(); return {static_cast<int32>(s.midiControlsColor),static_cast<int32>(s.panCenterColor),static_cast<int32>(s.instrumentFontColor),0,0}; }\n"
"std::array<int32,2> getIniExtraValues() { const auto& s=settings(); return {s.instrumentFontSize,static_cast<int32>(s.velocityMinimum*1000.0f)}; }\n"
"\n"
"TestView::TestView(int32& savedWidth, int32& savedHeight, int32& savedPercussionColor,\n"
"                   std::array<int32, 12>& savedNoteColors,\n"
"                   std::array<int32, 16>& savedLayoutValues,\n"
"                   std::array<int32, 5>& savedLayoutColors,\n"
"                   std::array<int32, 5>& savedExtraColors,\n"
"                   std::array<int32, 2>& savedExtraValues)\n"
"    : CPluginView(), savedWidth_(savedWidth), savedHeight_(savedHeight),\n"
"      savedPercussionColor_(savedPercussionColor), savedNoteColors_(savedNoteColors),\n"
"      savedLayoutValues_(savedLayoutValues), savedLayoutColors_(savedLayoutColors),\n"
"      savedExtraColors_(savedExtraColors), savedExtraValues_(savedExtraValues) {")
# This GUI patch uses the Windows common dialog; link comdlg32.
# Add the runtime settings snapshot to TestView class.
once("test_view.h","    std::wstring loadedPresetName_;\n",
"    std::wstring loadedPresetName_;\n")
# Draw the button instead of compiler date.
once("test_view.cpp",
"    const int quarter=referenceWidth/4;\n"
"    RECT nameRect{8,footerTop,quarter,referenceHeight};\n"
"    RECT versionRect{quarter,footerTop,quarter*2,referenceHeight};\n"
"    RECT dateRect{quarter*2,footerTop,quarter*3,referenceHeight};\n"
"    RECT authorRect{quarter*3,footerTop,referenceWidth-8,referenceHeight};\n"
"\n"
"    const std::string compilerDate=__DATE__;\n"
"    char monthText[4]{};\n"
"    int day=0,year=0;\n"
"    std::sscanf(compilerDate.c_str(),\"%3s %d %d\",monthText,&day,&year);\n"
"    const char* months[]={\"Jan\",\"Feb\",\"Mar\",\"Apr\",\"May\",\"Jun\",\"Jul\",\"Aug\",\"Sep\",\"Oct\",\"Nov\",\"Dec\"};\n"
"    int month=0;\n"
"    for(int i=0;i<12;++i) if(compilerDate.find(months[i])==0) month=i+1;\n"
"    wchar_t dateText[16]{};\n"
"    swprintf_s(dateText,L\"%04d %02d %02d\",year,month,day);\n"
"\n"
"    DrawTextW(dc,L\"MIDIPIXELSVST\",-1,&nameRect,DT_LEFT|DT_VCENTER|DT_SINGLELINE|DT_END_ELLIPSIS);\n"
"    DrawTextW(dc,L\"v0.1.05\",-1,&versionRect,DT_CENTER|DT_VCENTER|DT_SINGLELINE);\n"
"    DrawTextW(dc,dateText,-1,&dateRect,DT_CENTER|DT_VCENTER|DT_SINGLELINE);\n"
"    DrawTextW(dc,L\"cslevine & IA\",-1,&authorRect,DT_RIGHT|DT_VCENTER|DT_SINGLELINE);",
"    const int quarter=referenceWidth/4;\n"
"    RECT nameRect{8,footerTop,quarter,referenceHeight};\n"
"    RECT versionRect{quarter,footerTop,quarter*2,referenceHeight};\n"
"    RECT presetRect{quarter*2,footerTop,quarter*3,referenceHeight};\n"
"    RECT authorRect{quarter*3,footerTop,referenceWidth-8,referenceHeight};\n"
"    DrawTextW(dc,L\"MIDIPIXELSVST\",-1,&nameRect,DT_LEFT|DT_VCENTER|DT_SINGLELINE|DT_END_ELLIPSIS);\n"
"    DrawTextW(dc,L\"v0.1.06\",-1,&versionRect,DT_CENTER|DT_VCENTER|DT_SINGLELINE);\n"
"    const wchar_t* presetLabel=L\"LOAD PRESET\";\n"
"    RECT buttonRect=presetRect; InflateRect(&buttonRect,-5,-5);\n"
"    HBRUSH buttonBrush=CreateSolidBrush(RGB(55,65,75)); FillRect(dc,&buttonRect,buttonBrush); DeleteObject(buttonBrush);\n"
"    FrameRect(dc,&buttonRect,static_cast<HBRUSH>(GetStockObject(GRAY_BRUSH)));\n"
"    DrawTextW(dc,presetLabel,-1,&buttonRect,DT_CENTER|DT_VCENTER|DT_SINGLELINE);\n"
"    DrawTextW(dc,L\"cslevine & IA\",-1,&authorRect,DT_RIGHT|DT_VCENTER|DT_SINGLELINE);")
# Draw click hit-testing in client coordinates using the reference aspect scaling already in use.
once("test_view.cpp",
"    if (message == WM_TIMER && wParam == kRefreshTimer) {\n"
"        InvalidateRect(hwnd,nullptr,FALSE);\n"
"        return 0;\n"
"    }",
"    if (message == WM_TIMER && wParam == kRefreshTimer) {\n"
"        InvalidateRect(hwnd,nullptr,FALSE);\n"
"        return 0;\n"
"    }\n"
"    if (message == WM_LBUTTONUP && self) {\n"
"        RECT r{}; GetClientRect(hwnd,&r);\n"
"        const int rw=(std::max)(1,static_cast<int>(r.right-r.left));\n"
"        const int rh=(std::max)(1,static_cast<int>(r.bottom-r.top));\n"
"        Settings cur=settings();\n"
"        cur.percussionColor=static_cast<COLORREF>(self->savedPercussionColor_);\n"
"        for(size_t i=0;i<12;++i) cur.noteColors[i]=static_cast<COLORREF>(self->savedNoteColors_[i]);\n"
"        const auto& v=self->savedLayoutValues_; cur.notePixelW=v[0]; cur.displayRowX=v[7]; cur.displayRowY=v[8]; cur.firstNote=v[9]; cur.lastNote=v[10]; cur.lineThickness=v[11]; cur.interlinesH=v[12]; cur.footerY=v[13];\n"
"        const int refW=cur.displayRowX+(cur.lastNote-cur.firstNote+1)*cur.notePixelW+kRightMargin;\n"
"        const int refH=cur.displayRowY+16*(cur.lineThickness+cur.interlinesH)+cur.footerY;\n"
"        const int x=static_cast<int>(GET_X_LPARAM(lParam))*refW/rw;\n"
"        const int y=static_cast<int>(GET_Y_LPARAM(lParam))*refH/rh;\n"
"        const int q=refW/4, top=refH-cur.footerY;\n"
"        if(x>=q*2 && x<q*3 && y>=top) {\n"
"            wchar_t folder[MAX_PATH]{};\n"
"            HMODULE module=nullptr;\n"
"            if(GetModuleHandleExW(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS|GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT,reinterpret_cast<LPCWSTR>(&moduleSettingsPath),&module)) {\n"
"                wchar_t file[MAX_PATH]{}; const DWORD n=GetModuleFileNameW(module,file,MAX_PATH);\n"
"                if(n && n<MAX_PATH) { auto p=std::filesystem::path(file).parent_path().parent_path()/L\"datas utilisateur\"; wcscpy_s(folder,p.c_str()); }\n"
"            }\n"
"            wchar_t selected[MAX_PATH]{};\n"
"            OPENFILENAMEW ofn{}; ofn.lStructSize=sizeof(ofn); ofn.hwndOwner=GetParent(hwnd); ofn.lpstrFilter=L\"Fichiers INI (*.ini)\\0*.ini\\0Tous les fichiers (*.*)\\0*.*\\0\\0\"; ofn.lpstrFile=selected; ofn.nMaxFile=MAX_PATH; ofn.lpstrInitialDir=folder; ofn.Flags=OFN_FILEMUSTEXIST|OFN_PATHMUSTEXIST|OFN_HIDEREADONLY; ofn.lpstrDefExt=L\"ini\";\n"
"            if(GetOpenFileNameW(&ofn)) {\n"
"                Settings updated=cur; applyPresetFile(selected,updated);\n"
"                self->savedPercussionColor_=static_cast<int32>(updated.percussionColor);\n"
"                for(size_t i=0;i<12;++i) self->savedNoteColors_[i]=static_cast<int32>(updated.noteColors[i]);\n"
"                self->savedLayoutValues_={updated.notePixelW,updated.notePixelH,updated.sharpPixelShift,updated.percussionPixelW,updated.percussionPixelH,updated.percussionSharpPixelShift,updated.pitchBendRange,updated.displayRowX,updated.displayRowY,updated.firstNote,updated.lastNote,updated.lineThickness,updated.interlinesH,updated.footerY,updated.appNameFontSize,0};\n"
"                self->savedLayoutColors_={static_cast<int32>(updated.background),static_cast<int32>(updated.linesColor),static_cast<int32>(updated.middleCColor),static_cast<int32>(updated.octaveCColor),static_cast<int32>(updated.appNameColor)};\n"
"                self->savedExtraColors_={static_cast<int32>(updated.midiControlsColor),static_cast<int32>(updated.panCenterColor),static_cast<int32>(updated.instrumentFontColor),0,0};\n"
"                self->savedExtraValues_={updated.instrumentFontSize,static_cast<int32>(updated.velocityMinimum*1000.0f)};\n"
"                self->loadedPresetName_=std::filesystem::path(selected).filename().wstring();\n"
"                if(self->staticBitmap_){DeleteObject(self->staticBitmap_);self->staticBitmap_=nullptr;} self->staticWidth_=self->staticHeight_=0;\n"
"                InvalidateRect(hwnd,nullptr,TRUE);\n"
"            }\n"
"            return 0;\n"
"        }\n"
"    }")
# Apply per-instance extra values to paint Settings.
once("test_view.cpp",
"            s.appNameColor=static_cast<COLORREF>(c[4]);\n",
"            s.appNameColor=static_cast<COLORREF>(c[4]);\n"
"            const auto& ec=self->savedExtraColors_; s.midiControlsColor=static_cast<COLORREF>(ec[0]); s.panCenterColor=static_cast<COLORREF>(ec[1]); s.instrumentFontColor=static_cast<COLORREF>(ec[2]);\n"
"            s.instrumentFontSize=self->savedExtraValues_[0]; s.velocityMinimum=static_cast<float>(self->savedExtraValues_[1])/1000.0f;\n")
once("test_view.cpp",
"        const int referenceWidth=s.displayRowX",
"        const int referenceWidth=s.displayRowX")
# Link comdlg32 for GetOpenFileNameW.
once("CMakeLists.txt","target_link_libraries(MIDIPIXELSVST PRIVATE sdk)","target_link_libraries(MIDIPIXELSVST PRIVATE sdk comdlg32)")
print("v0.1.06 patch prepared.")
