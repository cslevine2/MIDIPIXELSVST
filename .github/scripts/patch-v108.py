from pathlib import Path
import os

root = Path(os.environ["MPX_SRC"])
view = root / "test_view.cpp"
src = view.read_text(encoding="utf-8")

old = """    const int quarter=referenceWidth/4;
    RECT nameRect{8,footerTop,quarter,referenceHeight};
    RECT versionRect{quarter,footerTop,quarter*2,referenceHeight};
    RECT presetRect{quarter*2,footerTop,quarter*3,referenceHeight};
    RECT authorRect{quarter*3,footerTop,referenceWidth-8,referenceHeight};
    DrawTextW(dc,L"MIDIPIXELSVST",-1,&nameRect,DT_LEFT|DT_VCENTER|DT_SINGLELINE|DT_END_ELLIPSIS);
    DrawTextW(dc,L"v0.1.07",-1,&versionRect,DT_CENTER|DT_VCENTER|DT_SINGLELINE);
    RECT buttonRect=presetRect; InflateRect(&buttonRect,-5,-5);
    HBRUSH buttonBrush=CreateSolidBrush(RGB(55,65,75)); FillRect(dc,&buttonRect,buttonBrush); DeleteObject(buttonBrush);
    FrameRect(dc,&buttonRect,static_cast<HBRUSH>(GetStockObject(GRAY_BRUSH)));
    DrawTextW(dc,L"LOAD PRESET",-1,&buttonRect,DT_CENTER|DT_VCENTER|DT_SINGLELINE);
    DrawTextW(dc,L"cslevine & IA",-1,&authorRect,DT_RIGHT|DT_VCENTER|DT_SINGLELINE);"""
new = """    RECT presetRect{8,footerTop,referenceWidth/3,referenceHeight};
    RECT titleRect{0,footerTop,referenceWidth,referenceHeight};
    RECT authorRect{referenceWidth*2/3,footerTop,referenceWidth-8,referenceHeight};
    DrawTextW(dc,L"LOAD PRESET",-1,&presetRect,DT_LEFT|DT_VCENTER|DT_SINGLELINE);
    DrawTextW(dc,L"MIDIPIXELS  v0.1.08",-1,&titleRect,DT_CENTER|DT_VCENTER|DT_SINGLELINE);
    DrawTextW(dc,L"cslevine & IA",-1,&authorRect,DT_RIGHT|DT_VCENTER|DT_SINGLELINE);"""
if src.count(old) != 1:
    raise RuntimeError(f"footer drawing block expected once, found {src.count(old)}")
src = src.replace(old, new)

old_click = """        const int q=refW/4, top=refH-cur.footerY;
        if(x>=q*2 && x<q*3 && y>=top) {"""
new_click = """        const int top=refH-cur.footerY;
        HFONT hitFont=CreateFontW(cur.appNameFontSize,0,0,0,FW_NORMAL,FALSE,FALSE,FALSE,
            DEFAULT_CHARSET,OUT_DEFAULT_PRECIS,CLIP_DEFAULT_PRECIS,DEFAULT_QUALITY,
            DEFAULT_PITCH|FF_DONTCARE,L"Segoe UI");
        HDC measureDC=GetDC(hwnd);
        HGDIOBJ previousFont=SelectObject(measureDC,hitFont);
        SIZE presetTextSize{};
        GetTextExtentPoint32W(measureDC,L"LOAD PRESET",11,&presetTextSize);
        SelectObject(measureDC,previousFont);
        ReleaseDC(hwnd,measureDC);
        DeleteObject(hitFont);
        const int presetTop=top+(cur.footerY-presetTextSize.cy)/2;
        if(x>=8 && x<8+presetTextSize.cx &&
           y>=presetTop && y<presetTop+presetTextSize.cy) {"""
if src.count(old_click) != 1:
    raise RuntimeError(f"preset hit-test anchor expected once, found {src.count(old_click)}")
src = src.replace(old_click, new_click)

src = src.replace('L"v0.1.07"', 'L"v0.1.08"')
if 'v0.1.07' in src:
    raise RuntimeError("Unexpected old version string remains in test_view.cpp")
view.write_text(src, encoding="utf-8", newline="")

cmake = root / "CMakeLists.txt"
c = cmake.read_text(encoding="utf-8")
if c.count("VERSION 0.1.07") != 1:
    raise RuntimeError("CMake version anchor missing or ambiguous")
cmake.write_text(c.replace("VERSION 0.1.07", "VERSION 0.1.08"), encoding="utf-8", newline="")

entry = root / "test_entry.cpp"
e = entry.read_text(encoding="utf-8")
if e.count('"0.1.07"') != 2:
    raise RuntimeError(f"test_entry expected two 0.1.07 version fields, found {e.count(chr(34)+'0.1.07'+chr(34))}")
entry.write_text(e.replace('"0.1.07"', '"0.1.08"'), encoding="utf-8", newline="")

print("v0.1.08 footer layout and text-only preset hit target applied.")
