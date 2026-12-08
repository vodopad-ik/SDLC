# -*- coding: utf-8 -*-
"""
Generates three crisp, pure-vector UML 2.5 static diagrams (PDF + 300 DPI PNG)
for Lab 6 ("Моделирование статической структуры системы на языке UML")
for the Elor C++ synchronous call translation system.
"""
import os
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Circle, Arc, Ellipse
import pypdfium2 as pdfium

plt.rcParams["font.family"] = "Times New Roman"
plt.rcParams["pdf.fonttype"] = 42
plt.rcParams["ps.fonttype"] = 42
plt.rcParams["mathtext.default"] = "regular"

SDLC_UML_DIR = r"C:\Users\user\SDLC\docs\lab6\uml"
LAB6_DIAG_DIR = r"C:\Users\user\OneDrive\Documentos\ЖРЦПО\lab6\Диаграммы_Лаба_6"
CHECK_DIR = r"C:\Users\user\.gemini\antigravity\brain\92d0f07c-18dd-440c-a8de-e04ba46debf9\scratch\lab6_diag_check"

for d in (SDLC_UML_DIR, LAB6_DIAG_DIR, CHECK_DIR):
    os.makedirs(d, exist_ok=True)


def draw_polyline(ax, pts, lw=1.0, ls="-", arrow="none", head_len=0.19, head_w=0.095):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    x0, y0 = pts[-2]
    x1, y1 = pts[-1]
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    ux, uy = (dx / L, dy / L) if L else (1.0, 0.0)
    px, py = -uy, ux

    if arrow == "hollow_triangle":
        bx, by = x1 - head_len * ux, y1 - head_len * uy
        ax.plot(xs[:-1] + [bx], ys[:-1] + [by], color="black", lw=lw, ls=ls, zorder=3)
        tri = Polygon(
            [
                (x1, y1),
                (bx + head_w * px, by + head_w * py),
                (bx - head_w * px, by - head_w * py),
            ],
            closed=True, facecolor="white", edgecolor="black", lw=lw, zorder=5
        )
        ax.add_patch(tri)
    elif arrow == "open":
        ax.plot(xs, ys, color="black", lw=lw, ls=ls, zorder=3)
        ax.plot(
            [x1 - head_len * ux + head_w * px, x1, x1 - head_len * ux - head_w * px],
            [y1 - head_len * uy + head_w * py, y1, y1 - head_len * uy - head_w * py],
            color="black", lw=lw, zorder=5
        )
    else:
        ax.plot(xs, ys, color="black", lw=lw, ls=ls, zorder=3)


def draw_filled_diamond(ax, x, y, direction="down", size=0.14, lw=1.0):
    if direction == "down":
        pts = [(x, y), (x + size * 0.62, y - size), (x, y - 2 * size), (x - size * 0.62, y - size)]
    elif direction == "up":
        pts = [(x, y), (x + size * 0.62, y + size), (x, y + 2 * size), (x - size * 0.62, y + size)]
    elif direction == "right":
        pts = [(x, y), (x + size, y + size * 0.62), (x + 2 * size, y), (x + size, y - size * 0.62)]
    else:
        pts = [(x, y), (x - size, y + size * 0.62), (x - 2 * size, y), (x - size, y - size * 0.62)]
    ax.add_patch(Polygon(pts, closed=True, facecolor="black", edgecolor="black", lw=lw, zorder=5))


def draw_class_box(ax, x, y, w, name, attrs, ops, stereotype=None, min_h=None):
    lh = 0.27
    pad_y = 0.14
    header_h = (0.62 if stereotype else 0.44)
    attr_h = max(0.24, len(attrs) * lh + 2 * pad_y) if attrs else 0.16
    op_h = max(0.24, len(ops) * lh + 2 * pad_y) if ops else 0.16
    total_h = header_h + attr_h + op_h
    if min_h and total_h < min_h:
        op_h += (min_h - total_h)
        total_h = min_h

    y_bot = y - total_h
    ax.add_patch(Rectangle((x, y_bot), w, total_h, facecolor="white", edgecolor="black", lw=1.0, zorder=2))
    y_div1 = y - header_h
    y_div2 = y_div1 - attr_h
    ax.plot([x, x + w], [y_div1, y_div1], color="black", lw=0.9, zorder=3)
    ax.plot([x, x + w], [y_div2, y_div2], color="black", lw=0.9, zorder=3)

    if stereotype:
        ax.text(x + w / 2, y - 0.19, f"«{stereotype}»", ha="center", va="center", fontsize=10.0, zorder=4)
        ax.text(x + w / 2, y - 0.44, name, ha="center", va="center", fontsize=12.0, fontweight="bold", zorder=4)
    else:
        ax.text(x + w / 2, y - header_h / 2, name, ha="center", va="center", fontsize=12.0, fontweight="bold", zorder=4)

    cy = y_div1 - pad_y - lh * 0.45
    for line in attrs:
        ax.text(x + 0.13, cy, line, ha="left", va="center", fontsize=10.0, zorder=4)
        cy -= lh

    cy = y_div2 - pad_y - lh * 0.45
    for line in ops:
        ax.text(x + 0.13, cy, line, ha="left", va="center", fontsize=10.0, zorder=4)
        cy -= lh

    return {
        "x": x, "y_top": y, "y_bot": y_bot, "w": w, "h": total_h,
        "cx": x + w / 2, "cy": y_bot + total_h / 2
    }


def draw_component_icon(ax, x_right, y_top, scale=1.0):
    w = 0.24 * scale
    h = 0.30 * scale
    rx = x_right - 0.14 * scale - w
    ry = y_top - 0.12 * scale - h
    ax.add_patch(Rectangle((rx, ry), w, h, facecolor="white", edgecolor="black", lw=0.85, zorder=5))
    tw = 0.13 * scale
    th = 0.075 * scale
    ax.add_patch(Rectangle((rx - tw / 2, ry + h * 0.62), tw, th, facecolor="white", edgecolor="black", lw=0.85, zorder=6))
    ax.add_patch(Rectangle((rx - tw / 2, ry + h * 0.22), tw, th, facecolor="white", edgecolor="black", lw=0.85, zorder=6))


def draw_port(ax, x, y, size=0.11):
    ax.add_patch(Rectangle((x - size / 2, y - size / 2), size, size, facecolor="white", edgecolor="black", lw=0.9, zorder=7))


def draw_ball_socket(ax, x, y, provided_side="right", r_ball=0.10, r_sock=0.165, lw=1.0):
    ax.add_patch(Circle((x, y), r_ball, facecolor="white", edgecolor="black", lw=lw, zorder=6))
    if provided_side == "right":
        theta1, theta2 = 90, 270
    elif provided_side == "left":
        theta1, theta2 = -90, 90
    elif provided_side == "down":
        theta1, theta2 = 0, 180
    else:
        theta1, theta2 = 180, 360
    ax.add_patch(Arc((x, y), 2 * r_sock, 2 * r_sock, angle=0, theta1=theta1, theta2=theta2, color="black", lw=lw, zorder=6))


def draw_component_box(ax, x, y_bot, w, h, title, stereotype="component"):
    ax.add_patch(Rectangle((x, y_bot), w, h, facecolor="white", edgecolor="black", lw=1.0, zorder=2))
    draw_component_icon(ax, x + w, y_bot + h, scale=1.0)
    ax.text(x + w / 2 - 0.08, y_bot + h * 0.65, f"«{stereotype}»", ha="center", va="center", fontsize=9.8, zorder=4)
    ax.text(x + w / 2 - 0.08, y_bot + h * 0.34, title, ha="center", va="center", fontsize=11.3, fontweight="bold", zorder=4)


def draw_3d_node(ax, x, y_bot, w, h, d=0.22, title_lines=None, stereotype="device"):
    top_pts = [(x, y_bot + h), (x + d, y_bot + h + d), (x + w + d, y_bot + h + d), (x + w, y_bot + h)]
    ax.add_patch(Polygon(top_pts, closed=True, facecolor="white", edgecolor="black", lw=1.0, zorder=1))
    right_pts = [(x + w, y_bot), (x + w + d, y_bot + d), (x + w + d, y_bot + h + d), (x + w, y_bot + h)]
    ax.add_patch(Polygon(right_pts, closed=True, facecolor="white", edgecolor="black", lw=1.0, zorder=1))
    ax.add_patch(Rectangle((x, y_bot), w, h, facecolor="white", edgecolor="black", lw=1.0, zorder=2))
    if title_lines:
        ty = y_bot + h - 0.24
        if stereotype:
            ax.text(x + w / 2, ty, f"«{stereotype}»", ha="center", va="center", fontsize=9.8, zorder=4)
            ty -= 0.28
        for idx, line in enumerate(title_lines):
            weight = "bold" if idx == 0 else "normal"
            fsize = 11.2 if idx == 0 else 10.2
            ax.text(x + w / 2, ty, line, ha="center", va="center", fontsize=fsize, fontweight=weight, zorder=4)
            ty -= 0.30


def draw_cylinder(ax, x, y_bot, w, h, label_lines):
    eh = 0.22
    ax.add_patch(Ellipse((x + w / 2, y_bot + eh / 2), w, eh, facecolor="white", edgecolor="black", lw=1.0, zorder=2))
    ax.add_patch(Rectangle((x, y_bot + eh / 2), w, h - eh, facecolor="white", edgecolor="none", zorder=2))
    ax.plot([x, x], [y_bot + eh / 2, y_bot + h - eh / 2], color="black", lw=1.0, zorder=3)
    ax.plot([x + w, x + w], [y_bot + eh / 2, y_bot + h - eh / 2], color="black", lw=1.0, zorder=3)
    ax.add_patch(Ellipse((x + w / 2, y_bot + h - eh / 2), w, eh, facecolor="white", edgecolor="black", lw=1.0, zorder=3))
    cy = y_bot + h * 0.48 if len(label_lines) == 1 else y_bot + h * 0.54
    for line in label_lines:
        ax.text(x + w / 2, cy, line, ha="center", va="center", fontsize=9.6, fontweight="bold", zorder=4)
        cy -= 0.24


def save_diagram(fig, base_name, ru_pdf_name):
    pdf_git = os.path.join(SDLC_UML_DIR, f"{base_name}.pdf")
    png_git = os.path.join(SDLC_UML_DIR, f"{base_name}.png")
    pdf_lab6 = os.path.join(LAB6_DIAG_DIR, ru_pdf_name)

    fig.savefig(pdf_git, format="pdf", bbox_inches="tight", pad_inches=0.18)
    fig.savefig(pdf_lab6, format="pdf", bbox_inches="tight", pad_inches=0.18)
    fig.savefig(png_git, format="png", dpi=240, bbox_inches="tight", pad_inches=0.18)
    plt.close(fig)

    pdoc = pdfium.PdfDocument(pdf_lab6)
    pdoc[0].render(scale=1.5).to_pil().save(os.path.join(CHECK_DIR, f"{base_name}.png"))
    sz = os.path.getsize(pdf_lab6)
    print(f"OK {base_name}: saved {ru_pdf_name} ({sz} bytes, pages={len(pdoc)})")


# ==============================================================================
# 1. CLASS DIAGRAM (8 classes/interfaces, clean padding, zero text overlaps!)
# ==============================================================================
def build_class_diagram():
    fig, ax = plt.subplots(figsize=(12.6, 8.0))
    ax.set_xlim(0, 15.2)
    ax.set_ylim(0, 9.7)
    ax.set_aspect("equal")
    ax.axis("off")

    # Left column (width 4.45 for generous right padding)
    b_ui = draw_class_box(
        ax, 0.30, 9.25, 4.45,
        name="OverlayController",
        attrs=[
            "− targetPid : UInt32 [0..1]",
            "− langPair : String",
            "− activeSession : CallSession [0..1]",
        ],
        ops=[
            "+ setSource(pid : UInt32 [0..1]) : void",
            "+ startTranslation() : void",
            "+ stopTranslation() : void",
        ]
    )

    b_iface = draw_class_box(
        ax, 0.30, 5.45, 4.45,
        name="IAudioCaptureService",
        stereotype="interface",
        attrs=[],
        ops=[
            "+ startCapture(pid : UInt32 [0..1]) : Boolean",
            "+ readChunks() : AudioChunk [*]",
            "+ stopCapture() : void",
        ]
    )

    b_wasapi = draw_class_box(
        ax, 0.30, 2.65, 4.45,
        name="WasapiAudioCapture",
        attrs=[
            "− ringBuffer : SpscRingBuffer",
            "− sampleRate : UInt32",
        ],
        ops=[
            "+ startCapture(pid : UInt32 [0..1]) : Boolean",
            "+ readChunks() : AudioChunk [*]",
            "+ stopCapture() : void",
        ]
    )

    # Center column
    b_orch = draw_class_box(
        ax, 5.45, 7.05, 4.20,
        name="SessionOrchestrator",
        attrs=[
            "− capture : IAudioCaptureService",
            "− pipeline : TranslationPipeline",
        ],
        ops=[
            "+ runSession(pid : UInt32 [0..1],",
            "   langPair : String) : CallSession",
        ]
    )

    b_chunk = draw_class_box(
        ax, 5.45, 3.65, 4.20,
        name="AudioChunk",
        attrs=[
            "− timestampMs : Int64",
            "− sampleRate : UInt32",
            "− channels : UInt16",
            "− role : SpeakerRole",
            "− pcmData : Int16 [*]",
            "− rmsLevel : Float",
        ],
        ops=[]
    )

    # Right column (generous vertical gaps for «create» and 1 *-- 0..*!)
    b_pipe = draw_class_box(
        ax, 10.45, 9.25, 4.45,
        name="TranslationPipeline",
        attrs=[
            "− vadThreshold : Float",
            "− silenceMs : UInt32",
        ],
        ops=[
            "+ process(chunks : AudioChunk [*])",
            "   : CallSession",
            "− inferVad(chunk : AudioChunk) : Float",
        ]
    )

    b_sess = draw_class_box(
        ax, 10.45, 5.95, 4.45,
        name="CallSession",
        attrs=[
            "− sessionId : String",
            "− targetPid : UInt32 [0..1]",
            "− avgLatencyMs : UInt32 [0..1]",
        ],
        ops=[
            "+ appendTurn(seg : TurnSegment) : void",
            "+ exportMarkdown(path : String) : Boolean",
        ]
    )

    b_turn = draw_class_box(
        ax, 10.45, 2.55, 4.45,
        name="TurnSegment",
        attrs=[
            "− turnId : String",
            "− role : SpeakerRole",
            "− startMs : Int64",
            "− endMs : Int64 [0..1]",
            "− finalText : String",
            "− isFinal : Boolean",
        ],
        ops=[]
    )

    # === RELATIONS ===
    # 1. OverlayController --> SessionOrchestrator
    draw_polyline(ax, [(b_ui["x"] + b_ui["w"], b_ui["cy"] + 0.10), (b_orch["cx"], b_ui["cy"] + 0.10), (b_orch["cx"], b_orch["y_top"])], arrow="open")

    # 2. SessionOrchestrator --> IAudioCaptureService
    draw_polyline(ax, [(b_orch["x"], b_orch["cy"]), (b_iface["cx"], b_orch["cy"]), (b_iface["cx"], b_iface["y_top"])], arrow="open")

    # 3. SessionOrchestrator --> TranslationPipeline
    draw_polyline(ax, [(b_orch["x"] + b_orch["w"], b_orch["cy"]), (10.05, b_orch["cy"]), (10.05, b_pipe["cy"]), (b_pipe["x"], b_pipe["cy"])], arrow="open")

    # 4. WasapiAudioCapture ..|> IAudioCaptureService
    draw_polyline(ax, [(b_wasapi["cx"], b_wasapi["y_top"]), (b_iface["cx"], b_iface["y_bot"])], ls="--", arrow="hollow_triangle")

    # 5. IAudioCaptureService ..> AudioChunk
    draw_polyline(ax, [(b_iface["x"] + b_iface["w"], b_iface["cy"] - 0.10), (b_chunk["cx"], b_iface["cy"] - 0.10), (b_chunk["cx"], b_chunk["y_top"])], ls="--", arrow="open")

    # 6. TranslationPipeline ..> CallSession <<create>>
    draw_polyline(ax, [(b_pipe["cx"], b_pipe["y_bot"]), (b_sess["cx"], b_sess["y_top"])], ls="--", arrow="open")
    ax.text(b_pipe["cx"] + 0.15, (b_pipe["y_bot"] + b_sess["y_top"]) / 2, "«create»", ha="left", va="center", fontsize=10.2)

    # 7. CallSession 1 *-- 0..* TurnSegment
    cx_r = b_sess["cx"]
    draw_filled_diamond(ax, cx_r, b_sess["y_bot"], direction="down", size=0.14)
    ax.plot([cx_r, cx_r], [b_sess["y_bot"] - 0.28, b_turn["y_top"]], color="black", lw=1.0, zorder=3)
    ax.text(cx_r + 0.18, b_sess["y_bot"] - 0.22, "1", ha="left", va="center", fontsize=10.5)
    ax.text(cx_r + 0.18, b_turn["y_top"] + 0.22, "0..*", ha="left", va="center", fontsize=10.5)

    save_diagram(fig, "class", "Диаграмма классов.pdf")


# ==============================================================================
# 2. COMPONENT DIAGRAM (clean ports, ball-and-socket, zero label collisions!)
# ==============================================================================
def build_component_diagram():
    fig, ax = plt.subplots(figsize=(12.6, 7.6))
    ax.set_xlim(0, 15.2)
    ax.set_ylim(0, 9.2)
    ax.set_aspect("equal")
    ax.axis("off")

    # Outer «subsystem» Elor
    sub_x, sub_y, sub_w, sub_h = 0.40, 0.50, 10.35, 8.25
    ax.add_patch(Rectangle((sub_x, sub_y), sub_w, sub_h, facecolor="white", edgecolor="black", lw=1.1, zorder=1))
    ax.plot([sub_x, sub_x + sub_w], [sub_y + sub_h - 0.52, sub_y + sub_h - 0.52], color="black", lw=0.95, zorder=2)
    draw_component_icon(ax, sub_x + sub_w, sub_y + sub_h, scale=1.0)
    ax.text(sub_x + sub_w / 2, sub_y + sub_h - 0.26, "«subsystem» Elor", ha="center", va="center", fontsize=12.0, fontweight="bold", zorder=4)
    ax.text(sub_x + sub_w / 2, sub_y + sub_h - 0.78, "internal structure", ha="center", va="center", fontsize=10.2, zorder=4)

    cw, ch = 3.25, 1.05
    ui_x, ui_y = 0.90, 6.55
    cfg_x, cfg_y = 6.95, 6.55
    draw_component_box(ax, ui_x, ui_y, cw, ch, "Stealth Overlay UI")
    draw_component_box(ax, cfg_x, cfg_y, cw, ch, "Settings & Credentials")

    eng_x, eng_y = 0.90, 4.45
    vad_x, vad_y = 6.95, 4.45
    draw_component_box(ax, eng_x, eng_y, cw, ch, "Session Engine")
    draw_component_box(ax, vad_x, vad_y, cw, ch, "VAD & Turn Detector")

    aud_x, aud_y = 6.95, 2.85
    draw_component_box(ax, aud_x, aud_y, cw, ch, "Audio Capture")

    stt_x, stt_y = 0.90, 1.05
    exp_x, exp_y = 6.95, 1.05
    draw_component_box(ax, stt_x, stt_y, cw, ch, "STT Translation Client")
    draw_component_box(ax, exp_x, exp_y, cw, ch, "Transcript Export")

    # External Components with generous spacing from subsystem boundary
    ext_x, ext_w = 12.15, 2.70
    wasapi_y = 2.85
    gemini_y = 1.05
    draw_component_box(ax, ext_x, wasapi_y, ext_w, ch, "Windows WASAPI")
    draw_component_box(ax, ext_x, gemini_y, ext_w, ch, "Gemini Live API")

    # 1. Stealth Overlay UI -> Settings & Credentials (IConfig)
    y1 = ui_y + ch / 2
    mx1 = (ui_x + cw + cfg_x) / 2
    draw_port(ax, ui_x + cw, y1)
    draw_port(ax, cfg_x, y1)
    ax.plot([ui_x + cw, mx1 - 0.165], [y1, y1], color="black", lw=1.0, zorder=3)
    ax.plot([mx1 + 0.10, cfg_x], [y1, y1], color="black", lw=1.0, zorder=3)
    draw_ball_socket(ax, mx1, y1, provided_side="right")
    ax.text(mx1, y1 + 0.28, "IConfig", ha="center", va="bottom", fontsize=10.2)

    # 2. Stealth Overlay UI -> Session Engine (IControlRpc)
    x_ui_eng = ui_x + cw / 2
    my_ui_eng = (ui_y + eng_y + ch) / 2
    draw_port(ax, x_ui_eng, ui_y)
    draw_port(ax, x_ui_eng, eng_y + ch)
    ax.plot([x_ui_eng, x_ui_eng], [ui_y, my_ui_eng + 0.165], color="black", lw=1.0, zorder=3)
    ax.plot([x_ui_eng, x_ui_eng], [my_ui_eng - 0.10, eng_y + ch], color="black", lw=1.0, zorder=3)
    draw_ball_socket(ax, x_ui_eng, my_ui_eng, provided_side="down")
    ax.text(x_ui_eng + 0.24, my_ui_eng, "IControlRpc", ha="left", va="center", fontsize=10.2)

    # 3. Session Engine -> VAD & Turn Detector (IVadTurn)
    y2 = eng_y + ch / 2
    mx2 = (eng_x + cw + vad_x) / 2
    draw_port(ax, eng_x + cw, y2)
    draw_port(ax, vad_x, y2)
    ax.plot([eng_x + cw, mx2 - 0.165], [y2, y2], color="black", lw=1.0, zorder=3)
    ax.plot([mx2 + 0.10, vad_x], [y2, y2], color="black", lw=1.0, zorder=3)
    draw_ball_socket(ax, mx2, y2, provided_side="right")
    ax.text(mx2, y2 + 0.28, "IVadTurn", ha="center", va="bottom", fontsize=10.2)

    # 4. Session Engine -> Audio Capture (IAudioCapture)
    y_eng_low = eng_y + 0.24
    y_aud_mid = aud_y + ch / 2
    draw_port(ax, eng_x + cw, y_eng_low)
    draw_port(ax, aud_x, y_aud_mid)
    mx_aud = 5.90
    ax.plot([eng_x + cw, 4.75, 4.75, mx_aud - 0.165], [y_eng_low, y_eng_low, y_aud_mid, y_aud_mid], color="black", lw=1.0, zorder=3)
    ax.plot([mx_aud + 0.10, aud_x], [y_aud_mid, y_aud_mid], color="black", lw=1.0, zorder=3)
    draw_ball_socket(ax, mx_aud, y_aud_mid, provided_side="right")
    ax.text(mx_aud, y_aud_mid + 0.28, "IAudioCapture", ha="center", va="bottom", fontsize=10.2)

    # 5. Session Engine -> STT Translation Client (ISttStream) — label placed cleanly on LEFT!
    x_eng_stt = eng_x + cw / 2
    my_eng_stt = (eng_y + stt_y + ch) / 2
    draw_port(ax, x_eng_stt, eng_y)
    draw_port(ax, x_eng_stt, stt_y + ch)
    ax.plot([x_eng_stt, x_eng_stt], [eng_y, my_eng_stt + 0.165], color="black", lw=1.0, zorder=3)
    ax.plot([x_eng_stt, x_eng_stt], [my_eng_stt - 0.10, stt_y + ch], color="black", lw=1.0, zorder=3)
    draw_ball_socket(ax, x_eng_stt, my_eng_stt, provided_side="down")
    ax.text(x_eng_stt - 0.24, my_eng_stt, "ISttStream", ha="right", va="center", fontsize=10.2)

    # 6. STT Translation Client -> Transcript Export (ITranscript)
    y_bot = stt_y + ch / 2
    mx_bot = (stt_x + cw + exp_x) / 2
    draw_port(ax, stt_x + cw, y_bot)
    draw_port(ax, exp_x, y_bot)
    ax.plot([stt_x + cw, mx_bot - 0.165], [y_bot, y_bot], color="black", lw=1.0, zorder=3)
    ax.plot([mx_bot + 0.10, exp_x], [y_bot, y_bot], color="black", lw=1.0, zorder=3)
    draw_ball_socket(ax, mx_bot, y_bot, provided_side="right")
    ax.text(mx_bot, y_bot + 0.28, "ITranscript", ha="center", va="bottom", fontsize=10.2)

    # 7. Session Engine -> Transcript Export (ISessionLog)
    x_exp_top = exp_x + 0.90
    x_eng_r = eng_x + cw - 0.35
    y_mid_bus = 2.40
    draw_port(ax, x_eng_r, eng_y)
    draw_port(ax, x_exp_top, exp_y + ch)
    mx_bus = 5.60
    ax.plot([x_eng_r, x_eng_r, mx_bus - 0.165], [eng_y, y_mid_bus, y_mid_bus], color="black", lw=1.0, zorder=3)
    ax.plot([mx_bus + 0.10, x_exp_top, x_exp_top], [y_mid_bus, y_mid_bus, exp_y + ch], color="black", lw=1.0, zorder=3)
    draw_ball_socket(ax, mx_bus, y_mid_bus, provided_side="right")
    ax.text(mx_bus, y_mid_bus + 0.26, "ISessionLog", ha="center", va="bottom", fontsize=10.2)

    # 8. Audio Capture -> Windows WASAPI (WASAPI)
    b_x = sub_x + sub_w
    draw_port(ax, aud_x + cw, y_aud_mid)
    draw_port(ax, b_x, y_aud_mid)
    draw_port(ax, ext_x, y_aud_mid)
    mx_ext1 = (b_x + ext_x) / 2
    ax.plot([aud_x + cw, b_x], [y_aud_mid, y_aud_mid], color="black", lw=1.0, zorder=3)
    ax.plot([b_x, mx_ext1 - 0.165], [y_aud_mid, y_aud_mid], color="black", lw=1.0, zorder=3)
    ax.plot([mx_ext1 + 0.10, ext_x], [y_aud_mid, y_aud_mid], color="black", lw=1.0, zorder=3)
    draw_ball_socket(ax, mx_ext1, y_aud_mid, provided_side="right")
    ax.text(mx_ext1, y_aud_mid + 0.28, "WASAPI", ha="center", va="bottom", fontsize=10.0)

    # 9. STT Translation Client -> Gemini Live API (WSS)
    y_low_bus = 0.72
    draw_port(ax, stt_x + cw / 2, stt_y)
    draw_port(ax, b_x, y_low_bus)
    draw_port(ax, ext_x, gemini_y + ch / 2)
    mx_ext2 = (b_x + ext_x) / 2 - 0.12
    my_ext2 = 1.12
    ax.plot([stt_x + cw / 2, stt_x + cw / 2, b_x], [stt_y, y_low_bus, y_low_bus], color="black", lw=1.0, zorder=3)
    ax.plot([b_x, mx_ext2, mx_ext2], [y_low_bus, y_low_bus, my_ext2 - 0.165], color="black", lw=1.0, zorder=3)
    ax.plot([mx_ext2, mx_ext2, ext_x], [my_ext2 + 0.10, gemini_y + ch / 2, gemini_y + ch / 2], color="black", lw=1.0, zorder=3)
    draw_ball_socket(ax, mx_ext2, my_ext2, provided_side="up")
    ax.text(mx_ext2 + 0.22, my_ext2 - 0.04, "WSS", ha="left", va="center", fontsize=10.0)

    save_diagram(fig, "component", "Диаграмма компонентов.pdf")


# ==============================================================================
# 3. DEPLOYMENT DIAGRAM (straight vertical «manifest», generous protocol gaps!)
# ==============================================================================
def build_deployment_diagram():
    fig, ax = plt.subplots(figsize=(13.0, 7.6))
    ax.set_xlim(0, 15.8)
    ax.set_ylim(0, 9.2)
    ax.set_aspect("equal")
    ax.axis("off")

    # 1. Main 3D Device: Windows 11 Workstation (x64)
    draw_3d_node(
        ax, 0.35, 0.55, 11.10, 7.80, d=0.26,
        title_lines=["Windows 11 Workstation (x64)"],
        stereotype="device"
    )

    # Execution Environment 1 (left): elor-engine.exe
    ee1_x, ee1_y, ee1_w, ee1_h = 0.65, 0.90, 6.85, 6.50
    ax.add_patch(Rectangle((ee1_x, ee1_y), ee1_w, ee1_h, facecolor="white", edgecolor="black", lw=1.0, zorder=2))
    ax.text(ee1_x + ee1_w / 2, ee1_y + ee1_h - 0.24, "«executionEnvironment»", ha="center", va="center", fontsize=9.8, zorder=4)
    ax.text(ee1_x + ee1_w / 2, ee1_y + ee1_h - 0.52, "elor-engine.exe (C++23 / ONNX Runtime)", ha="center", va="center", fontsize=11.0, fontweight="bold", zorder=4)

    # Artifact inside EE1
    art_x, art_y, art_w, art_h = 0.90, 3.60, 6.35, 2.95
    ax.add_patch(Rectangle((art_x, art_y), art_w, art_h, facecolor="white", edgecolor="black", lw=0.95, zorder=2))
    ax.text(art_x + art_w / 2, art_y + art_h - 0.25, "«artifact» elor-engine.exe", ha="center", va="center", fontsize=10.5, fontweight="bold", zorder=4)
    ax.plot([art_x, art_x + art_w], [art_y + art_h - 0.48, art_y + art_h - 0.48], color="black", lw=0.85, zorder=3)

    # Folder inside Artifact
    fld_x, fld_y, fld_w, fld_h = 1.12, 3.82, 5.91, 2.02
    ax.add_patch(Rectangle((fld_x, fld_y), fld_w, fld_h, facecolor="white", edgecolor="black", lw=0.95, zorder=2))
    ax.text(fld_x + 0.14, fld_y + fld_h - 0.24, "«folder» modules", ha="left", va="center", fontsize=10.0, fontweight="bold", zorder=4)
    ax.plot([fld_x, fld_x + fld_w], [fld_y + fld_h - 0.44, fld_y + fld_h - 0.44], color="black", lw=0.85, zorder=3)

    # Align file centers & component centers EXACTLY for razor-straight vertical «manifest» arrows!
    cx1, cx2 = 2.40, 5.75
    fw, fh = 2.25, 1.05
    f1_x, f1_y = cx1 - fw / 2, 4.08
    f2_x, f2_y = cx2 - fw / 2, 4.08
    ax.add_patch(Rectangle((f1_x, f1_y), fw, fh, facecolor="white", edgecolor="black", lw=0.95, zorder=3))
    ax.text(cx1, f1_y + fh * 0.67, "«file»", ha="center", va="center", fontsize=9.8, zorder=4)
    ax.text(cx1, f1_y + fh * 0.34, "elor_session.lib", ha="center", va="center", fontsize=10.6, fontweight="bold", zorder=4)

    ax.add_patch(Rectangle((f2_x, f2_y), fw, fh, facecolor="white", edgecolor="black", lw=0.95, zorder=3))
    ax.text(cx2, f2_y + fh * 0.67, "«file»", ha="center", va="center", fontsize=9.8, zorder=4)
    ax.text(cx2, f2_y + fh * 0.34, "elor_vad.lib", ha="center", va="center", fontsize=10.6, fontweight="bold", zorder=4)

    # Components below artifact (generous 1.05 gap for IVadTurn!)
    cw, ch = 2.30, 1.02
    c1_x, c1_y = cx1 - cw / 2, 1.25
    c2_x, c2_y = cx2 - cw / 2, 1.25
    draw_component_box(ax, c1_x, c1_y, cw, ch, "Session Engine")
    draw_component_box(ax, c2_x, c2_y, cw, ch, "VAD & Turn")

    # Perfectly vertical «manifest» dashed arrows
    draw_polyline(ax, [(cx1, f1_y), (cx1, c1_y + ch)], ls="--", arrow="open")
    ax.text(cx1 + 0.14, 3.00, "«manifest»", ha="left", va="center", fontsize=9.8)

    draw_polyline(ax, [(cx2, f2_y), (cx2, c2_y + ch)], ls="--", arrow="open")
    ax.text(cx2 + 0.14, 3.00, "«manifest»", ha="left", va="center", fontsize=9.8)

    # Ball-and-socket connector IVadTurn between Session Engine and VAD & Turn
    yc = c1_y + ch / 2
    mxc = (c1_x + cw + c2_x) / 2
    draw_port(ax, c1_x + cw, yc)
    draw_port(ax, c2_x, yc)
    ax.plot([c1_x + cw, mxc - 0.165], [yc, yc], color="black", lw=1.0, zorder=3)
    ax.plot([mxc + 0.10, c2_x], [yc, yc], color="black", lw=1.0, zorder=3)
    draw_ball_socket(ax, mxc, yc, provided_side="right")
    ax.text(mxc, yc + 0.28, "IVadTurn", ha="center", va="bottom", fontsize=9.8)

    # Execution Environment 2 (right inside Windows 11) with wide IPC gap!
    ee2_x, ee2_y, ee2_w, ee2_h = 8.95, 3.55, 2.25, 2.55
    ax.add_patch(Rectangle((ee2_x, ee2_y), ee2_w, ee2_h, facecolor="white", edgecolor="black", lw=1.0, zorder=2))
    ax.text(ee2_x + ee2_w / 2, ee2_y + ee2_h - 0.24, "«executionEnvironment»", ha="center", va="center", fontsize=9.2, zorder=4)
    ax.text(ee2_x + ee2_w / 2, ee2_y + ee2_h - 0.56, "UI Process", ha="center", va="center", fontsize=10.8, fontweight="bold", zorder=4)
    ax.text(ee2_x + ee2_w / 2, ee2_y + ee2_h - 0.84, "Qt 6.8 / DWM", ha="center", va="center", fontsize=9.8, zorder=4)

    a2_x, a2_y, a2_w, a2_h = ee2_x + 0.18, ee2_y + 0.28, ee2_w - 0.36, 1.05
    ax.add_patch(Rectangle((a2_x, a2_y), a2_w, a2_h, facecolor="white", edgecolor="black", lw=0.95, zorder=3))
    ax.text(a2_x + a2_w / 2, a2_y + a2_h * 0.66, "«artifact»", ha="center", va="center", fontsize=9.6, zorder=4)
    ax.text(a2_x + a2_w / 2, a2_y + a2_h * 0.32, "elor-app.exe", ha="center", va="center", fontsize=10.6, fontweight="bold", zorder=4)

    # IPC communication path between EE1 and EE2
    y_ipc = 4.75
    ax.plot([ee1_x + ee1_w, ee2_x], [y_ipc, y_ipc], color="black", lw=1.0, zorder=3)
    ax.text((ee1_x + ee1_w + ee2_x) / 2, y_ipc + 0.14, "WS JSON-RPC", ha="center", va="bottom", fontsize=9.4)
    ax.text((ee1_x + ee1_w + ee2_x) / 2, y_ipc - 0.14, "127.0.0.1", ha="center", va="top", fontsize=9.4)

    # Storage Cylinder below EE2
    cyl_x, cyl_y, cyl_w, cyl_h = 9.05, 1.35, 2.05, 1.35
    draw_cylinder(ax, cyl_x, cyl_y, cyl_w, cyl_h, ["DPAPI / Disk", "ONNX, MD/TXT"])
    ax.plot([ee2_x + ee2_w / 2, cyl_x + cyl_w / 2], [ee2_y, cyl_y + cyl_h], color="black", lw=1.0, zorder=3)
    ax.plot([ee1_x + ee1_w, cyl_x], [2.05, 2.05], color="black", lw=1.0, zorder=3)
    ax.text((ee1_x + ee1_w + cyl_x) / 2, 2.18, "File I/O", ha="center", va="bottom", fontsize=9.4)

    # External 3D Devices (generous 1.25 gap for WSS / TLS & WebRTC!)
    dev2_x, dev2_y, dev2_w, dev2_h = 12.95, 5.20, 2.40, 1.95
    draw_3d_node(
        ax, dev2_x, dev2_y, dev2_w, dev2_h, d=0.22,
        title_lines=["Google Cloud", "Gemini Live API"],
        stereotype="device"
    )

    dev3_x, dev3_y, dev3_w, dev3_h = 12.95, 1.45, 2.40, 1.95
    draw_3d_node(
        ax, dev3_x, dev3_y, dev3_w, dev3_h, d=0.22,
        title_lines=["Сервер ВКС", "Zoom / Teams / Meet"],
        stereotype="device"
    )

    ws_right = 0.35 + 11.10 + 0.26
    y_c1 = dev2_y + dev2_h / 2
    ax.plot([ws_right, dev2_x], [y_c1, y_c1], color="black", lw=1.0, zorder=3)
    ax.text((ws_right + dev2_x) / 2, y_c1 + 0.14, "WSS / TLS", ha="center", va="bottom", fontsize=10.0)

    y_c2 = dev3_y + dev3_h / 2
    ax.plot([ws_right, dev3_x], [y_c2, y_c2], color="black", lw=1.0, zorder=3)
    ax.text((ws_right + dev3_x) / 2, y_c2 + 0.14, "WebRTC", ha="center", va="bottom", fontsize=10.0)

    save_diagram(fig, "deployment", "Диаграмма развёртывания.pdf")


if __name__ == "__main__":
    build_class_diagram()
    build_component_diagram()
    build_deployment_diagram()
