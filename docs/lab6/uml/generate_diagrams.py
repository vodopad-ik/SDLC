# -*- coding: utf-8 -*-
"""
Generates three distinct, pure-vector UML 2.5 static diagrams (PDF + PNG)
for Lab 6 ("Моделирование статической структуры системы на языке UML")
for the Elor C++23 / Qt 6.8 synchronous call translation system.

Visual identity:
- Clean sans-serif typography (Segoe UI / DejaVu Sans) with UML 2.5 outer diagram frames
- Subtle light-gray header bands (#EFF2F6) for visual clarity & monochrome print compatibility
- Top-Down 3-tier Class Diagram (CD-01) with two interfaces + enum + composition
- Vertical Two-Subsystem Component Diagram (CMP-01: elor-app over elor-engine)
- Horizontal 3-Node Deployment Topology (DEP-01: ВКС -> Windows 11 PC -> Google Cloud)
"""
import os
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Circle, Arc, Ellipse
import pypdfium2 as pdfium

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["pdf.fonttype"] = 42
plt.rcParams["ps.fonttype"] = 42
plt.rcParams["mathtext.default"] = "regular"

SDLC_UML_DIR = r"C:\Users\user\SDLC\docs\lab6\uml"
LAB6_DIAG_DIR = r"C:\Users\user\OneDrive\Documentos\ЖРЦПО\lab6\Диаграммы_Лаба_6"
CHECK_DIR = r"C:\Users\user\.gemini\antigravity\brain\92d0f07c-18dd-440c-a8de-e04ba46debf9\scratch\lab6_diag_v2"

for d in (SDLC_UML_DIR, LAB6_DIAG_DIR, CHECK_DIR):
    os.makedirs(d, exist_ok=True)

HDR_BG = "#EFF2F6"
SUB_BG = "#F8FAFC"


# ==============================================================================
# SHARED UML 2.5 PRIMITIVES
# ==============================================================================
def draw_uml_frame(ax, x, y, w, h, kind, title):
    """Draw a standard UML 2.5 diagram frame with pentagon header tag in top-left."""
    ax.add_patch(Rectangle((x, y), w, h, facecolor="white", edgecolor="#222222", lw=1.1, zorder=0))
    tag_text = f"  {kind}  {title}  "
    tag_w = min(w - 0.5, max(4.2, len(tag_text) * 0.125 + 0.4))
    tag_h = 0.44
    pts = [
        (x, y + h),
        (x + tag_w, y + h),
        (x + tag_w, y + h - tag_h + 0.15),
        (x + tag_w - 0.16, y + h - tag_h),
        (x, y + h - tag_h),
    ]
    ax.add_patch(Polygon(pts, closed=True, facecolor=HDR_BG, edgecolor="#222222", lw=1.0, zorder=2))
    ax.text(x + 0.14, y + h - tag_h / 2, kind, ha="left", va="center", fontsize=9.2, fontweight="bold", zorder=3)
    kind_off = 0.14 + len(kind) * 0.14 + 0.14
    ax.text(x + kind_off, y + h - tag_h / 2, title, ha="left", va="center", fontsize=9.0, zorder=3)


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
        ax.plot(xs[:-1] + [bx], ys[:-1] + [by], color="#111111", lw=lw, ls=ls, zorder=3)
        tri = Polygon(
            [
                (x1, y1),
                (bx + head_w * px, by + head_w * py),
                (bx - head_w * px, by - head_w * py),
            ],
            closed=True, facecolor="white", edgecolor="#111111", lw=lw, zorder=5
        )
        ax.add_patch(tri)
    elif arrow == "open":
        ax.plot(xs, ys, color="#111111", lw=lw, ls=ls, zorder=3)
        ax.plot(
            [x1 - head_len * ux + head_w * px, x1, x1 - head_len * ux - head_w * px],
            [y1 - head_len * uy + head_w * py, y1, y1 - head_len * uy - head_w * py],
            color="#111111", lw=lw, zorder=5
        )
    else:
        ax.plot(xs, ys, color="#111111", lw=lw, ls=ls, zorder=3)


def draw_filled_diamond(ax, x, y, direction="down", size=0.14, lw=1.0):
    if direction == "down":
        pts = [(x, y), (x + size * 0.62, y - size), (x, y - 2 * size), (x - size * 0.62, y - size)]
    elif direction == "up":
        pts = [(x, y), (x + size * 0.62, y + size), (x, y + 2 * size), (x - size * 0.62, y + size)]
    elif direction == "right":
        pts = [(x, y), (x + size, y + size * 0.62), (x + 2 * size, y), (x + size, y - size * 0.62)]
    else:
        pts = [(x, y), (x - size, y + size * 0.62), (x - 2 * size, y), (x - size, y - size * 0.62)]
    ax.add_patch(Polygon(pts, closed=True, facecolor="#111111", edgecolor="#111111", lw=lw, zorder=5))


def draw_class_box(ax, x, y, w, name, attrs, ops, stereotype=None, header_bg=HDR_BG):
    lh = 0.255
    pad_y = 0.12
    header_h = (0.58 if stereotype else 0.42)
    attr_h = max(0.20, len(attrs) * lh + 2 * pad_y) if attrs else 0.14
    op_h = max(0.20, len(ops) * lh + 2 * pad_y) if ops else 0.14
    total_h = header_h + attr_h + op_h
    y_bot = y - total_h

    ax.add_patch(Rectangle((x, y_bot), w, total_h, facecolor="white", edgecolor="#111111", lw=1.0, zorder=2))
    ax.add_patch(Rectangle((x, y - header_h), w, header_h, facecolor=header_bg, edgecolor="none", zorder=2))
    ax.add_patch(Rectangle((x, y_bot), w, total_h, facecolor="none", edgecolor="#111111", lw=1.0, zorder=4))

    y_div1 = y - header_h
    y_div2 = y_div1 - attr_h
    ax.plot([x, x + w], [y_div1, y_div1], color="#111111", lw=0.9, zorder=4)
    if ops is not None:
        ax.plot([x, x + w], [y_div2, y_div2], color="#111111", lw=0.85, zorder=4)

    if stereotype:
        ax.text(x + w / 2, y - 0.18, f"«{stereotype}»", ha="center", va="center", fontsize=8.4, zorder=5)
        ax.text(x + w / 2, y - 0.41, name, ha="center", va="center", fontsize=9.8, fontweight="bold", zorder=5)
    else:
        ax.text(x + w / 2, y - header_h / 2, name, ha="center", va="center", fontsize=9.8, fontweight="bold", zorder=5)

    cy = y_div1 - pad_y - lh * 0.45
    for line in attrs:
        ax.text(x + 0.11, cy, line, ha="left", va="center", fontsize=8.2, zorder=5)
        cy -= lh

    if ops:
        cy = y_div2 - pad_y - lh * 0.45
        for line in ops:
            ax.text(x + 0.11, cy, line, ha="left", va="center", fontsize=8.2, zorder=5)
            cy -= lh

    return {
        "x": x, "y_top": y, "y_bot": y_bot, "w": w, "h": total_h,
        "cx": x + w / 2, "cy": y_bot + total_h / 2
    }


def draw_component_icon(ax, x_right, y_top, scale=0.95):
    w = 0.24 * scale
    h = 0.30 * scale
    rx = x_right - 0.13 * scale - w
    ry = y_top - 0.11 * scale - h
    ax.add_patch(Rectangle((rx, ry), w, h, facecolor="white", edgecolor="#111111", lw=0.85, zorder=5))
    tw = 0.13 * scale
    th = 0.075 * scale
    ax.add_patch(Rectangle((rx - tw / 2, ry + h * 0.62), tw, th, facecolor="white", edgecolor="#111111", lw=0.85, zorder=6))
    ax.add_patch(Rectangle((rx - tw / 2, ry + h * 0.22), tw, th, facecolor="white", edgecolor="#111111", lw=0.85, zorder=6))


def draw_port(ax, x, y, size=0.11):
    ax.add_patch(Rectangle((x - size / 2, y - size / 2), size, size, facecolor="white", edgecolor="#111111", lw=0.9, zorder=7))


def draw_ball_socket(ax, x, y, provided_side="right", r_ball=0.095, r_sock=0.16, lw=1.0):
    ax.add_patch(Circle((x, y), r_ball, facecolor="white", edgecolor="#111111", lw=lw, zorder=6))
    if provided_side == "right":
        theta1, theta2 = 90, 270
    elif provided_side == "left":
        theta1, theta2 = -90, 90
    elif provided_side == "down":
        theta1, theta2 = 0, 180
    else:
        theta1, theta2 = 180, 360
    ax.add_patch(Arc((x, y), 2 * r_sock, 2 * r_sock, angle=0, theta1=theta1, theta2=theta2, color="#111111", lw=lw, zorder=6))


def draw_component_box(ax, x, y_bot, w, h, title, subtitle=None, stereotype="component", bg="white"):
    ax.add_patch(Rectangle((x, y_bot), w, h, facecolor=bg, edgecolor="#111111", lw=1.0, zorder=2))
    draw_component_icon(ax, x + w, y_bot + h, scale=0.9)
    if subtitle:
        ax.text(x + w / 2 - 0.08, y_bot + h * 0.74, f"«{stereotype}»", ha="center", va="center", fontsize=8.0, zorder=4)
        ax.text(x + w / 2 - 0.08, y_bot + h * 0.47, title, ha="center", va="center", fontsize=9.3, fontweight="bold", zorder=4)
        ax.text(x + w / 2 - 0.08, y_bot + h * 0.20, subtitle, ha="center", va="center", fontsize=7.6, color="#333333", zorder=4)
    else:
        ax.text(x + w / 2 - 0.08, y_bot + h * 0.66, f"«{stereotype}»", ha="center", va="center", fontsize=8.2, zorder=4)
        ax.text(x + w / 2 - 0.08, y_bot + h * 0.34, title, ha="center", va="center", fontsize=9.4, fontweight="bold", zorder=4)


def draw_3d_node(ax, x, y_bot, w, h, d=0.22, title_lines=None, stereotype="device", front_bg="white"):
    top_pts = [(x, y_bot + h), (x + d, y_bot + h + d), (x + w + d, y_bot + h + d), (x + w, y_bot + h)]
    ax.add_patch(Polygon(top_pts, closed=True, facecolor=HDR_BG, edgecolor="#111111", lw=1.0, zorder=1))
    right_pts = [(x + w, y_bot), (x + w + d, y_bot + d), (x + w + d, y_bot + h + d), (x + w, y_bot + h)]
    ax.add_patch(Polygon(right_pts, closed=True, facecolor="#E4E8EE", edgecolor="#111111", lw=1.0, zorder=1))
    ax.add_patch(Rectangle((x, y_bot), w, h, facecolor=front_bg, edgecolor="#111111", lw=1.0, zorder=2))
    if title_lines:
        ty = y_bot + h - 0.23
        if stereotype:
            ax.text(x + w / 2, ty, f"«{stereotype}»", ha="center", va="center", fontsize=8.4, zorder=4)
            ty -= 0.27
        for idx, line in enumerate(title_lines):
            weight = "bold" if idx == 0 else "normal"
            fsize = 9.6 if idx == 0 else 8.4
            ax.text(x + w / 2, ty, line, ha="center", va="center", fontsize=fsize, fontweight=weight, zorder=4)
            ty -= 0.27


def draw_cylinder(ax, x, y_bot, w, h, label_lines):
    eh = 0.20
    ax.add_patch(Ellipse((x + w / 2, y_bot + eh / 2), w, eh, facecolor=HDR_BG, edgecolor="#111111", lw=1.0, zorder=2))
    ax.add_patch(Rectangle((x, y_bot + eh / 2), w, h - eh, facecolor=HDR_BG, edgecolor="none", zorder=2))
    ax.plot([x, x], [y_bot + eh / 2, y_bot + h - eh / 2], color="#111111", lw=1.0, zorder=3)
    ax.plot([x + w, x + w], [y_bot + eh / 2, y_bot + h - eh / 2], color="#111111", lw=1.0, zorder=3)
    ax.add_patch(Ellipse((x + w / 2, y_bot + h - eh / 2), w, eh, facecolor="white", edgecolor="#111111", lw=1.0, zorder=3))
    cy = y_bot + h * 0.56 if len(label_lines) > 1 else y_bot + h * 0.46
    for idx, line in enumerate(label_lines):
        ax.text(x + w / 2, cy, line, ha="center", va="center", fontsize=8.4 if idx == 0 else 7.8,
                fontweight="bold" if idx == 0 else "normal", zorder=4)
        cy -= 0.24


def save_diagram(fig, base_name, ru_pdf_name):
    pdf_git = os.path.join(SDLC_UML_DIR, f"{base_name}.pdf")
    png_git = os.path.join(SDLC_UML_DIR, f"{base_name}.png")
    pdf_lab6 = os.path.join(LAB6_DIAG_DIR, ru_pdf_name)

    fig.savefig(pdf_git, format="pdf", bbox_inches="tight", pad_inches=0.14)
    fig.savefig(pdf_lab6, format="pdf", bbox_inches="tight", pad_inches=0.14)
    fig.savefig(png_git, format="png", dpi=240, bbox_inches="tight", pad_inches=0.14)
    plt.close(fig)

    pdoc = pdfium.PdfDocument(pdf_lab6)
    pdoc[0].render(scale=1.5).to_pil().save(os.path.join(CHECK_DIR, f"{base_name}.png"))
    sz = os.path.getsize(pdf_lab6)
    print(f"OK {base_name}: saved {ru_pdf_name} ({sz} bytes, pages={len(pdoc)})")


# ==============================================================================
# 1. CLASS DIAGRAM (CD-01): Top-Down 3-Tier Layered Layout (Unique Silhouette!)
# ==============================================================================
def build_class_diagram():
    fig, ax = plt.subplots(figsize=(13.6, 8.2))
    ax.set_xlim(0, 16.6)
    ax.set_ylim(0, 10.0)
    ax.set_aspect("equal")
    ax.axis("off")

    draw_uml_frame(ax, 0.15, 0.15, 16.30, 9.70, "class", "CD-01 Статическая структура тракта перевода Elor")

    # --- TIER 1 (TOP): UI Controller -> Coordinator --«create»--> CallSession ---
    b_ui = draw_class_box(
        ax, 0.55, 9.05, 4.15,
        name="OverlayWindow",
        attrs=[
            "− targetPid : UInt32 [0..1]",
            "− clickThrough : Boolean",
            "− activeSession : CallSession [0..1]",
        ],
        ops=[
            "+ selectProcess(pid : UInt32 [0..1]) : void",
            "+ toggleOverlayMode() : void",
            "+ startSession() : void",
        ]
    )

    b_coord = draw_class_box(
        ax, 5.75, 9.05, 4.75,
        name="TranslationCoordinator",
        attrs=[
            "− audio : IAudioSource",
            "− vad : SileroVadDetector",
            "− stt : ISttProvider",
        ],
        ops=[
            "+ beginSession(pid : UInt32 [0..1],",
            "   langPair : String) : CallSession",
            "+ stopSession() : void",
        ]
    )

    b_sess = draw_class_box(
        ax, 11.75, 9.05, 4.30,
        name="CallSession",
        attrs=[
            "− sessionId : String",
            "− targetPid : UInt32 [0..1]",
            "− avgLatencyMs : UInt32 [0..1]",
        ],
        ops=[
            "+ addSegment(seg : TurnSegment) : void",
            "+ exportTranscript(fmt : String) : Boolean",
        ]
    )

    # --- TIER 2 (MIDDLE): IAudioSource | SileroVadDetector | ISttProvider | TurnSegment ---
    b_iaudio = draw_class_box(
        ax, 0.55, 5.55, 3.65,
        name="IAudioSource",
        stereotype="interface",
        attrs=[],
        ops=[
            "+ open(pid : UInt32 [0..1]) : Boolean",
            "+ pullFrame() : AudioChunk [0..1]",
            "+ close() : void",
        ]
    )

    b_vad = draw_class_box(
        ax, 4.60, 5.55, 3.65,
        name="SileroVadDetector",
        attrs=[
            "− threshold : Float",
            "− pauseCommitMs : UInt32",
        ],
        ops=[
            "+ inferProb(f : AudioChunk) : Float",
            "− isTurnEnded(ms : UInt32) : Boolean",
        ]
    )

    b_istt = draw_class_box(
        ax, 8.65, 5.55, 3.55,
        name="ISttProvider",
        stereotype="interface",
        attrs=[],
        ops=[
            "+ connect(lang : String) : Boolean",
            "+ stream(f : AudioChunk) : void",
            "+ reconnect(n : UInt8) : Boolean",
        ]
    )

    b_turn = draw_class_box(
        ax, 12.60, 5.55, 3.45,
        name="TurnSegment",
        attrs=[
            "− turnId : String",
            "− role : SpeakerRole",
            "− endMs : Int64 [0..1]",
            "− finalText : String",
            "− isFinal : Boolean",
        ],
        ops=[]
    )

    # --- TIER 3 (BOTTOM): WasapiLoopbackSource | AudioChunk | GeminiLiveClient | «enum» SpeakerRole ---
    b_wasapi = draw_class_box(
        ax, 0.55, 2.55, 3.65,
        name="WasapiLoopbackSource",
        attrs=[
            "− ringBuffer : SpscRingBuffer",
            "− sampleRate : UInt32",
        ],
        ops=[
            "+ open(pid : UInt32 [0..1]) : Boolean",
            "+ pullFrame() : AudioChunk [0..1]",
            "+ close() : void",
        ]
    )

    b_chunk = draw_class_box(
        ax, 4.60, 2.55, 3.65,
        name="AudioChunk",
        attrs=[
            "− timestampMs : Int64",
            "− sampleRate : UInt32",
            "− role : SpeakerRole",
            "− pcm512 : Int16 [*]",
            "− rmsDb : Float",
        ],
        ops=[]
    )

    b_gemini = draw_class_box(
        ax, 8.65, 2.55, 3.55,
        name="GeminiLiveClient",
        attrs=[
            "− endpointUrl : String",
            "− wsConnected : Boolean",
        ],
        ops=[
            "+ connect(lang : String) : Boolean",
            "+ stream(f : AudioChunk) : void",
            "+ reconnect(n : UInt8) : Boolean",
        ]
    )

    b_enum = draw_class_box(
        ax, 12.60, 2.35, 3.45,
        name="SpeakerRole",
        stereotype="enumeration",
        attrs=[
            "Interlocutor",
            "Me",
        ],
        ops=None
    )

    # === ZERO-CROSSING ORTHOGONAL RELATIONS ===
    # 1. OverlayWindow --> TranslationCoordinator
    draw_polyline(ax, [(b_ui["x"] + b_ui["w"], b_ui["cy"]), (b_coord["x"], b_ui["cy"])], arrow="open")

    # 2. TranslationCoordinator ..> CallSession («create»)
    draw_polyline(ax, [(b_coord["x"] + b_coord["w"], b_coord["cy"]), (b_sess["x"], b_coord["cy"])], ls="--", arrow="open")
    ax.text((b_coord["x"] + b_coord["w"] + b_sess["x"]) / 2, b_coord["cy"] + 0.18, "«create»", ha="center", va="bottom", fontsize=8.4)

    # 3. TranslationCoordinator --> IAudioSource / SileroVadDetector / ISttProvider (ZERO crossings!)
    draw_polyline(ax, [(b_coord["x"] + 0.55, b_coord["y_bot"]), (b_coord["x"] + 0.55, 6.20), (b_iaudio["cx"], 6.20), (b_iaudio["cx"], b_iaudio["y_top"])], arrow="open")
    draw_polyline(ax, [(b_vad["cx"], b_coord["y_bot"]), (b_vad["cx"], b_vad["y_top"])], arrow="open")
    draw_polyline(ax, [(b_coord["x"] + b_coord["w"] - 0.85, b_coord["y_bot"]), (b_coord["x"] + b_coord["w"] - 0.85, 6.20), (b_istt["cx"], 6.20), (b_istt["cx"], b_istt["y_top"])], arrow="open")

    # 4. CallSession 1 ◆── 0..* TurnSegment (composition straight down!)
    cx_ct = b_turn["cx"]
    draw_filled_diamond(ax, cx_ct, b_sess["y_bot"], direction="down", size=0.13)
    ax.plot([cx_ct, cx_ct], [b_sess["y_bot"] - 0.26, b_turn["y_top"]], color="#111111", lw=1.0, zorder=3)
    ax.text(cx_ct + 0.16, b_sess["y_bot"] - 0.22, "1", ha="left", va="center", fontsize=8.8)
    ax.text(cx_ct + 0.16, b_turn["y_top"] + 0.20, "0..*", ha="left", va="center", fontsize=8.8)

    # 5. WasapiLoopbackSource ..|> IAudioSource (realization straight up)
    draw_polyline(ax, [(b_wasapi["cx"], b_wasapi["y_top"]), (b_iaudio["cx"], b_iaudio["y_bot"])], ls="--", arrow="hollow_triangle")

    # 6. GeminiLiveClient ..|> ISttProvider (realization straight up)
    draw_polyline(ax, [(b_gemini["cx"], b_gemini["y_top"]), (b_istt["cx"], b_istt["y_bot"])], ls="--", arrow="hollow_triangle")

    # 7. SileroVadDetector ..> AudioChunk (dependency straight down)
    draw_polyline(ax, [(b_vad["cx"], b_vad["y_bot"]), (b_chunk["cx"], b_chunk["y_top"])], ls="--", arrow="open")

    # 8. IAudioSource ..> AudioChunk (clean L-elbow to left of AudioChunk top)
    draw_polyline(ax, [(b_iaudio["x"] + b_iaudio["w"] - 0.55, b_iaudio["y_bot"]),
                       (b_iaudio["x"] + b_iaudio["w"] - 0.55, 3.05),
                       (b_chunk["cx"] - 0.90, 3.05),
                       (b_chunk["cx"] - 0.90, b_chunk["y_top"])], ls="--", arrow="open")

    # 9. ISttProvider ..> AudioChunk (clean L-elbow to right of AudioChunk top)
    draw_polyline(ax, [(b_istt["x"] + 0.55, b_istt["y_bot"]),
                       (b_istt["x"] + 0.55, 3.05),
                       (b_chunk["cx"] + 0.90, 3.05),
                       (b_chunk["cx"] + 0.90, b_chunk["y_top"])], ls="--", arrow="open")

    # 10. TurnSegment ..> SpeakerRole (dependency straight down)
    draw_polyline(ax, [(b_turn["cx"], b_turn["y_bot"]), (b_enum["cx"], b_enum["y_top"])], ls="--", arrow="open")

    save_diagram(fig, "class", "Диаграмма классов.pdf")


# ==============================================================================
# 2. COMPONENT DIAGRAM (CMP-01): Two-Process Vertical Split (elor-app / elor-engine)
# ==============================================================================
def build_component_diagram():
    fig, ax = plt.subplots(figsize=(13.2, 8.6))
    ax.set_xlim(0, 15.8)
    ax.set_ylim(0, 10.4)
    ax.set_aspect("equal")
    ax.axis("off")

    draw_uml_frame(ax, 0.15, 0.15, 15.50, 10.10, "cmp", "CMP-01 Компонентная архитектура Elor (двухпроцессная модель)")

    # --- TOP SUBSYSTEM: elor-app (UI Process) ---
    u_x, u_y, u_w, u_h = 0.65, 7.20, 14.50, 2.35
    ax.add_patch(Rectangle((u_x, u_y), u_w, u_h, facecolor=SUB_BG, edgecolor="#111111", lw=1.1, zorder=1))
    ax.add_patch(Rectangle((u_x, u_y + u_h - 0.46), u_w, 0.46, facecolor=HDR_BG, edgecolor="#111111", lw=1.0, zorder=2))
    draw_component_icon(ax, u_x + u_w, u_y + u_h, scale=0.85)
    ax.text(u_x + u_w / 2, u_y + u_h - 0.23, "«subsystem» elor-app  (UI Process, Qt 6.8 / DWM)", ha="center", va="center", fontsize=9.8, fontweight="bold", zorder=4)

    # 3 horizontal components inside elor-app
    cw1, ch1 = 3.45, 1.15
    ov_x, ov_y = 1.05, 7.55
    ln_x, ln_y = 6.18, 7.55
    cf_x, cf_y = 11.30, 7.55
    draw_component_box(ax, ov_x, ov_y, cw1, ch1, "Overlay Renderer", "Never-Erase, Click-Through")
    draw_component_box(ax, ln_x, ln_y, cw1, ch1, "Launcher & Hotkeys", "PID, Mini-HUD, управление")
    draw_component_box(ax, cf_x, cf_y, cw1, ch1, "Config & DPAPI Store", "config.json, ключи API")

    # Connectors inside elor-app
    y_u = ov_y + ch1 / 2
    mx_u1 = (ov_x + cw1 + ln_x) / 2
    draw_port(ax, ov_x + cw1, y_u)
    draw_port(ax, ln_x, y_u)
    ax.plot([ov_x + cw1, mx_u1 - 0.16], [y_u, y_u], color="#111111", lw=1.0, zorder=3)
    ax.plot([mx_u1 + 0.095, ln_x], [y_u, y_u], color="#111111", lw=1.0, zorder=3)
    draw_ball_socket(ax, mx_u1, y_u, provided_side="left")  # Overlay provides IOverlayView to Launcher
    ax.text(mx_u1, y_u + 0.24, "IOverlayView", ha="center", va="bottom", fontsize=8.4)

    mx_u2 = (ln_x + cw1 + cf_x) / 2
    draw_port(ax, ln_x + cw1, y_u)
    draw_port(ax, cf_x, y_u)
    ax.plot([ln_x + cw1, mx_u2 - 0.16], [y_u, y_u], color="#111111", lw=1.0, zorder=3)
    ax.plot([mx_u2 + 0.095, cf_x], [y_u, y_u], color="#111111", lw=1.0, zorder=3)
    draw_ball_socket(ax, mx_u2, y_u, provided_side="right")
    ax.text(mx_u2, y_u + 0.24, "IConfigStore", ha="center", va="bottom", fontsize=8.4)

    # --- BOTTOM SUBSYSTEM: elor-engine (Core Process) ---
    e_x, e_y, e_w, e_h = 0.65, 2.35, 14.50, 3.85
    ax.add_patch(Rectangle((e_x, e_y), e_w, e_h, facecolor=SUB_BG, edgecolor="#111111", lw=1.1, zorder=1))
    ax.add_patch(Rectangle((e_x, e_y + e_h - 0.46), e_w, 0.46, facecolor=HDR_BG, edgecolor="#111111", lw=1.0, zorder=2))
    draw_component_icon(ax, e_x + e_w, e_y + e_h, scale=0.85)
    ax.text(e_x + e_w / 2, e_y + e_h - 0.23, "«subsystem» elor-engine  (Core Process, C++23 / ONNX Runtime)", ha="center", va="center", fontsize=9.8, fontweight="bold", zorder=4)

    # Top row inside elor-engine: Session Core (center) & Transcript Exporter (right)
    cw2, ch2 = 3.55, 1.05
    sc_x, sc_y = 6.12, 4.45
    ex_x, ex_y = 11.15, 4.45
    draw_component_box(ax, sc_x, sc_y, cw2, ch2, "Session Core", "Оркестратор, JSON-RPC")
    draw_component_box(ax, ex_x, ex_y, cw2, ch2, "Transcript Exporter", "Markdown / TXT (UTF-8 BOM)")

    # Bottom row inside elor-engine: Audio Pipeline | VAD & Turn Engine | STT Stream Client
    au_x, au_y = 1.15, 2.70
    vd_x, vd_y = 6.12, 2.70
    st_x, st_y = 11.15, 2.70
    draw_component_box(ax, au_x, au_y, cw2, ch2, "Audio Pipeline", "WASAPI Loopback + SPSC")
    draw_component_box(ax, vd_x, vd_y, cw2, ch2, "VAD & Turn Engine", "Silero VAD, пауза 550 мс")
    draw_component_box(ax, st_x, st_y, cw2, ch2, "STT Stream Client", "Потоковый перевод, бэкофф")

    # === INTER-SUBSYSTEM BRIDGE: elor-app <-> elor-engine (IControlRpc) ===
    x_ipc = ln_x + cw1 / 2
    y_ipc_mid = (u_y + e_y + e_h) / 2
    draw_port(ax, x_ipc, ln_y)
    draw_port(ax, x_ipc, u_y)
    draw_port(ax, x_ipc, e_y + e_h)
    draw_port(ax, x_ipc, sc_y + ch2)
    ax.plot([x_ipc, x_ipc], [ln_y, u_y], color="#111111", lw=1.0, zorder=3)
    ax.plot([x_ipc, x_ipc], [u_y, y_ipc_mid + 0.16], color="#111111", lw=1.0, zorder=3)
    ax.plot([x_ipc, x_ipc], [y_ipc_mid - 0.095, e_y + e_h], color="#111111", lw=1.0, zorder=3)
    ax.plot([x_ipc, x_ipc], [e_y + e_h, sc_y + ch2], color="#111111", lw=1.0, zorder=3)
    draw_ball_socket(ax, x_ipc, y_ipc_mid, provided_side="down")
    ax.text(x_ipc + 0.25, y_ipc_mid, "IControlRpc (WS JSON-RPC)", ha="left", va="center", fontsize=8.6, fontweight="bold")

    # === INTERNAL CONNECTORS INSIDE elor-engine ===
    # Session Core -> Transcript Exporter (ISessionExport)
    y_sc = sc_y + ch2 / 2
    mx_ex = (sc_x + cw2 + ex_x) / 2
    draw_port(ax, sc_x + cw2, y_sc)
    draw_port(ax, ex_x, y_sc)
    ax.plot([sc_x + cw2, mx_ex - 0.16], [y_sc, y_sc], color="#111111", lw=1.0, zorder=3)
    ax.plot([mx_ex + 0.095, ex_x], [y_sc, y_sc], color="#111111", lw=1.0, zorder=3)
    draw_ball_socket(ax, mx_ex, y_sc, provided_side="right")
    ax.text(mx_ex, y_sc + 0.24, "ISessionExport", ha="center", va="bottom", fontsize=8.2)

    # Session Core -> VAD & Turn Engine (IVadTurn)
    x_vd = vd_x + cw2 / 2
    my_vd = (sc_y + vd_y + ch2) / 2
    draw_port(ax, x_vd, sc_y)
    draw_port(ax, x_vd, vd_y + ch2)
    ax.plot([x_vd, x_vd], [sc_y, my_vd + 0.16], color="#111111", lw=1.0, zorder=3)
    ax.plot([x_vd, x_vd], [my_vd - 0.095, vd_y + ch2], color="#111111", lw=1.0, zorder=3)
    draw_ball_socket(ax, x_vd, my_vd, provided_side="down")
    ax.text(x_vd + 0.24, my_vd, "IVadTurn", ha="left", va="center", fontsize=8.4)

    # Session Core -> Audio Pipeline (IAudioSource) — clean elbow left
    x_au_top = au_x + cw2 / 2
    draw_port(ax, sc_x, y_sc)
    draw_port(ax, x_au_top, au_y + ch2)
    mx_au = 4.55
    ax.plot([sc_x, mx_au + 0.16], [y_sc, y_sc], color="#111111", lw=1.0, zorder=3)
    ax.plot([mx_au - 0.095, x_au_top, x_au_top], [y_sc, y_sc, au_y + ch2], color="#111111", lw=1.0, zorder=3)
    draw_ball_socket(ax, mx_au, y_sc, provided_side="left")
    ax.text(mx_au, y_sc + 0.24, "IAudioSource", ha="center", va="bottom", fontsize=8.4)

    # VAD & Turn Engine -> STT Stream Client (ISttStream)
    y_bot_e = vd_y + ch2 / 2
    mx_st = (vd_x + cw2 + st_x) / 2
    draw_port(ax, vd_x + cw2, y_bot_e)
    draw_port(ax, st_x, y_bot_e)
    ax.plot([vd_x + cw2, mx_st - 0.16], [y_bot_e, y_bot_e], color="#111111", lw=1.0, zorder=3)
    ax.plot([mx_st + 0.095, st_x], [y_bot_e, y_bot_e], color="#111111", lw=1.0, zorder=3)
    draw_ball_socket(ax, mx_st, y_bot_e, provided_side="right")
    ax.text(mx_st, y_bot_e + 0.24, "ISttStream", ha="center", va="bottom", fontsize=8.4)

    # STT Stream Client -> Transcript Exporter (ITranscript)
    x_st_top = st_x + cw2 / 2
    my_tr = (ex_y + st_y + ch2) / 2
    draw_port(ax, x_st_top, st_y + ch2)
    draw_port(ax, x_st_top, ex_y)
    ax.plot([x_st_top, x_st_top], [st_y + ch2, my_tr - 0.16], color="#111111", lw=1.0, zorder=3)
    ax.plot([x_st_top, x_st_top], [my_tr + 0.095, ex_y], color="#111111", lw=1.0, zorder=3)
    draw_ball_socket(ax, x_st_top, my_tr, provided_side="up")
    ax.text(x_st_top + 0.24, my_tr, "ITranscript", ha="left", va="center", fontsize=8.2)

    # === EXTERNAL COMPONENTS ALONG THE BOTTOM (Symmetric, Totally Distinct!) ===
    ew, eh = 3.85, 1.02
    ext1_x, ext_y = 1.00, 0.45
    ext2_x = 5.97
    ext3_x = 11.00
    draw_component_box(ax, ext1_x, ext_y, ew, eh, "Windows WASAPI", "Core Audio / Loopback", bg="#FFFFFF")
    draw_component_box(ax, ext2_x, ext_y, ew, eh, "ONNX & Local Disk", "silero_vad.onnx, MD/TXT", bg="#FFFFFF")
    draw_component_box(ax, ext3_x, ext_y, ew, eh, "Gemini Live API", "Облачный перевод (WSS)", bg="#FFFFFF")

    # External Port 1: Audio Pipeline -> Windows WASAPI
    x_p1 = au_x + cw2 / 2
    my_ext = (e_y + ext_y + eh) / 2
    draw_port(ax, x_p1, au_y)
    draw_port(ax, x_p1, e_y)
    draw_port(ax, x_p1, ext_y + eh)
    ax.plot([x_p1, x_p1], [au_y, e_y], color="#111111", lw=1.0, zorder=3)
    ax.plot([x_p1, x_p1], [e_y, my_ext + 0.16], color="#111111", lw=1.0, zorder=3)
    ax.plot([x_p1, x_p1], [my_ext - 0.095, ext_y + eh], color="#111111", lw=1.0, zorder=3)
    draw_ball_socket(ax, x_p1, my_ext, provided_side="down")
    ax.text(x_p1 + 0.24, my_ext, "COM / WASAPI", ha="left", va="center", fontsize=8.3)

    # External Port 2: VAD & Turn Engine -> ONNX & Local Disk
    x_p2 = vd_x + cw2 / 2
    draw_port(ax, x_p2, vd_y)
    draw_port(ax, x_p2, e_y)
    draw_port(ax, x_p2, ext_y + eh)
    ax.plot([x_p2, x_p2], [vd_y, e_y], color="#111111", lw=1.0, zorder=3)
    ax.plot([x_p2, x_p2], [e_y, my_ext + 0.16], color="#111111", lw=1.0, zorder=3)
    ax.plot([x_p2, x_p2], [my_ext - 0.095, ext_y + eh], color="#111111", lw=1.0, zorder=3)
    draw_ball_socket(ax, x_p2, my_ext, provided_side="down")
    ax.text(x_p2 + 0.24, my_ext, "File I/O", ha="left", va="center", fontsize=8.3)

    # External Port 3: STT Stream Client -> Gemini Live API
    x_p3 = st_x + cw2 / 2
    draw_port(ax, x_p3, st_y)
    draw_port(ax, x_p3, e_y)
    draw_port(ax, x_p3, ext_y + eh)
    ax.plot([x_p3, x_p3], [st_y, e_y], color="#111111", lw=1.0, zorder=3)
    ax.plot([x_p3, x_p3], [e_y, my_ext + 0.16], color="#111111", lw=1.0, zorder=3)
    ax.plot([x_p3, x_p3], [my_ext - 0.095, ext_y + eh], color="#111111", lw=1.0, zorder=3)
    draw_ball_socket(ax, x_p3, my_ext, provided_side="down")
    ax.text(x_p3 + 0.24, my_ext, "WSS / TLS", ha="left", va="center", fontsize=8.3)

    save_diagram(fig, "component", "Диаграмма компонентов.pdf")


# ==============================================================================
# 3. DEPLOYMENT DIAGRAM (DEP-01): 3-Column Horizontal Flow (ВКС -> PC -> Cloud)
# ==============================================================================
def build_deployment_diagram():
    fig, ax = plt.subplots(figsize=(14.8, 8.2))
    ax.set_xlim(0, 18.6)
    ax.set_ylim(0, 10.0)
    ax.set_aspect("equal")
    ax.axis("off")

    draw_uml_frame(ax, 0.15, 0.15, 18.30, 9.70, "dep", "DEP-01 Физическая топология развёртывания системы Elor")

    # --- LEFT 3D DEVICE: Сервер ВКС ---
    l_x, l_y, l_w, l_h = 0.50, 4.15, 2.75, 2.20
    draw_3d_node(
        ax, l_x, l_y, l_w, l_h, d=0.22,
        title_lines=["Сервер ВКС", "Zoom / Teams / Meet", "Медиапоток созвона"],
        stereotype="device"
    )

    # --- CENTER 3D DEVICE: Рабочая станция Windows 11 x64 ---
    m_x, m_y, m_w, m_h = 5.35, 0.55, 7.95, 8.55
    draw_3d_node(
        ax, m_x, m_y, m_w, m_h, d=0.25,
        title_lines=["Рабочая станция Windows 11 x64"],
        stereotype="device", front_bg=SUB_BG
    )

    # TOP Execution Environment inside PC: UI Process (Qt 6.8 / DWM)
    ui_x, ui_y, ui_w, ui_h = 5.70, 6.75, 7.25, 1.55
    ax.add_patch(Rectangle((ui_x, ui_y), ui_w, ui_h, facecolor="white", edgecolor="#111111", lw=1.0, zorder=2))
    ax.text(ui_x + ui_w / 2, ui_y + ui_h - 0.21, "«executionEnvironment»  UI Process (Qt 6.8 / DWM)", ha="center", va="center", fontsize=8.8, fontweight="bold", zorder=4)

    # Artifact elor-app.exe (left) --«manifest»--> «component» Overlay UI (right)
    a1_x, a1_y, a1_w, a1_h = 6.00, 6.95, 2.55, 0.90
    ax.add_patch(Rectangle((a1_x, a1_y), a1_w, a1_h, facecolor=HDR_BG, edgecolor="#111111", lw=0.95, zorder=3))
    ax.text(a1_x + a1_w / 2, a1_y + a1_h * 0.66, "«artifact»", ha="center", va="center", fontsize=8.2, zorder=4)
    ax.text(a1_x + a1_w / 2, a1_y + a1_h * 0.30, "elor-app.exe", ha="center", va="center", fontsize=9.2, fontweight="bold", zorder=4)

    c_ui_x, c_ui_y, c_ui_w, c_ui_h = 10.00, 6.95, 2.65, 0.90
    draw_component_box(ax, c_ui_x, c_ui_y, c_ui_w, c_ui_h, "Overlay UI")

    y_m_ui = a1_y + a1_h / 2
    draw_polyline(ax, [(a1_x + a1_w, y_m_ui), (c_ui_x, y_m_ui)], ls="--", arrow="open")
    ax.text((a1_x + a1_w + c_ui_x) / 2, y_m_ui + 0.14, "«manifest»", ha="center", va="bottom", fontsize=8.2)

    # MIDDLE Execution Environment inside PC: Core Process (C++23 / ONNX Runtime)
    ce_x, ce_y, ce_w, ce_h = 5.70, 2.25, 7.25, 3.80
    ax.add_patch(Rectangle((ce_x, ce_y), ce_w, ce_h, facecolor="white", edgecolor="#111111", lw=1.0, zorder=2))
    ax.text(ce_x + ce_w / 2, ce_y + ce_h - 0.21, "«executionEnvironment»  Core Process (C++23 / ONNX)", ha="center", va="center", fontsize=8.8, fontweight="bold", zorder=4)

    # Artifact elor-engine.exe -> «folder» libs -> elor_vad.lib & elor_stt.lib
    ea_x, ea_y, ea_w, ea_h = 6.00, 4.10, 6.65, 1.55
    ax.add_patch(Rectangle((ea_x, ea_y), ea_w, ea_h, facecolor=SUB_BG, edgecolor="#111111", lw=0.95, zorder=2))
    ax.text(ea_x + ea_w / 2, ea_y + ea_h - 0.20, "«artifact» elor-engine.exe  («folder» libs)", ha="center", va="center", fontsize=8.6, fontweight="bold", zorder=4)
    ax.plot([ea_x, ea_x + ea_w], [ea_y + ea_h - 0.40, ea_y + ea_h - 0.40], color="#111111", lw=0.8, zorder=3)

    cx1, cx2 = 7.45, 11.20
    fw, fh = 2.30, 0.86
    ax.add_patch(Rectangle((cx1 - fw / 2, 4.24), fw, fh, facecolor=HDR_BG, edgecolor="#111111", lw=0.95, zorder=3))
    ax.text(cx1, 4.24 + fh * 0.67, "«file»", ha="center", va="center", fontsize=8.0, zorder=4)
    ax.text(cx1, 4.24 + fh * 0.30, "elor_vad.lib", ha="center", va="center", fontsize=9.0, fontweight="bold", zorder=4)

    ax.add_patch(Rectangle((cx2 - fw / 2, 4.24), fw, fh, facecolor=HDR_BG, edgecolor="#111111", lw=0.95, zorder=3))
    ax.text(cx2, 4.24 + fh * 0.67, "«file»", ha="center", va="center", fontsize=8.0, zorder=4)
    ax.text(cx2, 4.24 + fh * 0.30, "elor_stt.lib", ha="center", va="center", fontsize=9.0, fontweight="bold", zorder=4)

    # Components manifested by elor_vad.lib & elor_stt.lib (wide 1.40 gap for ISttStream!)
    cw, ch = 2.35, 0.90
    draw_component_box(ax, cx1 - cw / 2, 2.48, cw, ch, "VAD & Turn")
    draw_component_box(ax, cx2 - cw / 2, 2.48, cw, ch, "STT Client")

    draw_polyline(ax, [(cx1, 4.24), (cx1, 2.48 + ch)], ls="--", arrow="open")
    ax.text(cx1 + 0.14, 3.80, "«manifest»", ha="left", va="center", fontsize=8.2)
    draw_polyline(ax, [(cx2, 4.24), (cx2, 2.48 + ch)], ls="--", arrow="open")
    ax.text(cx2 + 0.14, 3.80, "«manifest»", ha="left", va="center", fontsize=8.2)

    # Ball-and-socket ISttStream between VAD & Turn and STT Client
    yc = 2.48 + ch / 2
    mxc = (cx1 + cw / 2 + cx2 - cw / 2) / 2
    draw_port(ax, cx1 + cw / 2, yc)
    draw_port(ax, cx2 - cw / 2, yc)
    ax.plot([cx1 + cw / 2, mxc - 0.16], [yc, yc], color="#111111", lw=1.0, zorder=3)
    ax.plot([mxc + 0.095, cx2 - cw / 2], [yc, yc], color="#111111", lw=1.0, zorder=3)
    draw_ball_socket(ax, mxc, yc, provided_side="right")
    ax.text(mxc, yc + 0.24, "ISttStream", ha="center", va="bottom", fontsize=8.2)

    # IPC Vertical Link between UI Process and Core Process
    x_ipc = m_x + m_w / 2
    ax.plot([x_ipc, x_ipc], [ui_y, ce_y + ce_h], color="#111111", lw=1.1, zorder=3)
    ax.text(x_ipc + 0.16, (ui_y + ce_y + ce_h) / 2, "WS JSON-RPC (127.0.0.1)", ha="left", va="center", fontsize=8.4, fontweight="bold")

    # BOTTOM Storage Cylinders inside PC
    cyl1_x, cyl_y, cyl_w, cyl_h = 6.10, 0.78, 2.75, 1.02
    cyl2_x = 9.75
    draw_cylinder(ax, cyl1_x, cyl_y, cyl_w, cyl_h, ["DPAPI Vault", "API-ключи, config"])
    draw_cylinder(ax, cyl2_x, cyl_y, cyl_w, cyl_h, ["Локальный диск", "silero_vad.onnx, MD/TXT"])

    ax.plot([cyl1_x + cyl_w / 2, cyl1_x + cyl_w / 2], [ce_y, cyl_y + cyl_h], color="#111111", lw=1.0, zorder=3)
    ax.text(cyl1_x + cyl_w / 2 + 0.14, (ce_y + cyl_y + cyl_h) / 2, "Win32 DPAPI", ha="left", va="center", fontsize=8.0)

    ax.plot([cyl2_x + cyl_w / 2, cyl2_x + cyl_w / 2], [ce_y, cyl_y + cyl_h], color="#111111", lw=1.0, zorder=3)
    ax.text(cyl2_x + cyl_w / 2 + 0.14, (ce_y + cyl_y + cyl_h) / 2, "File I/O", ha="left", va="center", fontsize=8.0)

    # --- RIGHT 3D DEVICE: Облако Google Cloud ---
    r_x, r_y, r_w, r_h = 15.35, 4.15, 2.65, 2.20
    draw_3d_node(
        ax, r_x, r_y, r_w, r_h, d=0.22,
        title_lines=["Google Cloud", "Gemini Live API", "Потоковый перевод"],
        stereotype="device"
    )

    # Horizontal Network Links (generous 1.80+ gaps!)
    y_net = l_y + l_h / 2
    ax.plot([l_x + l_w + 0.22, m_x], [y_net, y_net], color="#111111", lw=1.1, zorder=3)
    ax.text((l_x + l_w + 0.22 + m_x) / 2, y_net + 0.16, "WebRTC / SRTP", ha="center", va="bottom", fontsize=8.4)
    ax.text((l_x + l_w + 0.22 + m_x) / 2, y_net - 0.16, "(WASAPI Loopback)", ha="center", va="top", fontsize=7.6)

    ax.plot([m_x + m_w + 0.25, r_x], [y_net, y_net], color="#111111", lw=1.1, zorder=3)
    ax.text((m_x + m_w + 0.25 + r_x) / 2, y_net + 0.16, "WSS / TLS 1.3", ha="center", va="bottom", fontsize=8.4)
    ax.text((m_x + m_w + 0.25 + r_x) / 2, y_net - 0.16, "(PCM 16 кГц)", ha="center", va="top", fontsize=7.6)

    save_diagram(fig, "deployment", "Диаграмма развёртывания.pdf")


if __name__ == "__main__":
    build_class_diagram()
    build_component_diagram()
    build_deployment_diagram()
