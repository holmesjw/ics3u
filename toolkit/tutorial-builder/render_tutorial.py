#!/usr/bin/env python3
"""Tutorial video renderer (course-agnostic: the course label comes from the spec).

Turns a lesson spec (JSON) into a narrated 1080p MP4 walkthrough with a
Thonny-style editor + Shell, real Python execution, burned-in captions and an
.srt sidecar.

Usage:
    python3 render_tutorial.py spec.json out_dir/ [--voice am_michael] [--preview]

Spec format (see README.md next to this file for the full reference):
{
  "title": "5.6 Power Tools for Lists", "subtitle": "len(), .sort() and .pop()",
  "file": "power_tools.py",
  "scenes": [
    {"type": "title", "beats": [{"say": "..."}]},
    {"type": "slide", "heading": "...", "beats": [{"bullet": "...", "say": "..."}]},
    {"type": "code", "code": "optional starting code", "beats": [
        {"type_code": "x = 1\n", "say": "..."},          # typed at end of file
        {"insert_after": {"anchor": "88", "text": ", 100"}, "say": "..."},
        {"replace": {"old": "bad line\n", "new": "typed fix\n"}},    # delete old, type new
        {"set_code": "..."},                              # instant replace
        {"highlight": [3, 5], "say": "..."},              # line range (1-based), [] clears
        {"run": true, "stdin": "", "say": "..."},         # runs editor code for real
        {"shell_highlight": ["Highest"], "say": "..."},   # highlight output lines
        {"pause": 1.0}
    ]}
  ]
}
Every beat may also carry "caption" (on-screen text when it should differ from
the spoken "say" text, e.g. say "length function", caption "len()").
"""
import argparse, json, os, re, subprocess, sys, tempfile, textwrap, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pygments.lexers import PythonLexer
from pygments.token import Token

W, H, FPS = 1920, 1080, 24
TYPE_CPS = 28          # typing speed, characters per second
GAP = 0.35             # silence after each spoken beat
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- fonts
def _font(cands, size):
    for c in cands:
        if os.path.exists(c):
            return ImageFont.truetype(c, size)
    return ImageFont.load_default(size)

MONO = ["/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", "C:/Windows/Fonts/consola.ttf"]
MONO_B = ["/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", "C:/Windows/Fonts/consolab.ttf"]
SANS = ["/usr/share/fonts/opentype/inter/Inter-Regular.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "C:/Windows/Fonts/segoeui.ttf"]
SANS_B = ["/usr/share/fonts/opentype/inter/Inter-Bold.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/segoeuib.ttf"]
SANS_SB = ["/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"] + SANS_B
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

F_CODE = _font(MONO, 25); F_CODE_B = _font(MONO_B, 25)
F_SHELL = _font(MONO, 22); F_SHELL_B = _font(MONO_B, 22)
F_UI = _font(SANS, 22); F_UI_B = _font(SANS_SB, 22)
F_CAP = _font(SANS_SB, 34)
F_H1 = _font(SANS_B, 76); F_H2 = _font(SANS, 38); F_H3 = _font(SANS_B, 54)
F_BUL = _font(SANS, 40); F_BUL_CODE = _font(MONO, 38); F_SMALL = _font(SANS, 26)
_emoji_font = ImageFont.truetype(EMOJI, 109) if os.path.exists(EMOJI) else None
_emoji_cache = {}

def emoji_img(ch, size):
    key = (ch, size)
    if key not in _emoji_cache:
        im = Image.new("RGBA", (136, 128), (0, 0, 0, 0))
        try:
            ImageDraw.Draw(im).text((0, 0), ch, font=_emoji_font, embedded_color=True)
            bb = im.getbbox() or (0, 0, 1, 1)
            im = im.crop(bb).resize((size, size), Image.LANCZOS)
        except Exception:
            im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        _emoji_cache[key] = im
    return _emoji_cache[key]

def is_wide(ch):
    return ord(ch) >= 0x2600 and _emoji_font is not None and ch not in "─━│"

# ---------------------------------------------------------------- palette
C = dict(
    bg="#f3f3f3", title="#2b2d31", title_fg="#e8e8e8", toolbar="#e9e9e9",
    editor="#ffffff", gutter="#f4f4f4", gutter_fg="#9a9a9a", tab="#ffffff",
    tab_off="#dcdcdc", border="#c8c8c8", hl="#fff3b0", hl_edge="#f2b705",
    shell="#ffffff", shell_fg="#1f1f1f", prompt="#8a8a8a", err="#c62828",
    cap_bg="#16213e", cap_fg="#ffffff", accent="#2e7d32", accent2="#1565c0",
    slide_bg="#0f2a44", slide_fg="#ffffff", slide_sub="#9cc3e6", chip="#f2b705",
)
TOK = {
    Token.Keyword: ("#7a1fa2", True), Token.Keyword.Constant: ("#7a1fa2", True),
    Token.Name.Builtin: ("#1565c0", False), Token.Name.Builtin.Pseudo: ("#1565c0", False),
    Token.Literal.String: ("#2e7d32", False), Token.Literal.Number: ("#c25e00", False),
    Token.Comment: ("#8d8d8d", False), Token.Operator.Word: ("#7a1fa2", True),
    Token.Name.Function: ("#00838f", False),
}

def tok_style(tt):
    while tt is not None:
        if tt in TOK:
            return TOK[tt]
        tt = tt.parent
    return ("#1f1f1f", False)

def highlight_lines(code):
    """Return list of lines, each a list of (text, color, bold)."""
    lines = [[]]
    for tt, val in PythonLexer(stripnl=False, ensurenl=False).get_tokens(code):
        col, bold = tok_style(tt)
        parts = val.split("\n")
        for i, p in enumerate(parts):
            if i:
                lines.append([])
            if p:
                lines[-1].append((p, col, bold))
    return lines

# ---------------------------------------------------------------- drawing helpers
def draw_runs(img, d, x, y, runs, font, font_b, cw, size, max_x=None):
    col_i = 0
    for text, color, bold in runs:
        for ch in text:
            px = x + col_i * cw
            if max_x and px > max_x:
                return col_i
            if is_wide(ch):
                e = emoji_img(ch, size)
                img.paste(e, (int(px), int(y + 2)), e)
                col_i += 2
            else:
                d.text((px, y), ch, font=font_b if bold else font, fill=color)
                col_i += 1
    return col_i

def text_w(d, s, f):
    return d.textlength(s, font=f)

def wrap_px(d, s, f, maxw):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if text_w(d, t, f) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def draw_caption(img, d, cap):
    if not cap:
        return
    lines = wrap_px(d, cap, F_CAP, W - 260)[-2:]
    bh = 40 + 46 * len(lines)
    y0 = H - bh - 22
    maxw = max(text_w(d, l, F_CAP) for l in lines)
    x0 = (W - maxw) / 2 - 28
    d.rounded_rectangle([x0, y0, W - x0, y0 + bh], 18, fill=C["cap_bg"])
    for i, l in enumerate(lines):
        d.text(((W - text_w(d, l, F_CAP)) / 2, y0 + 20 + i * 46), l, font=F_CAP, fill=C["cap_fg"])

def draw_inline_code_text(img, d, x, y, s, f_txt, f_code, fill, code_fill):
    """Draws text where `backticked` parts use mono font in a chip."""
    parts = re.split(r"(`[^`]+`)", s)
    for p in parts:
        if p.startswith("`") and p.endswith("`"):
            t = p[1:-1]
            w = text_w(d, t, f_code)
            d.rounded_rectangle([x - 4, y - 2, x + w + 8, y + f_code.size + 10], 8, fill="#1d3f61")
            d.text((x + 2, y + 2), t, font=f_code, fill=code_fill)
            x += w + 14
        else:
            d.text((x, y), p, font=f_txt, fill=fill)
            x += text_w(d, p, f_txt)

# ---------------------------------------------------------------- screens
def render_title(st):
    img = Image.new("RGB", (W, H), C["slide_bg"]); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 18, H], fill=C["chip"])
    d.text((150, 300), st["course"], font=F_H2, fill=C["slide_sub"])
    y = 370
    for l in wrap_px(d, st["title"], F_H1, W - 300):
        d.text((150, y), l, font=F_H1, fill=C["slide_fg"]); y += 96
    y += 10
    draw_inline_code_text(img, d, 150, y, st["subtitle"], F_H2, F_BUL_CODE, C["slide_sub"], "#ffd54f")
    if st.get("part"):
        d.text((150, H - 220), st["part"], font=F_SMALL, fill=C["slide_sub"])
    draw_caption(img, d, st.get("caption"))
    return img

def render_slide(st):
    img = Image.new("RGB", (W, H), C["slide_bg"]); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 18, H], fill=C["chip"])
    d.text((150, 110), st["heading"], font=F_H3, fill=C["slide_fg"])
    d.rectangle([150, 190, 270, 196], fill=C["chip"])
    y = 250
    for b in st["bullets"]:
        d.ellipse([150, y + 16, 166, y + 32], fill=C["chip"])
        lines = wrap_px(d, b, F_BUL, W - 420)
        for l in lines:
            draw_inline_code_text(img, d, 195, y, l, F_BUL, F_BUL_CODE, C["slide_fg"], "#ffd54f")
            y += 58
        y += 26
    draw_caption(img, d, st.get("caption"))
    return img

ED_X0, ED_Y0, ED_X1, ED_Y1 = 20, 128, 1210, 930
SH_X0, SH_Y0, SH_X1, SH_Y1 = 1230, 128, 1900, 930
LINE_H = 34; GUT = 70
SH_LINE_H = 30

def _cw(f):
    return f.getlength("M")

CW, SCW = _cw(F_CODE), _cw(F_SHELL)

def render_ide(st):
    img = Image.new("RGB", (W, H), C["bg"]); d = ImageDraw.Draw(img)
    # window title bar + toolbar
    d.rectangle([0, 0, W, 44], fill=C["title"])
    d.text((24, 10), f"Thonny  -  {st['file']}", font=F_UI, fill=C["title_fg"])
    for i, c in enumerate(["#ff5f57", "#febc2e", "#28c840"]):
        d.ellipse([W - 130 + i * 36, 13, W - 112 + i * 36, 31], fill=c)
    d.rectangle([0, 44, W, 88], fill=C["toolbar"])
    # toolbar: run button (green triangle) pulses when running
    run_on = st.get("run_flash", 0) > 0
    bx = 30
    for label in ["New", "Open", "Save"]:
        d.rounded_rectangle([bx, 52, bx + 74, 82], 6, fill="#dedede"); d.text((bx + 12, 55), label, font=F_UI, fill="#444"); bx += 86
    d.rounded_rectangle([bx, 50, bx + 46, 84], 8, fill="#2e7d32" if run_on else "#dedede")
    d.polygon([(bx + 16, 57), (bx + 16, 77), (bx + 34, 67)], fill="#ffffff" if run_on else "#2e7d32")
    d.text((bx + 58, 55), "Run (F5)", font=F_UI_B if run_on else F_UI, fill="#2e7d32" if run_on else "#555")
    # editor tab
    d.rectangle([ED_X0, 96, ED_X0 + 260, 128], fill=C["tab"], outline=C["border"])
    d.text((ED_X0 + 14, 99), st["file"], font=F_UI, fill="#222")
    d.rectangle([ED_X0, ED_Y0, ED_X1, ED_Y1], fill=C["editor"], outline=C["border"])
    d.rectangle([ED_X0 + 1, ED_Y0 + 1, ED_X0 + GUT, ED_Y1 - 1], fill=C["gutter"])
    code = st["code"]; lines = highlight_lines(code)
    nvis = (ED_Y1 - ED_Y0 - 16) // LINE_H
    top = st["scroll"]
    first = int(top); frac = top - first
    hl = st.get("highlight") or []
    for vi in range(nvis + 2):
        li = first + vi
        if li >= len(lines):
            break
        y = ED_Y0 + 10 + (vi - frac) * LINE_H
        if y < ED_Y0 or y + LINE_H > ED_Y1:
            continue
        if hl and hl[0] <= li + 1 <= hl[1]:
            d.rectangle([ED_X0 + GUT + 1, y - 2, ED_X1 - 1, y + LINE_H - 4], fill=C["hl"])
            d.rectangle([ED_X0 + GUT + 1, y - 2, ED_X0 + GUT + 6, y + LINE_H - 4], fill=C["hl_edge"])
        n = str(li + 1)
        d.text((ED_X0 + GUT - 14 - text_w(d, n, F_CODE), y), n, font=F_CODE, fill=C["gutter_fg"])
        draw_runs(img, d, ED_X0 + GUT + 16, y, lines[li], F_CODE, F_CODE_B, CW, F_CODE.size, ED_X1 - CW)
    # caret
    if st.get("caret") is not None and st.get("caret_on"):
        cl, cc = st["caret"]
        y = ED_Y0 + 10 + (cl - top) * LINE_H
        if ED_Y0 <= y <= ED_Y1 - LINE_H:
            x = ED_X0 + GUT + 16 + cc * CW
            d.rectangle([x, y, x + 2, y + LINE_H - 6], fill="#111")
    # shell
    d.rectangle([SH_X0, 96, SH_X0 + 120, 128], fill=C["tab"], outline=C["border"])
    d.text((SH_X0 + 14, 99), "Shell", font=F_UI, fill="#222")
    d.rectangle([SH_X0, SH_Y0, SH_X1, SH_Y1], fill=C["shell"], outline=C["border"])
    max_cols = int((SH_X1 - SH_X0 - 30) // SCW)
    rows = []  # (text, kind)
    for raw, kind in st["shell"]:
        for seg in (raw.split("\n")):
            wrapped = textwrap.wrap(seg, max_cols, replace_whitespace=False, drop_whitespace=False) or [""]
            rows += [(w, kind) for w in wrapped]
    s_nvis = (SH_Y1 - SH_Y0 - 16) // SH_LINE_H
    s_top = int(round(st.get("shell_scroll", 0)))
    s_top = max(0, min(s_top, max(0, len(rows) - s_nvis)))
    st["_shell_rows"] = len(rows)
    shl = st.get("shell_hl") or []
    for vi, (text, kind) in enumerate(rows[s_top:s_top + s_nvis]):
        y = SH_Y0 + 10 + vi * SH_LINE_H
        if shl and any(h in text for h in shl):
            d.rectangle([SH_X0 + 1, y - 2, SH_X1 - 1, y + SH_LINE_H - 3], fill=C["hl"])
            d.rectangle([SH_X0 + 1, y - 2, SH_X0 + 6, y + SH_LINE_H - 3], fill=C["hl_edge"])
        color = {"prompt": C["prompt"], "err": C["err"], "out": C["shell_fg"]}[kind]
        draw_runs(img, d, SH_X0 + 16, y, [(text, color, kind == "prompt")], F_SHELL, F_SHELL_B, SCW, 22)
    if not st["shell"]:
        d.text((SH_X0 + 16, SH_Y0 + 10), ">>>", font=F_SHELL_B, fill=C["prompt"])
    draw_caption(img, d, st.get("caption"))
    return img

# ---------------------------------------------------------------- tts
class TTS:
    def __init__(self, voice, speed):
        from kokoro_onnx import Kokoro
        model = os.environ.get("KOKORO_MODEL", os.path.join(HERE, "models", "kokoro-v1.0.int8.onnx"))
        voices = os.environ.get("KOKORO_VOICES", os.path.join(HERE, "models", "voices-v1.0.bin"))
        self.k = Kokoro(model, voices); self.voice = voice; self.speed = speed
    def say(self, text):
        s, sr = self.k.create(text, voice=self.voice, speed=self.speed, lang="en-us")
        return np.asarray(s, dtype=np.float32), sr

def run_python(code, stdin="", timeout=10):
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "prog.py")
        open(p, "w", encoding="utf-8").write(code)
        r = subprocess.run([sys.executable, "-I", p], input=stdin, capture_output=True, text=True,
                           timeout=timeout, cwd=td, env={"PYTHONIOENCODING": "utf-8", "PATH": os.environ.get("PATH", "")})
    err = r.stderr.replace(p, "prog.py")
    return r.stdout, err

# ---------------------------------------------------------------- timeline
def fmt_srt(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def set_code_size(px):
    global F_CODE, F_CODE_B, CW, LINE_H
    F_CODE = _font(MONO, px); F_CODE_B = _font(MONO_B, px)
    CW = _cw(F_CODE); LINE_H = int(round(px * 1.36))

def build(spec, out_dir, voice, speed, preview=False):
    set_code_size(spec.get("code_size", 25))
    os.makedirs(out_dir, exist_ok=True)
    tts = None if preview else TTS(voice, speed)
    sr = 24000
    audio = []; frames_written = 0; srt = []; t_audio = 0.0
    base = spec.get("output_name") or re.sub(r"[^A-Za-z0-9]+", "_", spec["title"]).strip("_").lower()
    mp4 = os.path.join(out_dir, base + ".mp4"); wav = os.path.join(out_dir, base + ".wav")
    vid = os.path.join(out_dir, base + "_video.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                           "-crf", "20", "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
    last = {"key": None, "bytes": None}
    contact = []

    def emit(img_fn, state, n, key):
        nonlocal frames_written
        for _ in range(n):
            k = key()
            if k != last["key"]:
                last["key"] = k; last["bytes"] = img_fn(state).tobytes()
            ff.stdin.write(last["bytes"]); frames_written += 1

    file = spec.get("file", "main.py")
    ide = dict(file=file, code="", scroll=0.0, highlight=[], shell=[], shell_scroll=0, shell_hl=[],
               caret=None, caret_on=False, caption="", run_flash=0)
    for si, sc in enumerate(spec["scenes"]):
        typ = sc["type"]
        if typ == "title":
            st = dict(course=spec.get("course", ""), title=spec["title"],
                      subtitle=sc.get("subtitle", spec.get("subtitle", "")), part=sc.get("part"), caption="")
            fn = render_title
        elif typ == "slide":
            st = dict(heading=sc["heading"], bullets=list(sc.get("bullets", [])), caption="")
            fn = render_slide
        else:
            st = ide; fn = render_ide
            if "code" in sc:
                ide["code"] = sc["code"]; ide["scroll"] = 0.0
            if sc.get("clear_shell", True):
                ide["shell"] = []; ide["shell_hl"] = []; ide["shell_scroll"] = 0
            ide["highlight"] = []
        for bi, b in enumerate(sc.get("beats", [])):
            # ---- state changes at beat start
            typed = ""; anchor_pos = None
            if typ == "slide" and b.get("bullet"):
                st["bullets"].append(b["bullet"])
            if typ == "code":
                if "set_code" in b:
                    ide["code"] = b["set_code"]
                if "type_code" in b:
                    typed = b["type_code"]; anchor_pos = len(ide["code"])
                if "insert_after" in b:
                    a = b["insert_after"]; i = ide["code"].index(a["anchor"]) + len(a["anchor"])
                    typed = a["text"]; anchor_pos = i
                if "replace" in b:
                    r = b["replace"]; i = ide["code"].index(r["old"])
                    ide["code"] = ide["code"][:i] + ide["code"][i + len(r["old"]):]
                    typed = r["new"]; anchor_pos = i
                if "delete" in b:
                    ide["code"] = ide["code"].replace(b["delete"], "", 1)
                if "highlight" in b:
                    ide["highlight"] = b["highlight"]
                if "shell_highlight" in b:
                    ide["shell_hl"] = b["shell_highlight"]
            # ---- audio
            say = b.get("say", "")
            if say and tts:
                samples, sr = tts.say(say)
            elif say:
                samples = np.zeros(int(sr * max(1.5, len(say) / 15)), np.float32)
            else:
                samples = np.zeros(0, np.float32)
            dur_say = len(samples) / sr
            dur_type = len(typed) / TYPE_CPS
            run_out = None
            if typ == "code" and b.get("run"):
                full = ide["code"][:anchor_pos] + typed + ide["code"][anchor_pos:] if typed else ide["code"]
                out, err = run_python(full, b.get("stdin", ""))
                run_out = (out, err)
            dur = max(dur_say + (GAP if say else 0), dur_type + 0.4, b.get("pause", 0), 0.4 if not say else 0)
            if b.get("hold"):
                dur += b["hold"]
            if run_out:
                dur = max(dur, 1.2)
            nfr = int(round(dur * FPS))
            caption = b.get("caption", say)
            if say:
                srt.append((t_audio, t_audio + dur_say, caption))
            audio.append(samples); audio.append(np.zeros(int(round(nfr / FPS * sr)) - len(samples), np.float32)
                                                if int(round(nfr / FPS * sr)) > len(samples) else np.zeros(0, np.float32))
            t_audio += nfr / FPS
            st["caption"] = caption
            # ---- frames
            if typ != "code":
                emit(fn, st, nfr, lambda: (si, bi))
                contact.append(fn(st))
                continue
            pre = ide["code"]
            ntyped_frames = int(round(dur_type * FPS))
            for f in range(nfr):
                if typed:
                    n = min(len(typed), int(f / FPS * TYPE_CPS) + 1) if f < ntyped_frames else len(typed)
                    ide["code"] = pre[:anchor_pos] + typed[:n] + pre[anchor_pos:]
                    upto = ide["code"][:anchor_pos + n]
                    cl = upto.count("\n"); cc = len(upto.split("\n")[-1])
                    ide["caret"] = (cl, cc); ide["caret_on"] = (f < ntyped_frames + 6) or (f // 12) % 2 == 0
                    focus = (cl, cl)
                else:
                    ide["caret"] = None
                    hl = ide["highlight"]
                    focus = (hl[0] - 1, hl[1] - 1) if hl else None
                # smooth scroll editor toward focus
                nvis = (ED_Y1 - ED_Y0 - 16) // LINE_H
                if focus:
                    tgt = ide["scroll"]
                    if focus[0] < ide["scroll"] + 1 or focus[1] > ide["scroll"] + nvis - 2:
                        tgt = max(0, focus[0] - 3) if focus[1] - focus[0] < nvis - 4 else focus[0]
                    total = ide["code"].count("\n") + 1
                    tgt = max(0, min(tgt, max(0, total - nvis + 1)))
                    ide["scroll"] += (tgt - ide["scroll"]) * 0.25
                    if abs(tgt - ide["scroll"]) < 0.02:
                        ide["scroll"] = float(tgt)
                # run happens after typing finishes + 0.3s
                if run_out and f == ntyped_frames + int(0.3 * FPS):
                    out, err = run_out
                    ide["shell"] = [(f">>> %Run {ide['file']}", "prompt")]
                    if out:
                        ide["shell"].append((out.rstrip("\n"), "out"))
                    if err:
                        ide["shell"].append((err.rstrip("\n"), "err"))
                    ide["shell"].append((">>>", "prompt"))
                    ide["run_flash"] = int(0.6 * FPS); ide["shell_scroll"] = 0
                    run_out = None
                if ide["run_flash"] > 0:
                    ide["run_flash"] -= 1
                # shell scroll toward first highlighted row
                if ide["shell_hl"] and "_shell_rows" in ide:
                    rows = []
                    max_cols = int((SH_X1 - SH_X0 - 30) // SCW)
                    for raw, kind in ide["shell"]:
                        for seg in raw.split("\n"):
                            rows += textwrap.wrap(seg, max_cols, replace_whitespace=False, drop_whitespace=False) or [""]
                    idx = next((i for i, r in enumerate(rows) if any(h in r for h in ide["shell_hl"])), 0)
                    s_nvis = (SH_Y1 - SH_Y0 - 16) // SH_LINE_H
                    if not (ide["shell_scroll"] <= idx < ide["shell_scroll"] + s_nvis - 1):
                        ide["shell_scroll"] = max(0, idx - 2)
                elif ide["shell"] and b.get("shell_tail"):
                    ide["shell_scroll"] = 10 ** 6
                emit(render_ide, ide, 1, lambda: (ide["code"], round(ide["scroll"], 3), tuple(ide["highlight"]),
                                                    len(ide["shell"]), ide["shell_scroll"], tuple(ide["shell_hl"]),
                                                    ide["caret"], ide["caret_on"], ide["caption"], ide["run_flash"] > 0))
            ide["code"] = pre[:anchor_pos] + typed + pre[anchor_pos:] if typed else ide["code"]
            ide["caret"] = None
            contact.append(render_ide(ide))
    ff.stdin.close(); ff.wait()
    pcm = np.concatenate(audio) if audio else np.zeros(1, np.float32)
    with wave.open(wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(pcm, -1, 1) * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", wav, "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "160k", "-shortest", "-movflags", "+faststart", mp4], check=True)
    os.remove(vid); os.remove(wav)
    with open(os.path.join(out_dir, base + ".srt"), "w", encoding="utf-8") as f:
        for i, (a, b2, t) in enumerate(srt, 1):
            f.write(f"{i}\n{fmt_srt(a)} --> {fmt_srt(b2)}\n{t.replace('`', '')}\n\n")
    with open(os.path.join(out_dir, base + "_transcript.txt"), "w", encoding="utf-8") as f:
        f.write(spec["title"] + "\n\n" + "\n".join(t.replace("`", "") for _, _, t in srt) + "\n")
    # contact sheet for quick review
    thumbs = [c.resize((480, 270)) for c in contact]
    cols = 4; rows_n = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 480, rows_n * 270), "white")
    for i, t in enumerate(thumbs):
        sheet.paste(t, ((i % cols) * 480, (i // cols) * 270))
    sheet.save(os.path.join(out_dir, base + "_contact.jpg"), quality=80)
    print(f"{mp4}  {t_audio:.1f}s  {frames_written} frames  {len(srt)} captions")
    return mp4

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("spec"); ap.add_argument("out_dir")
    ap.add_argument("--voice", default="am_michael"); ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--preview", action="store_true", help="silent placeholder audio, fast check of visuals")
    a = ap.parse_args()
    build(json.load(open(a.spec, encoding="utf-8")), a.out_dir, a.voice, a.speed, a.preview)
