"""Sinh slide báo cáo cuối kỳ NT140.R13.ANTT đồng bộ format slide giữa kỳ.

Giữ nguyên ngôn ngữ thị giác của slide báo cáo giữa kỳ (nền sáng chấm nhẹ,
tiêu đề navy đậm, tên thành viên xanh dương, bảng booktabs kẻ ngang sạch,
pill trạng thái màu, timeline chấm dọc, slide chuyển mục & kết thúc navy),
đồng thời dàn trải nội dung thoáng và cỡ chữ lớn dễ đọc.

Chạy ở gốc repo:
    python report/tao_slide_cuoi_ky.py
"""

from __future__ import annotations

import csv
import tempfile
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results" / "RUN-01"
OUT_PPTX = ROOT / "report" / "Slide_Bao_Cao_Cuoi_Ky_NT140_R13.pptx"

# Bảng màu đồng bộ slide báo cáo tiến độ giữa kỳ
C_BG_COVER = RGBColor(0xF7, 0xFA, 0xFD)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_NAVY = RGBColor(0x16, 0x27, 0x42)
C_NAVY_DIV = RGBColor(0x13, 0x29, 0x4B)
C_NAVY_DIV_R = RGBColor(0x18, 0x4E, 0x82)
C_BLUE = RGBColor(0x1F, 0x88, 0xD6)
C_BLUE_TEXT = RGBColor(0x19, 0x82, 0xC4)
C_SKY_COVER = RGBColor(0x78, 0xD2, 0xF8)
C_SKY_FOOTER = RGBColor(0x39, 0xB8, 0xF0)
C_SKY_LIGHT = RGBColor(0xDF, 0xEE, 0xFA)
C_BLUE_SOFT = RGBColor(0x94, 0xB2, 0xD8)
C_TEXT = RGBColor(0x1C, 0x26, 0x35)
C_MUTED = RGBColor(0x52, 0x62, 0x77)
C_RULE = RGBColor(0xD2, 0xDC, 0xE6)

C_GREEN = RGBColor(0x1B, 0x99, 0x5E)
C_TEAL = RGBColor(0x0F, 0x8C, 0x91)
C_ORANGE = RGBColor(0xE0, 0x7A, 0x1A)
C_RED = RGBColor(0xD6, 0x36, 0x49)
C_PURPLE = RGBColor(0x6D, 0x43, 0xC4)
C_SLATE = RGBColor(0x47, 0x55, 0x69)

TINT_BLUE = RGBColor(0xF2, 0xF8, 0xFE)
TINT_GREEN = RGBColor(0xF1, 0xFB, 0xF5)
TINT_TEAL = RGBColor(0xEF, 0xFA, 0xFA)
TINT_ORANGE = RGBColor(0xFF, 0xF8, 0xEF)
TINT_RED = RGBColor(0xFF, 0xF3, 0xF4)
TINT_PURPLE = RGBColor(0xF6, 0xF3, 0xFD)
ROW_HI = RGBColor(0xEE, 0xF6, 0xFD)

FONT = "Segoe UI"
TITLE_FULL = "Nghiên cứu và xây dựng Honeypot phục vụ thu thập và phân tích hành vi tấn công"
MEMBERS_LINE = "Nguyễn Tấn Danh · Diệc Chí Tường · Nguyễn Thị Tuyết Nhi · Nguyễn Quốc Trường"
TOTAL_CONTENT = 13


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(l for l in f if not l.startswith("#")))


def set_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill: RGBColor | None, line: RGBColor | None = None, radius: bool = False, line_pt: float = 1.3):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(line_pt)
    if radius:
        try:
            sh.adjustments[0] = 0.1
        except Exception:
            pass
    return sh


def add_hline(slide, x, y, w, color: RGBColor = C_NAVY, pt: float = 1.6):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(pt / 72.0))
    sh.fill.solid()
    sh.fill.fore_color.rgb = color
    sh.line.fill.background()
    return sh


def add_pill(slide, x, y, w, h, text: str, fill: RGBColor, text_color: RGBColor = C_WHITE, size: float = 13, bold: bool = True):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    sh.line.fill.background()
    try:
        sh.adjustments[0] = 0.5
    except Exception:
        pass
    tf = sh.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.12)
    tf.margin_right = Inches(0.12)
    tf.margin_top = Inches(0.01)
    tf.margin_bottom = Inches(0.01)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = text_color
    return sh


def add_textbox(slide, x, y, w, h, lines: list[tuple[str, float, bool, RGBColor]], align=PP_ALIGN.LEFT, line_spacing: float = 1.26, space_after: float = 6):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
    for idx, (text, size, bold, color) in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        p.space_after = Pt(space_after)
        r = p.add_run()
        r.text = text
        r.font.name = FONT
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
    return tb


def add_card(slide, x, y, w, h, badge: str, badge_color: RGBColor, tint: RGBColor, bullets: list[str], font_size: float = 15, badge_w: float = 3.1, space_after: float = 7):
    add_rect(slide, x, y + 0.2, w, h - 0.2, fill=tint, line=badge_color, radius=True, line_pt=1.35)
    add_pill(slide, x + 0.22, y, badge_w, 0.42, badge, fill=badge_color, size=13.5)
    lines = [(b, font_size, False, C_TEXT) for b in bullets]
    add_textbox(slide, x + 0.24, y + 0.52, w - 0.48, h - 0.62, lines, line_spacing=1.26, space_after=space_after)


def add_callout_strip(slide, x, y, w, h, text: str, bar_color: RGBColor = C_BLUE, bg_color: RGBColor = TINT_BLUE, size: float = 15, bold_prefix: str = ""):
    add_rect(slide, x, y, w, h, fill=bg_color, radius=True)
    add_rect(slide, x, y, 0.09, h, fill=bar_color)
    tb = slide.shapes.add_textbox(Inches(x + 0.22), Inches(y + 0.08), Inches(w - 0.34), Inches(h - 0.14))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.line_spacing = 1.24
    if bold_prefix:
        r0 = p.add_run()
        r0.text = bold_prefix
        r0.font.name = FONT
        r0.font.size = Pt(size)
        r0.font.bold = True
        r0.font.color.rgb = C_NAVY
    r1 = p.add_run()
    r1.text = text
    r1.font.name = FONT
    r1.font.size = Pt(size)
    r1.font.bold = False
    r1.font.color.rgb = C_TEXT


def add_chrome(slide, title: str, page_no: int):
    set_bg(slide, C_WHITE)
    add_rect(slide, 0, 0, 13.333, 0.88, fill=C_BLUE)
    # 2 ô trắng 2 góc trên kiểu slide giữa kỳ (ĐHQG trái, UIT phải)
    add_rect(slide, 0, 0, 1.32, 0.88, fill=C_WHITE)
    add_textbox(slide, 0.04, 0.15, 1.24, 0.58, [("ĐHQG-HCM", 10.5, True, C_NAVY), ("NT140.R13", 9.5, False, C_BLUE)], align=PP_ALIGN.CENTER, line_spacing=1.08, space_after=1)
    add_rect(slide, 12.013, 0, 1.32, 0.88, fill=C_WHITE)
    add_textbox(slide, 12.05, 0.15, 1.24, 0.58, [("UIT", 14, True, C_NAVY), ("MMT&TT", 9.5, False, C_BLUE)], align=PP_ALIGN.CENTER, line_spacing=1.08, space_after=1)
    add_textbox(slide, 1.42, 0.16, 10.5, 0.56, [(title, 24.5, True, C_WHITE)], align=PP_ALIGN.CENTER, space_after=0)

    # Footer đúng format slide giữa kỳ
    add_pill(slide, 0.22, 7.04, 1.28, 0.34, "NT140", fill=C_NAVY, size=11.5)
    add_pill(slide, 2.75, 7.04, 9.25, 0.34, TITLE_FULL, fill=C_SKY_FOOTER, size=11)
    add_rect(slide, 12.1, 7.04, 1.233, 0.34, fill=C_SKY_LIGHT)
    add_textbox(slide, 12.1, 7.07, 1.233, 0.28, [(f"{page_no}/{TOTAL_CONTENT}", 11.5, True, C_NAVY)], align=PP_ALIGN.CENTER, space_after=0)


def add_section_divider(prs: Presentation, num: str, title: str):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, C_NAVY_DIV)
    add_rect(slide, 9.3, 0, 4.033, 7.5, fill=C_NAVY_DIV_R)
    nodes = [(10.15, 2.15), (10.15, 3.25), (10.15, 4.35), (11.35, 2.7), (11.35, 3.8), (12.45, 3.25)]
    for nx, ny in nodes:
        c = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(nx), Inches(ny), Inches(0.22), Inches(0.22))
        c.fill.solid()
        c.fill.fore_color.rgb = RGBColor(0x3D, 0x7A, 0xB2)
        c.line.fill.background()

    add_textbox(slide, 1.0, 2.0, 3.8, 1.55, [(num, 86, True, C_SKY_FOOTER)], space_after=0)
    add_textbox(slide, 1.0, 3.6, 8.2, 1.15, [(title, 36, True, C_WHITE)], space_after=0)
    add_textbox(slide, 1.0, 6.45, 10.5, 0.45, [(TITLE_FULL, 13.5, False, RGBColor(0xC0, 0xD8, 0xEE))], space_after=0)


def add_booktabs_table(
    slide,
    x: float,
    y: float,
    col_widths: list[float],
    headers: list[str],
    rows: list[list[str]],
    row_h: float = 0.54,
    header_h: float = 0.5,
    font_size: float = 14,
    highlight_rows: set[int] | None = None,
    pill_col: int | None = None,
    pill_colors: dict[str, RGBColor] | None = None,
):
    total_w = sum(col_widths)
    add_hline(slide, x, y, total_w, C_NAVY, 1.8)
    # Header text
    cx = x
    for w, h_text in zip(col_widths, headers):
        add_textbox(slide, cx + 0.04, y + 0.06, w - 0.08, header_h - 0.06, [(h_text, font_size, True, C_NAVY)], space_after=0)
        cx += w
    add_hline(slide, x, y + header_h, total_w, C_NAVY, 1.0)

    cy = y + header_h + 0.04
    for r_idx, row in enumerate(rows):
        if highlight_rows and r_idx in highlight_rows:
            add_rect(slide, x, cy - 0.02, total_w, row_h, fill=ROW_HI)
        cx = x
        for c_idx, (w, val) in enumerate(zip(col_widths, row)):
            if pill_col is not None and c_idx == pill_col:
                p_col = (pill_colors or {}).get(val, C_GREEN)
                pw = min(w - 0.16, max(1.35, len(val) * 0.125 + 0.45))
                add_pill(slide, cx + 0.06, cy + (row_h - 0.36) / 2, pw, 0.36, val, fill=p_col, size=12.5)
            else:
                is_bold = highlight_rows is not None and r_idx in highlight_rows and c_idx == 0
                add_textbox(slide, cx + 0.04, cy + 0.04, w - 0.08, row_h - 0.06, [(val, font_size, is_bold, C_TEXT)], line_spacing=1.18, space_after=0)
            cx += w
        cy += row_h
    add_hline(slide, x, cy + 0.02, total_w, C_NAVY, 1.8)
    return cy + 0.08


def make_charts(tmp_dir: Path) -> tuple[Path, Path]:
    o6_s = read_csv(RESULTS / "O6_sessions_by_source_protocol.csv")
    o6_l = read_csv(RESULTS / "O6_logins_by_source_protocol.csv")
    beh = read_csv(RESULTS / "behavior.csv")

    login_map = {(r["src_ip"], r["protocol"]): int(r["login_attempt_count"]) for r in o6_l}
    labels, sess_vals, login_vals = [], [], []
    for r in o6_s:
        ip_lbl = "VM-A (.10)" if r["src_ip"].endswith(".10") else "Host (.1)"
        labels.append(f"{ip_lbl}\n{r['protocol'].upper()}")
        sess_vals.append(int(r["session_count"]))
        login_vals.append(login_map.get((r["src_ip"], r["protocol"]), 0))

    fig, ax = plt.subplots(figsize=(6.2, 4.5), dpi=200)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    x = range(len(labels))
    w = 0.36
    b1 = ax.bar([i - w / 2 for i in x], sess_vals, width=w, color="#1F88D6", label="Số phiên (O6)")
    b2 = ax.bar([i + w / 2 for i in x], login_vals, width=w, color="#E07A1A", label="Lần đăng nhập (O6)")
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 0.35, str(int(h)), ha="center", va="bottom", fontsize=12, fontweight="bold", color="#162742")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, fontsize=11.5, color="#1C2635")
    ax.set_ylabel("Số lượng", fontsize=12, color="#162742")
    ax.set_title("Ma trận nguồn × dịch vụ (RUN-01, O6)", fontsize=13, fontweight="bold", color="#162742", pad=12)
    ax.set_ylim(0, max(sess_vals + login_vals) + 3.2)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.legend(frameon=False, fontsize=11)
    plt.tight_layout()
    chart1 = tmp_dir / "chart_o6.png"
    fig.savefig(chart1, dpi=200)
    plt.close(fig)

    cnt = Counter(g for r in beh for g in r["nhan"].split("+") if g)
    groups = ["B1\nKết nối", "B2\nĐN sai", "B3\nKhám phá", "B4\nTải tệp*", "B5\nBám trụ"]
    vals = [cnt["B1"], cnt["B2"], cnt["B3"], cnt["B4"], cnt["B5"]]
    colors = ["#64748B", "#E07A1A", "#1F88D6", "#94A3B8", "#D63649"]

    fig, ax = plt.subplots(figsize=(6.2, 4.5), dpi=200)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    bars = ax.bar(groups, vals, color=colors, width=0.55)
    for bar, v in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 0.25, str(v), ha="center", va="bottom", fontsize=12.5, fontweight="bold", color="#162742")
    ax.set_ylabel("Số phiên có nhãn", fontsize=12, color="#162742")
    ax.set_title("Nhóm hành vi B1–B5 trên RUN-01 (13/13 đúng)", fontsize=13, fontweight="bold", color="#162742", pad=12)
    ax.tick_params(axis="x", labelsize=11.5)
    ax.set_ylim(0, max(vals) + 2.2)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.text(0.0, -0.17, "*B4=0 ở RUN-01 (VMware); đã xác nhận B4/T1105 trên Docker (KB-04 & HH-02).",
            transform=ax.transAxes, fontsize=9.5, color="#526277", style="italic")
    plt.tight_layout()
    chart2 = tmp_dir / "chart_behavior.png"
    fig.savefig(chart2, dpi=200)
    plt.close(fig)

    return chart1, chart2


def build_deck() -> Path:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    with tempfile.TemporaryDirectory() as tmp:
        chart1, chart2 = make_charts(Path(tmp))

        # --- SLIDE 1: Trang bìa (đúng format trang 1 giữa kỳ)
        s1 = prs.slides.add_slide(prs.slide_layouts[6])
        set_bg(s1, C_BG_COVER)
        top_blk = add_rect(s1, -0.5, -0.5, 4.3, 3.7, fill=C_SKY_COVER, radius=True)
        try:
            top_blk.adjustments[0] = 0.28
        except Exception:
            pass
        bot_blk = add_rect(s1, -0.6, 5.15, 2.7, 2.9, fill=C_BLUE_SOFT, radius=True)
        try:
            bot_blk.adjustments[0] = 0.35
        except Exception:
            pass

        add_textbox(s1, 8.7, 0.48, 4.1, 0.65, [("ĐẠI HỌC QUỐC GIA TP. HỒ CHÍ MINH  |  UIT", 12, True, C_NAVY)], align=PP_ALIGN.RIGHT, space_after=0)
        add_textbox(s1, 4.2, 1.62, 8.6, 0.48, [("NT140 – An toàn mạng  |  Báo cáo cuối kỳ", 17.5, True, C_MUTED)], align=PP_ALIGN.RIGHT)
        add_textbox(s1, 3.6, 2.18, 9.2, 2.1, [("Nghiên cứu và xây dựng\nHoneypot phục vụ thu thập\nvà phân tích hành vi tấn công", 37, True, C_NAVY)], align=PP_ALIGN.RIGHT, line_spacing=1.12, space_after=0)
        add_textbox(s1, 4.2, 4.48, 8.6, 0.95, [("Nguyễn Tấn Danh · Diệc Chí Tường", 16.5, False, C_BLUE_TEXT), ("Nguyễn Thị Tuyết Nhi · Nguyễn Quốc Trường", 16.5, False, C_BLUE_TEXT)], align=PP_ALIGN.RIGHT, line_spacing=1.22, space_after=2)

        add_rect(s1, 2.45, 5.95, 10.35, 1.12, fill=C_WHITE, line=C_RULE, radius=True, line_pt=1.2)
        add_textbox(s1, 2.75, 6.06, 9.8, 0.92, [
            ("GVHD: ThS. Đỗ Thị Phương Uyên   |   Lớp NT140.R13.ANTT · 12/2026", 14.5, False, C_NAVY),
            ("Khoa Mạng máy tính và Truyền thông · Trường ĐH CNTT, ĐHQG-HCM", 14, False, C_TEXT),
        ], line_spacing=1.28, space_after=3)

        # --- SLIDE 2 (1/13): Nội dung báo cáo
        s2 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s2, "Nội dung báo cáo cuối kỳ", 1)
        # Khiên mờ trang trí bên phải giống trang 2 giữa kỳ
        shield = s2.shapes.add_shape(MSO_SHAPE.PENTAGON, Inches(9.75), Inches(2.65), Inches(2.2), Inches(2.35))
        shield.rotation = 90
        shield.fill.solid()
        shield.fill.fore_color.rgb = RGBColor(0xD8, 0xE5, 0xF3)
        shield.line.fill.background()

        toc = [
            ("1", "Nhắc lại đề tài & Kết quả giữa kỳ (12/11/2026)"),
            ("2", "Khắc phục vướng mắc & Thực nghiệm RUN-01"),
            ("3", "Phân tích hành vi, Observable & MITRE ATT&CK v20.1"),
            ("4", "Deception (O7), Tự động hóa WP-12 & Mở rộng Docker"),
            ("5", "Giới hạn, Khuyến nghị phòng vệ & Đóng góp nhóm"),
        ]
        for idx, (num, heading) in enumerate(toc):
            y = 1.55 + idx * 1.02
            c = s2.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.95), Inches(y), Inches(0.6), Inches(0.6))
            c.fill.solid()
            c.fill.fore_color.rgb = C_BLUE
            c.line.fill.background()
            tf = c.text_frame
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run()
            r.text = num
            r.font.name = FONT
            r.font.size = Pt(18)
            r.font.bold = True
            r.font.color.rgb = C_WHITE
            add_textbox(s2, 1.78, y + 0.06, 7.6, 0.52, [(heading, 20.5, True, C_NAVY)], space_after=0)

        # --- SLIDE 3: Chuyển mục 01
        add_section_divider(prs, "01", "Nhắc lại đề tài & Kết quả giữa kỳ")

        # --- SLIDE 4 (2/13): Nhắc lại bài toán & mốc giữa kỳ
        s4 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s4, "Mốc báo cáo giữa kỳ (12/11): đã đạt và nút thắt", 2)
        add_callout_strip(
            s4, 0.65, 1.15, 12.03, 0.85,
            "Dựng honeypot Cowrie 3.1.6 (SSH :2222, Telnet :2223) trong lab cô lập 2 nguồn để thu telemetry, dựng timeline phiên (Q1–Q2) và phân loại hành vi / ATT&CK có căn cứ (Q3).",
            bar_color=C_BLUE, bg_color=TINT_BLUE, size=14.5, bold_prefix="Bài toán: ",
        )
        add_card(
            s4, 0.65, 2.3, 5.85, 4.35, "Đã hoàn thành ở giữa kỳ (12/11)", C_GREEN, TINT_GREEN,
            [
                "• Chốt công cụ Cowrie 3.1.6, sơ đồ lab VMware 3 máy (VMnet1 host-only) và ghi chú nguyên lý deception.",
                "• Cài Cowrie chạy user không phải root, bật Telnet, chạy smoke test 2 nguồn (58 sự kiện, 8 phiên, khớp SHA-256 3/3).",
                "• Chốt hợp đồng dữ liệu A→B và bộ xử lý Python (`process_run`) chạy đạt trên bản sao smoke test (15 test).",
            ],
            font_size=14.5, badge_w=3.8, space_after=10,
        )
        add_card(
            s4, 6.83, 2.3, 5.85, 4.35, "4 vướng mắc còn chặn lúc giữa kỳ", C_ORANGE, TINT_ORANGE,
            [
                "• Chưa chốt biên bản kiểm cách ly BG-04 và lab chỉ nằm trên 1 máy VMware.",
                "• Chưa chạy lượt thực nghiệm chính thức RUN-01; chưa có bảng O1/O4/O6 và nhận xét thật.",
                "• Còn lỗi mở ISS-01→03 và khác biệt test LF/CRLF giữa máy Windows/Linux.",
                "• Chưa làm phân loại hành vi B1–B5, observable, ATT&CK (WP-11) và tự sinh báo cáo (WP-12).",
            ],
            font_size=14.5, badge_w=4.1, space_after=8,
        )

        # --- SLIDE 5 (3/13): Tiến độ cuối kỳ (bảng booktabs + pill giống trang 8 giữa kỳ)
        s5 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s5, "Từ giữa kỳ đến cuối kỳ: toàn bộ hạng mục đã hoàn tất", 3)
        add_booktabs_table(
            s5, 0.65, 1.25,
            [5.85, 3.55, 2.63],
            ["Hạng mục (WP)", "Kết quả thực hiện sau giữa kỳ", "Trạng thái"],
            [
                ["Cách ly lab & tái lập (BG-04, WP-09)", "Tự kiểm VMware (TV3 đọc lại) + lab Docker 0 ô lệch", "Xong"],
                ["Mở rộng kịch bản & RUN-01 (WP-04, 06)", "Thêm KB-06→09; chạy 8 KB (9 lượt), 10/10 SHA-256", "Xong"],
                ["Bộ xử lý, bảng O1–O6 & nhận xét (WP-07, 08)", "Chạy thật trên RUN-01; đóng hết ISS-01→07", "Xong"],
                ["Phân loại B1–B5, Observable, ATT&CK (WP-11)", "13/13 đúng; 41 observable; 13 mã v20.1 + 5/5 hỗn hợp", "Xong"],
                ["Bảng điểm lộ O7 & cải thiện mồi (WP-13)", "11 điểm lộ từ RUN-01 + so sánh v1 vs v2 trên Docker", "Xong"],
                ["Tự động hóa WP-12 & mở rộng KB-04", "analysis.classify, generate_report (H.9), 40/40 test", "Xong"],
            ],
            row_h=0.72, header_h=0.52, font_size=14,
            highlight_rows={1, 3, 5},
            pill_col=2,
            pill_colors={"Xong": C_GREEN},
        )
        add_textbox(s5, 0.65, 6.25, 12.0, 0.45, [("✓ Kiểm chứng cuối: 40/40 khẳng định số liệu khớp (kiem_so_bao_cao_cuoi_ky.py) · 40/40 pytest passed · 0 lỗi mở.", 14, True, C_GREEN)], space_after=0)

        # --- SLIDE 6: Chuyển mục 02
        add_section_divider(prs, "02", "Thực nghiệm RUN-01 & Kiểm chứng")

        # --- SLIDE 7 (4/13): Kịch bản mở rộng & Thiết lập RUN-01
        s7 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s7, "RUN-01: mở rộng từ 4 lên 8 kịch bản (9 lượt chạy)", 4)
        add_booktabs_table(
            s7, 0.65, 1.15,
            [1.6, 5.75, 2.55, 2.13],
            ["Mã KB", "Hành vi mô phỏng", "Nguồn · Dịch vụ", "Kỳ vọng H.6"],
            [
                ["KB-01 (×2)", "Kết nối SSH rồi ngắt, không đăng nhập", "VM-A & Host · SSH", "B1"],
                ["KB-02 / 05", "Đoán mật khẩu (5 sai → đúng) · Telnet (2 sai → đúng)", "VM-A SSH · Host Telnet", "B2 · B2+B3"],
                ["KB-03", "11 lệnh khám phá + 1 lệnh không tồn tại", "VM-A · SSH", "B3"],
                ["KB-06 (mới)", "Rải mật khẩu: 1 mật khẩu × 4 username (4 phiên)", "VM-A · SSH", "B2 (T1110.003)"],
                ["KB-07 (mới)", "Bot SSH exec không PTY, chuỗi lệnh ghép dấu ';'", "VM-A · SSH", "B3 (exec)"],
                ["KB-08 (mới)", "Ghi authorized_keys, cài cron, xóa history", "VM-A · SSH", "B5"],
                ["KB-09 (mới)", "Botnet IoT: thử credential mặc định + khám phá", "VM-A · Telnet", "B2 + B3"],
            ],
            row_h=0.58, header_h=0.46, font_size=13.5,
            highlight_rows={3, 4, 5, 6},
        )
        add_callout_strip(
            s7, 0.65, 5.88, 12.03, 0.88,
            "Nhật ký 91 dòng UTC đối chiếu 121 dòng cowrie.json: 100 khop · 26 khong_co_su_kien_rieng · 0 khong_khop. Tái lập độc lập trên lab Docker (TV3, RUN-TEST-DOCKER-01) đạt 0 ô lệch.",
            bar_color=C_GREEN, bg_color=TINT_GREEN, size=14, bold_prefix="Kiểm chứng đầy đủ: ",
        )

        # --- SLIDE 8 (5/13): Kết quả thống kê chính RUN-01 (O1-O6)
        s8 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s8, "Kết quả RUN-01: ma trận nguồn × dịch vụ và chỉ số chính", 5)
        s8.shapes.add_picture(str(chart1), Inches(0.48), Inches(1.22), width=Inches(6.35))
        add_booktabs_table(
            s8, 7.05, 1.25,
            [3.85, 1.95],
            ["Chỉ số RUN-01 (đơn vị)", "Giá trị"],
            [
                ["Sự kiện (dòng JSON hợp lệ)", "121"],
                ["Phiên (VM-A / Host · SSH / Telnet)", "13 (11/2 · 11/2)"],
                ["Lần đăng nhập (sai / đúng)", "19 (13 / 6)"],
                ["Lệnh (O3 = O1, 16 gốc lệnh)", "27"],
                ["command.failed · tệp TTY", "1 · 6"],
                ["Tệp khớp SHA-256 / manifest", "10 / 10"],
            ],
            row_h=0.52, header_h=0.46, font_size=13.5,
        )
        add_callout_strip(
            s8, 7.05, 5.1, 5.8, 1.55,
            "Tách rõ 3 đơn vị đếm (sự kiện ≠ đăng nhập ≠ phiên). KB-06 tạo 4 phiên × 1 sai; KB-07 thiếu client.size (dấu hiệu bot exec); O3 sau sửa ISS-07 có thêm cột compound_count.",
            bar_color=C_BLUE, bg_color=TINT_BLUE, size=13.5, bold_prefix="Nhận xét: ",
        )

        # --- SLIDE 9 (6/13): Diễn biến phiên mẫu O4 (timeline chấm dọc giống trang 15 giữa kỳ!)
        s9 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s9, "Timeline phiên mẫu O4 (KB-03) và kiểm chứng đa tầng", 6)
        add_textbox(s9, 0.65, 1.15, 6.5, 0.72, [
            ("Phiên 721079319abc · SSH · nguồn .10 (KB-03)", 16.5, True, C_NAVY),
            ("RUN-01 · 21 sự kiện · 16,213 s · nhịp lệnh đều 1,41–1,44 s", 13.5, False, C_MUTED),
        ], line_spacing=1.18, space_after=2)

        # Vertical timeline bar
        add_rect(s9, 2.08, 2.15, 0.04, 4.1, fill=C_SKY_LIGHT)
        events_tl = [
            ("+0.00 s", C_NAVY, "session.connect · .10 → :2222 (json:53)"),
            ("+0.42 s", C_GREEN, "login.success · labuser (json:56)"),
            ("+2.00 s", C_BLUE, "command.input · whoami, id, uname -a…"),
            ("+11.95 s", C_BLUE, "command.input · ps aux, ifconfig, ssh -V"),
            ("+14.79 s", C_RED, "command.input + failed · nt140_cmd_khong_ton_tai"),
            ("+16.21 s", C_SLATE, "log.closed (TTY) → session.closed (16213 ms)"),
        ]
        for idx, (t_str, dot_c, desc) in enumerate(events_tl):
            ty = 2.02 + idx * 0.78
            add_textbox(s9, 0.55, ty, 1.4, 0.4, [(t_str, 14, True, C_NAVY)], align=PP_ALIGN.RIGHT, space_after=0)
            dot = s9.shapes.add_shape(MSO_SHAPE.OVAL, Inches(1.98), Inches(ty + 0.06), Inches(0.24), Inches(0.24))
            dot.fill.solid()
            dot.fill.fore_color.rgb = dot_c
            dot.line.fill.background()
            add_textbox(s9, 2.35, ty, 4.75, 0.46, [(desc, 13.5, False, C_TEXT)], space_after=0)

        add_card(
            s9, 7.3, 1.25, 5.4, 2.6, "4 lớp kiểm chứng số liệu", C_TEAL, TINT_TEAL,
            [
                "• SHA-256 bắt buộc trước khi xử lý (10/10 file khớp).",
                "• Phép đếm độc lập không import `analysis/` (khớp 100%).",
                "• 40/40 khẳng định báo cáo khớp (`kiem_so_bao_cao_cuoi_ky.py`).",
            ],
            font_size=14, badge_w=3.2, space_after=6,
        )
        add_card(
            s9, 7.3, 4.12, 5.4, 2.55, "Xử lý triệt để 7 lỗi (ISS-01→07)", C_GREEN, TINT_GREEN,
            [
                "• ISS-01→03: thêm `--op-tolerance-seconds`, tách phiên dò cổng, chốt fixture LF/CRLF.",
                "• ISS-05→07: sửa O3 đếm đôi, sửa `command_supported` khoảng trắng thừa, cắt gốc lệnh ghép/pipe.",
            ],
            font_size=14, badge_w=3.8, space_after=8,
        )

        # --- SLIDE 10: Chuyển mục 03
        add_section_divider(prs, "03", "Phân tích hành vi & MITRE ATT&CK v20.1")

        # --- SLIDE 11 (7/13): Phân loại hành vi H.6 + Lượt hỗn hợp 5/5
        s11 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s11, "Phân loại hành vi B1–B5 (H.6) và Lượt hỗn hợp 5/5", 7)
        s11.shapes.add_picture(str(chart2), Inches(0.45), Inches(1.22), width=Inches(6.35))
        add_card(
            s11, 7.05, 1.22, 5.75, 2.52, "RUN-01: 13/13 phiên đúng (0 FP, 0 FN)", C_PURPLE, TINT_PURPLE,
            [
                "• Quy tắc B1–B5 không đọc `scenario_id` khi gán nhãn.",
                "• Phân biệt rải mật khẩu (`T1110.003`, KB-06) với đoán mật khẩu (`T1110.001`, KB-02) trong cửa sổ 5 phút.",
            ],
            font_size=14.5, badge_w=4.2, space_after=8,
        )
        add_card(
            s11, 7.05, 4.0, 5.75, 2.75, "Lượt hỗn hợp Docker (15/12): 5/5 đúng", C_GREEN, TINT_GREEN,
            [
                "• 5 phiên đa hành vi + ca bẫy (`HH-01` → `HH-05`): đạt **5/5 đúng**, 0 FP, 0 FN.",
                "• Vượt ca bẫy: `crontab -l` không gán nhầm B5; `pwd`/`echo` không gán nhầm B3.",
                "• Bắt đủ phiên 3 nhãn `B3+B4+B5` (`HH-02`) và bot `exec` ghép `&&` (`HH-04`).",
            ],
            font_size=14.2, badge_w=4.2, space_after=6,
        )

        # --- SLIDE 12 (8/13): Observable (H.7) & ATT&CK v20.1 (H.8)
        s12 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s12, "41 Observable (H.7) và 13 kỹ thuật MITRE ATT&CK v20.1", 8)
        add_booktabs_table(
            s12, 0.65, 1.15,
            [2.9, 6.45, 2.68],
            ["Tactic (ATT&CK v20.1)", "Kỹ thuật có căn cứ raw_ref trong RUN-01", "Phiên quan sát"],
            [
                ["Credential Access", "T1110 (cha), T1110.001 (đoán), T1110.003 (rải mật khẩu)", "KB-02, 05, 06, 09"],
                ["Discovery (6 kỹ thuật)", "T1033, T1082, T1016, T1083, T1057, T1087.001", "KB-03, 05, 07, 09"],
                ["Execution", "T1059.004 Unix Shell (27 lệnh; shell là giả lập)", "Mọi phiên có lệnh"],
                ["Persistence / PrivEsc", "T1098.004 SSH Authorized Keys · T1053.003 Cron", "KB-08"],
                ["Stealth (tách ở v19+)", "T1070.003 Clear Command History (history -c, rm)", "KB-08"],
            ],
            row_h=0.58, header_h=0.46, font_size=13.8,
            highlight_rows={4},
        )
        add_card(
            s12, 0.65, 4.92, 5.85, 1.85, "41 Observable có ngữ cảnh (H.7)", C_BLUE, TINT_BLUE,
            [
                "• 2 IP lab · 2 version SSH · 2 HASSH · 14 cặp credential · 20 mẫu lệnh · 1 SHA-256 ghi file `>>`.",
                "• Toàn bộ là dữ liệu lab → không gắn nhãn IOC độc hại.",
            ],
            font_size=13.8, badge_w=3.8, space_after=4,
        )
        add_card(
            s12, 6.83, 4.92, 5.85, 1.85, "3 mã chưa đủ căn cứ (để riêng)", C_ORANGE, TINT_ORANGE,
            [
                "• T1078 (tài khoản giả), T1595 (1 kết nối đơn lẻ), T1105 (KB-04 không chạy trong RUN-01).",
                "• Đã đối chiếu cả 16 trang kỹ thuật trực tiếp trên attack.mitre.org (v20.1).",
            ],
            font_size=13.8, badge_w=3.6, space_after=4,
        )

        # --- SLIDE 13: Chuyển mục 04
        add_section_divider(prs, "04", "Deception (O7), WP-12 & Mở rộng Docker")

        # --- SLIDE 14 (9/13): 11 điểm lộ O7 & Cải thiện mồi v1 -> v2
        s14 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s14, "11 điểm lộ Deception (O7) và thử cải thiện mồi v1 → v2", 9)
        add_booktabs_table(
            s14, 0.6, 1.15,
            [2.05, 3.85, 4.15, 2.08],
            ["Điểm lộ O7", "Cấu hình mặc định (v1)", "Sau chỉnh 3 dòng cowrie.cfg (v2)", "Kết quả"],
            [
                ["D9 · Tên máy", "hostname trả svr04 (mặc định)", "hostname = app-srv-01", "Đã sửa"],
                ["D2/D5 · SSH", "Banner 9.2p1 vs ssh -V 7.9p1 (2018)", "ssh_version khớp 9.2p1 Debian 12", "Đã sửa"],
                ["D4 · ifconfig", "IP 192.168.0.1 + MAC multicast", "internet_facing_ip = 192.168.239.20", "Khớp IP"],
                ["D3 / D6", "/etc/passwd thiếu labuser; ESC[4h", "Giống v1 (không có trong cowrie.cfg)", "Còn lộ"],
                ["D1 / D7", "ps aux rỗng/cụt cột; cron không lưu", "Giống v1; JSON chỉ có 1 command.failed", "Còn lộ"],
            ],
            row_h=0.66, header_h=0.46, font_size=13.5,
            pill_col=3,
            pill_colors={"Đã sửa": C_GREEN, "Khớp IP": C_TEAL, "Còn lộ": C_ORANGE},
        )
        add_callout_strip(
            s14, 0.6, 5.28, 12.13, 1.4,
            "10/11 điểm lộ trong RUN-01 đều đến từ lệnh 'chạy thành công' nhưng trả đầu ra giả mâu thuẫn (JSON chỉ đánh dấu 1/27 command.failed). Vì vậy phải đọc TTY/transcript mới phát hiện đủ điểm lộ; sửa 3 dòng cowrie.cfg đã xử lý ngay D9, D2/D5 và IP của D4.",
            bar_color=C_ORANGE, bg_color=TINT_ORANGE, size=14.2, bold_prefix="Phát hiện chính: ",
        )

        # --- SLIDE 15 (10/13): Pipeline WP-12 & Mở rộng KB-04
        s15 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s15, "Tự động hóa trọn vẹn (WP-12) và thực nghiệm KB-04", 10)
        flow = [
            ("1", "analysis.process_run", "SHA-256 · UTC · phiên\nevents.csv, sessions.csv"),
            ("2", "analysis.make_tables", "Sinh bảng O1–O6\nCSV + Markdown + ISS-07"),
            ("3", "analysis.classify", "B1–B5 · 41 observable\nATT&CK v20.1 (khớp WP-11)"),
            ("4", "analysis.generate_report", "Tự sinh security_report.md\n10 phần H.9 · tái lập byte"),
        ]
        for i, (n_s, mod, desc) in enumerate(flow):
            bx = 0.55 + i * 3.12
            add_rect(s15, bx, 1.38, 2.8, 1.85, fill=TINT_TEAL, line=C_TEAL, radius=True, line_pt=1.5)
            nc = s15.shapes.add_shape(MSO_SHAPE.OVAL, Inches(bx - 0.12), Inches(1.22), Inches(0.42), Inches(0.42))
            nc.fill.solid()
            nc.fill.fore_color.rgb = C_NAVY
            nc.line.fill.background()
            tf = nc.text_frame
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run()
            r.text = n_s
            r.font.name = FONT
            r.font.size = Pt(13)
            r.font.bold = True
            r.font.color.rgb = C_WHITE
            add_textbox(s15, bx + 0.1, 1.62, 2.6, 1.48, [(mod, 14, True, C_NAVY), (desc, 12.5, False, C_TEXT)], align=PP_ALIGN.CENTER, line_spacing=1.22, space_after=5)
            if i < len(flow) - 1:
                arr = s15.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(bx + 2.84), Inches(2.18), Inches(0.24), Inches(0.26))
                arr.fill.solid()
                arr.fill.fore_color.rgb = C_NAVY
                arr.line.fill.background()

        add_card(
            s15, 0.55, 3.65, 5.95, 3.05, "Chốt an toàn & tái lập (40/40 test)", C_GREEN, TINT_GREEN,
            [
                "• Chặn ghi vào `data/raw/`, tách dữ liệu `minh_hoa`/`tham_khao` ra thư mục tạm ngoài workspace.",
                "• Không ghi thời điểm chạy → chạy lại cho đầu ra giống hệt từng byte.",
                "• `report/security_report.md` tự sinh đủ 10 mục H.9, 0 số gõ tay.",
            ],
            font_size=14, badge_w=3.9, space_after=7,
        )
        add_card(
            s15, 6.83, 3.65, 5.95, 3.05, "Thực nghiệm KB-04 trên Docker (15/12)", C_ORANGE, TINT_ORANGE,
            [
                "• Chạy `wget http://192.168.239.10:8000/test_kb04.txt` (78 B vô hại) trên mạng `internal: true`.",
                "• `analysis.classify` gán đúng **`B4` + `T1105`** (`cowrie.json:7`).",
                "• Xác nhận thực nghiệm giả thuyết giữa kỳ: Cowrie 3.1.6 chặn SSRF tới IP RFC1918 (`Attempt to access blocked network address`).",
            ],
            font_size=14, badge_w=4.2, space_after=7,
        )

        # --- SLIDE 16: Chuyển mục 05
        add_section_divider(prs, "05", "Giới hạn, Khuyến nghị & Tổng kết")

        # --- SLIDE 17 (11/13): Giới hạn trung thực & Khuyến nghị phòng vệ
        s17 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s17, "Giới hạn (trung thực) và khuyến nghị phòng vệ", 11)
        add_card(
            s17, 0.55, 1.25, 5.25, 5.4, "Giới hạn cần nêu rõ", C_RED, TINT_RED,
            [
                "• Dữ liệu lab do nhóm tự tạo (1 lượt chính thức RUN-01), không suy rộng thành tần suất attacker ngoài Internet.",
                "• Kiểm cách ly VMware là tự kiểm của TV1 (TV3 đọc lại); các mở rộng KB-04, mồi v2 và lượt hỗn hợp chạy trên lab Docker.",
                "• Shell giả lập: Execution, Persistence, Stealth chỉ là hành vi phía kết nối.",
                "• Dataset công khai tham khảo để ở mức dự kiến (chỉ dùng khi cô đồng ý).",
            ],
            font_size=14.2, badge_w=2.8, space_after=9,
        )
        add_textbox(s17, 6.1, 1.2, 6.65, 0.45, [("Khuyến nghị phòng vệ (gắn với hành vi đã quan sát)", 16.5, True, C_NAVY)], space_after=0)
        add_booktabs_table(
            s17, 6.1, 1.75,
            [2.25, 4.45],
            ["Hành vi quan sát", "Khuyến nghị áp dụng"],
            [
                ["B2 · Đoán & rải mật khẩu (T1110.x)", "Tắt SSH password (dùng khóa), tắt Telnet, đổi mật khẩu mặc định IoT, cảnh báo login.failed theo mẫu rải/đoán."],
                ["B3 · Trinh sát & bot exec (KB-03, 07)", "Cảnh báo chuỗi lệnh khám phá ngay sau đăng nhập; theo dõi phiên SSH thực thi lệnh không mở PTY."],
                ["B5 · Bám trụ & xóa dấu vết (KB-08)", "Giám sát toàn vẹn ~/.ssh/authorized_keys và crontab; đẩy log lệnh ra máy chủ tập trung để chống xóa history."],
            ],
            row_h=1.42, header_h=0.46, font_size=13.8,
        )

        # --- SLIDE 18 (12/13): Đóng góp 4 thành viên
        s18 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s18, "Đóng góp của 4 thành viên (TV1–TV4)", 12)
        add_booktabs_table(
            s18, 0.6, 1.25,
            [2.45, 5.75, 3.93],
            ["Vai trò", "Phần việc hoàn thành", "Minh chứng chính trong repo"],
            [
                ["TV1 · Lab & Thu thập", "Chọn công cụ, dựng lab VMware, cấu hình Cowrie, smoke test, tự kiểm cách ly, chạy RUN-01 & xuất log + SHA-256", "Implement/lab/, data/raw/RUN-01/, report/TV1_bao_cao_cuoi_ky.md"],
                ["TV2 · Xử lý & Tự động hóa", "Hợp đồng dữ liệu, process_run, make_tables, classify, generate_report (40 test), mở rộng KB-04, mồi v2, lượt hỗn hợp 5/5 & slide", "docs/04_*, analysis/, report/security_report.md, report/TV2_bao_cao_cuoi_ky.md"],
                ["TV3 · Kiểm chứng & Deception", "Review & đóng 7 issues, lab Docker tái lập (0 ô lệch), kiểm số 40/40, ghi chú deception & 11 điểm lộ O7", "review/, Implement/lab_docker/, results/RUN-01/diem_lo.md"],
                ["TV4 · Kịch bản & Phân tích", "Câu hỏi & 9 kịch bản KB-01→09, quy ước nhật ký, nhận xét RUN-01, quy tắc B1–B5/observable/ATT&CK, ghép báo cáo", "docs/03_*, results/RUN-01/nhan_xet.md, report/bao_cao_cuoi_ky.md"],
            ],
            row_h=1.18, header_h=0.48, font_size=13.5,
        )

        # --- SLIDE 19 (13/13): Tổng kết 3 điểm chính
        s19 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s19, "Tổng kết: 3 điều chính đạt được", 13)
        summary_cards = [
            ("1 · Hoàn tất 100% kế hoạch", C_BLUE, TINT_BLUE, [
                "• Tháo gỡ toàn bộ vướng mắc giữa kỳ: chạy xong RUN-01 (8 KB / 9 lượt, 13 phiên, 121 sự kiện), đóng hết 7/7 lỗi ISS-01→07.",
            ]),
            ("2 · Kiểm chứng chặt chẽ, tái lập được", C_GREEN, TINT_GREEN, [
                "• 10/10 SHA-256 khớp · 100/26/0/0 đối chiếu · tái lập Docker 0 ô lệch · 40/40 test & 40/40 khẳng định báo cáo khớp · 5/5 lượt hỗn hợp đúng.",
            ]),
            ("3 · Gắn lý thuyết với thực nghiệm", C_PURPLE, TINT_PURPLE, [
                "• 13 kỹ thuật MITRE ATT&CK v20.1 có căn cứ `raw_ref`, 11 điểm lộ O7 + thử cải thiện mồi v1→v2, xác nhận SSRF ở KB-04 và tự sinh Security Report H.9.",
            ]),
        ]
        for i, (b_t, col, tint, blts) in enumerate(summary_cards):
            add_card(s19, 0.65, 1.25 + i * 1.85, 12.03, 1.62, b_t, col, tint, blts, font_size=15.5, badge_w=4.2, space_after=4)

        # --- SLIDE 20: Cảm ơn (Full Navy, đúng trang 21 giữa kỳ)
        s20 = prs.slides.add_slide(prs.slide_layouts[6])
        set_bg(s20, C_NAVY_DIV)
        add_rect(s20, 9.6, 0, 3.733, 7.5, fill=C_NAVY_DIV_R)
        add_textbox(s20, 1.0, 1.55, 11.333, 1.9, [("Cảm ơn cô và các bạn\nđã lắng nghe", 44, True, C_WHITE)], align=PP_ALIGN.CENTER, line_spacing=1.18, space_after=0)
        add_textbox(s20, 1.0, 3.65, 11.333, 0.6, [("Hỏi đáp", 22, True, C_SKY_FOOTER)], align=PP_ALIGN.CENTER, space_after=0)
        add_textbox(s20, 1.0, 4.45, 11.333, 1.35, [
            (MEMBERS_LINE, 16, False, C_WHITE),
            ("Lớp NT140.R13.ANTT · Khoa Mạng máy tính và Truyền thông", 14.5, False, RGBColor(0xC0, 0xD8, 0xEE)),
            ("Trường ĐH CNTT, ĐHQG-HCM", 14.5, False, RGBColor(0xC0, 0xD8, 0xEE)),
        ], align=PP_ALIGN.CENTER, line_spacing=1.32, space_after=4)
        add_rect(s20, 5.2, 6.1, 2.933, 0.72, fill=C_WHITE)
        add_textbox(s20, 5.25, 6.22, 2.833, 0.48, [("ĐHQG-HCM   |   UIT", 14, True, C_NAVY)], align=PP_ALIGN.CENTER, space_after=0)

        OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
        prs.save(str(OUT_PPTX))
    return OUT_PPTX


if __name__ == "__main__":
    out = build_deck()
    print(f"Đã sinh slide: {out}")
