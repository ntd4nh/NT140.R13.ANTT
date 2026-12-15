"""Sinh slide báo cáo cuối kỳ NT140.R13.ANTT (tông sáng UIT, 16:9).

Đọc trực tiếp số liệu từ `results/RUN-01/*.csv` để vẽ biểu đồ và dựng
`report/Slide_Bao_Cao_Cuoi_Ky_NT140_R13.pptx`.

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

# Bảng màu sáng kiểu UIT Academic
C_BG = RGBColor(0xF8, 0xFB, 0xFF)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_NAVY = RGBColor(0x13, 0x25, 0x45)
C_NAVY_DEEP = RGBColor(0x0E, 0x1E, 0x3A)
C_BLUE = RGBColor(0x1A, 0x82, 0xD2)
C_SKY = RGBColor(0x39, 0xB8, 0xF0)
C_SKY_LIGHT = RGBColor(0xD9, 0xEC, 0xFA)
C_TEXT = RGBColor(0x1F, 0x29, 0x37)
C_MUTED = RGBColor(0x52, 0x62, 0x77)
C_ORANGE = RGBColor(0xE0, 0x74, 0x1A)
C_GREEN = RGBColor(0x1B, 0x99, 0x5E)
C_RED = RGBColor(0xD6, 0x36, 0x49)
C_PURPLE = RGBColor(0x6D, 0x43, 0xC4)
C_TEAL = RGBColor(0x0E, 0x8A, 0x8F)

TINT_BLUE = RGBColor(0xF1, 0xF8, 0xFE)
TINT_GREEN = RGBColor(0xF1, 0xFB, 0xF5)
TINT_RED = RGBColor(0xFF, 0xF3, 0xF4)
TINT_PURPLE = RGBColor(0xF6, 0xF2, 0xFD)
TINT_ORANGE = RGBColor(0xFF, 0xF7, 0xEE)
TINT_TEAL = RGBColor(0xEF, 0xFA, 0xFA)
ROW_ALT = RGBColor(0xEE, 0xF6, 0xFC)

FONT = "Segoe UI"
TOTAL_CONTENT = 11  # đánh số trang nội dung x/11 (giống template)


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(l for l in f if not l.startswith("#")))


def set_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill: RGBColor, line: RGBColor | None = None, radius: bool = False, line_pt: float = 1.2):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(line_pt)
    if radius:
        try:
            sh.adjustments[0] = 0.08
        except Exception:
            pass
    return sh


def add_pill(slide, x, y, w, h, text: str, fill: RGBColor, text_color: RGBColor = C_WHITE, size: int = 12, bold: bool = True):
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
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = text_color
    return sh


def add_textbox(slide, x, y, w, h, lines: list[tuple[str, int, bool, RGBColor]], align=PP_ALIGN.LEFT, line_spacing: float = 1.22):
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
        p.space_after = Pt(4)
        r = p.add_run()
        r.text = text
        r.font.name = FONT
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
    return tb


def add_card(slide, x, y, w, h, badge: str, badge_color: RGBColor, tint: RGBColor, bullets: list[str], font_size: int = 13.5, badge_w: float = 2.6):
    add_rect(slide, x, y + 0.18, w, h - 0.18, fill=tint, line=badge_color, radius=True, line_pt=1.4)
    add_pill(slide, x + 0.22, y, badge_w, 0.38, badge, fill=badge_color, size=12.5)
    lines = [(b, font_size, False, C_TEXT) for b in bullets]
    add_textbox(slide, x + 0.22, y + 0.46, w - 0.44, h - 0.56, lines, line_spacing=1.24)


def add_chrome(slide, title: str, page_no: int):
    set_bg(slide, C_WHITE)
    # Top blue banner
    add_rect(slide, 0, 0, 13.333, 0.88, fill=C_BLUE)
    # Left & right subtle white corner badges (inspired by UIT template)
    add_rect(slide, 0, 0, 1.35, 0.88, fill=C_WHITE)
    add_textbox(slide, 0.08, 0.16, 1.2, 0.56, [("UIT · ĐHQG", 11, True, C_NAVY), ("NT140.R13", 9.5, False, C_BLUE)], align=PP_ALIGN.CENTER, line_spacing=1.05)
    add_rect(slide, 11.983, 0, 1.35, 0.88, fill=C_WHITE)
    add_textbox(slide, 12.04, 0.16, 1.22, 0.56, [("ANTT", 13, True, C_NAVY), ("Đề tài 13", 9.5, False, C_BLUE)], align=PP_ALIGN.CENTER, line_spacing=1.05)
    # Centered title
    add_textbox(slide, 1.45, 0.16, 10.4, 0.56, [(title, 23, True, C_WHITE)], align=PP_ALIGN.CENTER)

    # Bottom footer bar (matching UIT template pill footer)
    add_pill(slide, 0.22, 7.05, 1.9, 0.32, "NT140.R13.ANTT", fill=C_NAVY, size=10.5)
    add_pill(slide, 5.85, 7.05, 6.2, 0.32, "Nhóm Đề tài 13 · Honeypot thu thập & phân tích hành vi tấn công", fill=C_SKY, size=10.5)
    add_rect(slide, 12.15, 7.05, 1.183, 0.32, fill=C_SKY_LIGHT)
    add_textbox(slide, 12.15, 7.07, 1.183, 0.28, [(f"{page_no}/{TOTAL_CONTENT}", 10.5, True, C_NAVY)], align=PP_ALIGN.CENTER)


def add_section_divider(prs: Presentation, num: str, title: str, subtitle: str):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, C_NAVY)
    # Right decorative subtle accent panel
    add_rect(slide, 9.6, 0, 3.733, 7.5, fill=RGBColor(0x16, 0x39, 0x66))
    # Subtle node circles decoration on right
    nodes = [(10.3, 2.2), (10.3, 3.3), (10.3, 4.4), (11.5, 2.75), (11.5, 3.85), (12.5, 3.3)]
    for nx, ny in nodes:
        c = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(nx), Inches(ny), Inches(0.22), Inches(0.22))
        c.fill.solid()
        c.fill.fore_color.rgb = RGBColor(0x2F, 0x6F, 0xA8)
        c.line.fill.background()

    add_textbox(slide, 1.0, 2.0, 4.0, 1.6, [(num, 82, True, C_SKY)])
    add_textbox(slide, 1.0, 3.55, 8.2, 1.1, [(title, 36, True, C_WHITE)])
    add_textbox(slide, 1.0, 4.55, 8.2, 0.7, [(subtitle, 16, False, RGBColor(0xB8, 0xD4, 0xEE))])
    add_textbox(slide, 1.0, 6.45, 7.5, 0.4, [("NT140.R13.ANTT · Honeypot thu thập và phân tích hành vi tấn công", 11.5, False, RGBColor(0x8C, 0xB2, 0xD6))])


def style_table(table, col_widths: list[float], font_size: int = 11.5):
    for i, w in enumerate(col_widths):
        table.columns[i].width = Inches(w)
    for r_idx, row in enumerate(table.rows):
        for c_idx, cell in enumerate(row.cells):
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.04)
            cell.margin_bottom = Inches(0.04)
            fill = cell.fill
            fill.solid()
            if r_idx == 0:
                fill.fore_color.rgb = C_NAVY
            else:
                fill.fore_color.rgb = ROW_ALT if r_idx % 2 == 1 else C_WHITE
            for p in cell.text_frame.paragraphs:
                p.alignment = PP_ALIGN.LEFT
                for run in p.runs:
                    run.font.name = FONT
                    run.font.size = Pt(font_size)
                    run.font.bold = r_idx == 0
                    run.font.color.rgb = C_WHITE if r_idx == 0 else C_TEXT


def make_charts(tmp_dir: Path) -> tuple[Path, Path]:
    o6_s = read_csv(RESULTS / "O6_sessions_by_source_protocol.csv")
    o6_l = read_csv(RESULTS / "O6_logins_by_source_protocol.csv")
    beh = read_csv(RESULTS / "behavior.csv")

    # Chart 1: O6 sessions & login attempts by source x protocol
    login_map = {(r["src_ip"], r["protocol"]): int(r["login_attempt_count"]) for r in o6_l}
    labels, sess_vals, login_vals = [], [], []
    for r in o6_s:
        ip_lbl = "VM-A (.10)" if r["src_ip"].endswith(".10") else "Host (.1)"
        labels.append(f"{ip_lbl}\n{r['protocol'].upper()}")
        sess_vals.append(int(r["session_count"]))
        login_vals.append(login_map.get((r["src_ip"], r["protocol"]), 0))

    fig, ax = plt.subplots(figsize=(6.4, 4.3), dpi=180)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    x = range(len(labels))
    w = 0.36
    b1 = ax.bar([i - w / 2 for i in x], sess_vals, width=w, color="#1A82D2", label="Số phiên (O6)")
    b2 = ax.bar([i + w / 2 for i in x], login_vals, width=w, color="#E0741A", label="Số lần đăng nhập (O6)")
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 0.3, str(int(h)), ha="center", va="bottom", fontsize=10, fontweight="bold", color="#132545")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, fontsize=10, color="#1F2937")
    ax.set_ylabel("Số lượng", fontsize=10.5, color="#132545")
    ax.set_title("Phân bố phiên và lần đăng nhập theo nguồn × dịch vụ (RUN-01)", fontsize=11, fontweight="bold", color="#132545", pad=12)
    ax.set_ylim(0, max(sess_vals + login_vals) + 3)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.legend(frameon=False, fontsize=9.5)
    plt.tight_layout()
    chart1 = tmp_dir / "chart_o6.png"
    fig.savefig(chart1, dpi=180)
    plt.close(fig)

    # Chart 2: Behavior B1-B5 distribution
    cnt = Counter(g for r in beh for g in r["nhan"].split("+") if g)
    groups = ["B1\nKết nối", "B2\nĐăng nhập sai", "B3\nKhám phá", "B4\nTải tệp*", "B5\nBám trụ/Xóa"]
    vals = [cnt["B1"], cnt["B2"], cnt["B3"], cnt["B4"], cnt["B5"]]
    colors = ["#64748B", "#E0741A", "#1A82D2", "#94A3B8", "#D63649"]

    fig, ax = plt.subplots(figsize=(6.4, 4.3), dpi=180)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    bars = ax.bar(groups, vals, color=colors, width=0.55)
    for bar, v in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 0.22, str(v), ha="center", va="bottom", fontsize=11, fontweight="bold", color="#132545")
    ax.set_ylabel("Số phiên có nhãn", fontsize=10.5, color="#132545")
    ax.set_title("Phân bố nhóm hành vi B1–B5 trên RUN-01 (13/13 khớp H.6)", fontsize=11, fontweight="bold", color="#132545", pad=12)
    ax.set_ylim(0, max(vals) + 2)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.text(0.01, -0.17, "*B4=0 trong RUN-01 (KB-04 chưa chạy trên VMware); đã kiểm chứng B4/T1105 bổ sung trên lab Docker.",
            transform=ax.transAxes, fontsize=8.2, color="#526277", style="italic")
    plt.tight_layout()
    chart2 = tmp_dir / "chart_behavior.png"
    fig.savefig(chart2, dpi=180)
    plt.close(fig)

    return chart1, chart2


def build_deck() -> Path:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    with tempfile.TemporaryDirectory() as tmp:
        chart1, chart2 = make_charts(Path(tmp))

        # --- SLIDE 1: Cover (light modern UIT style)
        s1 = prs.slides.add_slide(prs.slide_layouts[6])
        set_bg(s1, C_BG)
        # Top-left sky-blue rounded block
        top_blk = add_rect(s1, -0.4, -0.4, 4.1, 2.9, fill=C_SKY, radius=True)
        try:
            top_blk.adjustments[0] = 0.18
        except Exception:
            pass
        # Bottom-left soft blue accent + dark badge
        add_rect(s1, -0.3, 5.1, 2.4, 2.7, fill=RGBColor(0x7B, 0xA4, 0xD4))
        badge = s1.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.85), Inches(5.45), Inches(1.35), Inches(1.35))
        badge.fill.solid()
        badge.fill.fore_color.rgb = C_NAVY
        badge.line.fill.background()
        tf = badge.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = "NT140\nĐỀ TÀI 13"
        r.font.name = FONT
        r.font.size = Pt(12)
        r.font.bold = True
        r.font.color.rgb = C_WHITE

        # Top-right UIT header text
        add_textbox(s1, 8.6, 0.45, 4.3, 0.65, [("ĐẠI HỌC QUỐC GIA TP. HỒ CHÍ MINH  |  UIT", 12, True, C_NAVY), ("Môn học: NT140 – An toàn mạng", 10.5, False, C_MUTED)], align=PP_ALIGN.RIGHT, line_spacing=1.15)
        add_textbox(s1, 4.0, 1.95, 8.8, 0.45, [("Báo cáo cuối kỳ  |  Nhóm 4 thành viên (TV1–TV4)", 15, True, C_ORANGE)], align=PP_ALIGN.RIGHT)
        add_textbox(s1, 3.6, 2.55, 9.2, 1.55, [("Honeypot thu thập và\nphân tích hành vi tấn công", 38, True, C_ORANGE)], align=PP_ALIGN.RIGHT, line_spacing=1.12)
        add_textbox(s1, 4.2, 4.25, 8.6, 0.55, [("Cowrie 3.1.6 (SSH & Telnet) · Lab cô lập · Pipeline chuẩn hóa · MITRE ATT&CK v20.1", 13.5, False, C_MUTED)], align=PP_ALIGN.RIGHT)

        # Bottom white rounded info box
        add_rect(s1, 2.95, 5.65, 9.85, 1.2, fill=C_WHITE, line=RGBColor(0xD5, 0xE2, 0xF0), radius=True, line_pt=1.2)
        add_textbox(s1, 3.2, 5.78, 9.4, 0.96, [
            ("Thực hiện: Nhóm Đề tài 13 (TV1 · TV2 · TV3 · TV4)   |   Ngày báo cáo: 12/2026", 13.5, True, C_NAVY),
            ("Trường Đại học Công nghệ Thông tin, ĐHQG-HCM · Repo: NT140.R13.ANTT", 12.5, False, C_MUTED),
        ], line_spacing=1.35)

        # --- SLIDE 2: Đồ án trong một slide (1/11)
        s2 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s2, "Đồ án trong một slide", 1)
        add_rect(s2, 0.65, 1.2, 12.03, 2.55, fill=TINT_BLUE, line=C_BLUE, radius=True, line_pt=1.4)
        add_textbox(s2, 0.95, 1.38, 11.4, 2.2, [
            ("Đề tài 13: Honeypot thu thập và phân tích hành vi tấn công (NT140 – An toàn mạng)", 17, True, C_ORANGE),
            ("• Môi trường: Cowrie 3.1.6 (SSH 2222, Telnet 2223) trên lab VMware 3 máy cô lập + lab Docker tái lập.", 13.5, False, C_TEXT),
            ("• Lượt chính thức RUN-01: 8 kịch bản (9 lượt), 2 nguồn → 13 phiên · 19 lần đăng nhập · 27 lệnh · 121 sự kiện.", 13.5, False, C_TEXT),
            ("• Kiểm chứng độc lập: 40/40 khẳng định số liệu khớp · 40/40 test tự động passed · 0 ô lệch tái lập Docker · 0 lỗi mở.", 13.5, False, C_TEXT),
        ], line_spacing=1.3)
        add_card(
            s2, 0.65, 4.15, 12.03, 2.35, "Một câu tóm tắt", C_BLUE, TINT_BLUE,
            [
                "Nhóm dựng hoàn chỉnh quy trình khép kín và tái lập được từ honeypot cô lập → log gốc có SHA-256 → chuẩn hóa & sinh bảng O1–O6 → phân loại hành vi B1–B5 (13/13 đúng), 41 observable, 13 kỹ thuật MITRE ATT&CK v20.1, 11 điểm lộ deception (O7) và tự sinh Security Report mẫu H.9.",
            ],
            font_size=14.5, badge_w=2.4,
        )

        # --- SLIDE 3: Nội dung trình bày (2/11)
        s3 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s3, "Nội dung trình bày", 2)
        toc = [
            ("1", "Bối cảnh, bài toán và nguyên lý deception", "Câu hỏi nghiên cứu Q1–Q3, phạm vi an toàn lab cô lập"),
            ("2", "Kiến trúc lab và pipeline xử lý tự động", "Cowrie 3.1.6, kiểm cách ly, 4 mô-đun Python trong analysis/"),
            ("3", "Thực nghiệm RUN-01, kết quả và mở rộng WP-12", "Bảng O1–O6, phân loại B1–B5, ATT&CK v20.1, thực nghiệm KB-04"),
            ("4", "Điểm lộ deception, giới hạn và đóng góp nhóm", "11 điểm lộ O7, thử cải thiện mồi v1 vs v2, khuyến nghị phòng vệ"),
        ]
        for idx, (num, heading, sub) in enumerate(toc):
            y = 1.5 + idx * 1.28
            c = s3.shapes.add_shape(MSO_SHAPE.OVAL, Inches(1.4), Inches(y), Inches(0.62), Inches(0.62))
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
            add_textbox(s3, 2.25, y - 0.04, 9.6, 0.78, [(heading, 19, True, C_NAVY), (sub, 13, False, C_MUTED)], line_spacing=1.12)

        # --- SLIDE 4: Divider 01
        add_section_divider(prs, "01", "Bối cảnh và Bài toán", "Định hướng đề tài · Câu hỏi nghiên cứu Q1–Q3 · Nguyên tắc an toàn")

        # --- SLIDE 5: Câu hỏi nghiên cứu & Phạm vi (3/11)
        s5 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s5, "Bài toán, câu hỏi nghiên cứu và phạm vi", 3)
        add_rect(s5, 0.65, 1.15, 0.1, 0.85, fill=C_ORANGE)
        add_rect(s5, 0.75, 1.15, 11.93, 0.85, fill=TINT_ORANGE)
        add_textbox(s5, 0.95, 1.24, 11.5, 0.7, [
            ("Bài toán: Làm sao thu thập security telemetry trung thực từ honeypot trong lab cô lập, biến log thô thành bằng chứng hành vi có thể kiểm chứng và nhận diện được các điểm lộ của mồi?", 13.5, True, C_NAVY),
        ])
        add_card(
            s5, 0.65, 2.3, 5.85, 4.35, "Câu hỏi nghiên cứu (Q1–Q3)", C_PURPLE, TINT_PURPLE,
            [
                "• Q1 (Thu thập & Deception): Với từng loại tương tác (kết nối, đăng nhập, lệnh), Cowrie ghi được gì? Phản hồi nào làm lộ đây là hệ thống giả?",
                "• Q2 (Truy vết & Timeline): Từ log JSON có dựng lại chính xác diễn biến từng phiên và đối chiếu khớp với nhật ký thử nghiệm không?",
                "• Q3 (Chỉ dấu & ATT&CK): Trích xuất được observable nào, phân loại thành nhóm hành vi B1–B5 ra sao và đủ căn cứ gắn mã MITRE ATT&CK tới mức nào?",
            ],
            font_size=13, badge_w=3.2,
        )
        add_card(
            s5, 6.83, 2.3, 5.85, 4.35, "Phạm vi & Nguyên tắc an toàn", C_GREEN, TINT_GREEN,
            [
                "• Lab cô lập hoàn toàn: không NAT, không đưa ra Internet, chỉ tương tác giữa các máy của nhóm (defense in depth, fail closed).",
                "• Quyền tối thiểu: Cowrie chạy bằng user không phải root (`cowrie` / UID 999), tắt SSH forwarding, `userdb.txt` 1 tài khoản giả duy nhất.",
                "• Trung thực dữ liệu: không sửa log gốc (`SHA256SUMS`), tách rõ đơn vị đếm (sự kiện ≠ đăng nhập ≠ phiên), không gắn nhãn IOC độc hại cho IP lab.",
            ],
            font_size=13, badge_w=3.2,
        )

        # --- SLIDE 6: Divider 02
        add_section_divider(prs, "02", "Kiến trúc Lab & Pipeline", "Cowrie 3.1.6 · Cách ly nhiều lớp · 4 mô-đun tự động hóa trong analysis/")

        # --- SLIDE 7: Kiến trúc tổng quan (4/11)
        s7 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s7, "Kiến trúc lab cô lập và luồng dữ liệu", 4)
        boxes = [
            ("1. Nguồn tương tác", "VM-A (.10) + Host (.1)\nSSH 2222 · Telnet 2223", TINT_BLUE, C_BLUE, C_TEXT),
            ("2. Honeypot VM-H", "Cowrie 3.1.6 (.20)\nShell giả · user cowrie", C_ORANGE, C_ORANGE, C_WHITE),
            ("3. Kho log gốc", "data/raw/RUN-01/\nJSONL + TTY + SHA256", TINT_BLUE, C_BLUE, C_TEXT),
            ("4. Xử lý & Phân loại", "analysis/ (Python)\nO1–O6 · B1–B5 · ATT&CK", TINT_PURPLE, C_PURPLE, C_TEXT),
            ("5. Báo cáo H.9", "results/RUN-01/\nsecurity_report.md", TINT_GREEN, C_GREEN, C_TEXT),
        ]
        for i, (h, body, bg, bd, fg) in enumerate(boxes):
            bx = 0.5 + i * 2.52
            add_rect(s7, bx, 1.35, 2.22, 1.5, fill=bg, line=bd, radius=True, line_pt=1.5)
            add_textbox(s7, bx + 0.08, 1.48, 2.06, 1.28, [(h, 12.5, True, fg), (body, 10.5, False, fg)], align=PP_ALIGN.CENTER, line_spacing=1.18)
            if i < len(boxes) - 1:
                arr = s7.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(bx + 2.26), Inches(1.98), Inches(0.22), Inches(0.24))
                arr.fill.solid()
                arr.fill.fore_color.rgb = C_NAVY
                arr.line.fill.background()

        add_card(
            s7, 0.5, 3.3, 6.0, 3.35, "Kiểm soát cách ly (VMware & Docker)", C_TEAL, TINT_TEAL,
            [
                "• VMware (RUN-01): VM-H & VM-A chỉ có 1 card host-only VMnet1 (`192.168.239.0/24`); ufw deny cả 2 chiều; chỉ mở 22 từ host, 2222/2223 trong lab.",
                "• Tự kiểm ngay trước RUN-01: ping/DNS/HTTP/TCP ra ngoài và SSH forwarding đều thất bại (hash 6/6 file minh chứng khớp).",
                "• Lab Docker tái lập (`Implement/lab_docker`): mạng `internal: true`, `Ports={}`, `cap_drop: [ALL]`, kiểm cách ly 15/15 đạt.",
            ],
            font_size=12.5, badge_w=3.8,
        )
        add_card(
            s7, 6.83, 3.3, 6.0, 3.35, "Vì sao chọn Cowrie 3.1.6?", C_BLUE, TINT_BLUE,
            [
                "• Tương tác trung bình (`backend = shell`): ghi đầy đủ kết nối, phiên bản/HASSH client, credential, chuỗi lệnh sau đăng nhập và bản ghi màn hình TTY.",
                "• Định dạng JSON lines (`cowrie.json`), mỗi sự kiện có `session` và timestamp UTC → thuận lợi dựng timeline và kiểm chứng.",
                "• Cấu hình chỉ sửa 3 điểm so với mặc định: `forwarding = false`, bật Telnet 2223 và `userdb.txt` 1 dòng giả (`labuser:x:LabOnly-2026`).",
            ],
            font_size=12.5, badge_w=3.0,
        )

        # --- SLIDE 8: Pipeline xử lý tự động analysis/ (5/11)
        s8 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s8, "Pipeline xử lý và phân tích tự động (analysis/)", 5)
        tbl_sh = s8.shapes.add_table(5, 4, Inches(0.6), Inches(1.25), Inches(12.13), Inches(3.25))
        rows = [
            ["Mô-đun CLI", "Đầu vào", "Đầu ra chính", "Chốt an toàn & kiểm chứng"],
            ["analysis.process_run", "data/raw/RUN-xx/ + nhật ký H.2", "events.csv, sessions.csv, bao_cao_chat_luong.txt", "Kiểm SHA-256 trước khi đọc; chặn ghi vào data/raw/; tách phiên dò cổng"],
            ["analysis.make_tables", "data/processed/RUN-xx/", "O1, O2, O3 (logins/commands), O4, O6 (.csv & .md)", "Ghi metadata đơn vị đếm/nguồn; cắt gốc lệnh ghép/pipe (ISS-07)"],
            ["analysis.classify", "data/processed/RUN-xx/", "behavior.csv, observable.csv, attack_mapping.md", "Không dùng scenario_id khi gán nhãn B1–B5; khớp 100% WP-11 trên RUN-01"],
            ["analysis.generate_report", "results/RUN-xx/", "report/security_report.md (10 phần mẫu H.9)", "Không gõ tay số liệu; không ghi giờ chạy → tái lập giống hệt từng byte"],
        ]
        for r_i, r_data in enumerate(rows):
            for c_i, val in enumerate(r_data):
                tbl_sh.table.cell(r_i, c_i).text = val
        style_table(tbl_sh.table, [2.35, 2.35, 3.45, 3.98], font_size=11.5)

        add_card(
            s8, 0.6, 4.85, 12.13, 1.85, "Đảm bảo chất lượng & tái lập", C_GREEN, TINT_GREEN,
            [
                "• 40/40 unit & integration test tự động (`pytest analysis/tests -q`): kiểm fixture độc lập LF/CRLF, tái lập byte, ẩn mật khẩu với nguồn `tham_khao`, xử lý `command.failed` có khoảng trắng thừa (ISS-06) và lệnh ghép/pipe (ISS-07).",
                "• 40/40 khẳng định số liệu trong báo cáo được kiểm lại tự động bằng script độc lập (`review/tai_hien/kiem_so_bao_cao_cuoi_ky.py`).",
            ],
            font_size=12.5, badge_w=3.2,
        )

        # --- SLIDE 9: Divider 03
        add_section_divider(prs, "03", "Thực nghiệm và Kết quả", "RUN-01 (8 kịch bản / 9 lượt) · O1–O6 · B1–B5 · ATT&CK v20.1 · Mở rộng KB-04")

        # --- SLIDE 10: Thiết lập thực nghiệm RUN-01 (6/11)
        s10 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s10, "Thiết lập thực nghiệm RUN-01 (8 kịch bản, 9 lượt chạy)", 6)
        t10 = s10.shapes.add_table(9, 4, Inches(0.6), Inches(1.15), Inches(12.13), Inches(4.0))
        r10 = [
            ["Kịch bản", "Hành vi mô phỏng", "Nguồn · Dịch vụ", "Kỳ vọng H.6"],
            ["KB-01 (×2)", "Kết nối rồi ngắt, không đăng nhập", "VM-A & Host · SSH", "B1"],
            ["KB-02", "Đoán mật khẩu: 5 lần sai rồi đúng (2 phiên)", "VM-A · SSH", "B2"],
            ["KB-03", "Chuỗi 11 lệnh khám phá + 1 lệnh không tồn tại", "VM-A · SSH", "B3"],
            ["KB-05", "Telnet: 2 lần sai, 1 lần đúng, gõ 3 lệnh", "Host · Telnet", "B2 + B3"],
            ["KB-06", "Rải mật khẩu: 1 mật khẩu × 4 username (4 phiên)", "VM-A · SSH", "B2 (T1110.003)"],
            ["KB-07", "Bot exec không mở PTY: chuỗi lệnh ghép dấu `;`", "VM-A · SSH", "B3 (exec)"],
            ["KB-08", "Duy trì truy cập & xóa dấu vết (authorized_keys, cron, history)", "VM-A · SSH", "B5"],
            ["KB-09", "Botnet IoT: thử credential mặc định + khám phá qua Telnet", "VM-A · Telnet", "B2 + B3"],
        ]
        for r_i, r_data in enumerate(r10):
            for c_i, val in enumerate(r_data):
                t10.table.cell(r_i, c_i).text = val
        style_table(t10.table, [1.5, 5.73, 2.6, 2.3], font_size=11.5)

        add_card(
            s10, 0.6, 5.35, 12.13, 1.45, "Kiểm chứng độ đầy đủ & tái lập", C_RED, TINT_RED,
            [
                "• Đối chiếu nhật ký (91 dòng UTC) ↔ log gốc (121 dòng JSON): 100 `khop`, 26 `khong_co_su_kien_rieng`, 0 `khong_khop`, 13/13 phiên gắn đúng kịch bản.",
                "• Tái lập WP-09 trên lab Docker (máy TV3, `RUN-TEST-DOCKER-01`): 0 ô lệch so với toàn bộ phần nguồn VM-A của RUN-01.",
            ],
            font_size=12.5, badge_w=3.5,
        )

        # --- SLIDE 11: Kết quả thống kê chính O1-O6 (7/11)
        s11 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s11, "Kết quả thống kê chính (O1–O6, RUN-01)", 7)
        s11.shapes.add_picture(str(chart1), Inches(0.45), Inches(1.25), width=Inches(6.55))
        add_card(
            s11, 7.2, 1.25, 5.55, 2.55, "Đọc hình & Số liệu cốt lõi", C_TEAL, TINT_TEAL,
            [
                "• Tổng: 13 phiên (11 VM-A, 2 Host; 11 SSH, 2 Telnet), 19 lần đăng nhập (13 thất bại thuộc 13 cặp khác nhau, 6 thành công), 27 lệnh, 121 sự kiện.",
                "• 6 file TTY (`cowrie.log.closed`); 1 `cowrie.command.failed` (`nt140_cmd_khong_ton_tai`).",
                "• KB-03 (O4): 21 sự kiện, thời lượng 16,213 s, nhịp lệnh đều 1,41–1,44 s.",
            ],
            font_size=12.5, badge_w=2.9,
        )
        add_card(
            s11, 7.2, 4.05, 5.55, 2.65, "Con số này nói gì?", C_BLUE, TINT_BLUE,
            [
                "• Tách đúng 3 đơn vị đếm giúp tránh nhầm lẫn: KB-06 tạo 4 phiên × 1 lần sai, trong khi KB-02 tạo 2 phiên với 5 lần sai.",
                "• KB-07 (exec) không sinh `cowrie.client.size` → dấu hiệu phân biệt bot tự động với phiên tương tác có PTY.",
                "• Bảng O3 sau sửa ISS-07 có 16 gốc lệnh, tổng 27 = O1, đánh dấu riêng `compound_count` (whoami: 1, echo: 1).",
            ],
            font_size=12.5, badge_w=2.4,
        )

        # --- SLIDE 12: Phân loại hành vi, Observable & ATT&CK (8/11)
        s12 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s12, "Phân loại hành vi (H.6), Observable (H.7) & ATT&CK v20.1", 8)
        s12.shapes.add_picture(str(chart2), Inches(0.45), Inches(1.25), width=Inches(6.55))
        add_card(
            s12, 7.2, 1.25, 5.55, 2.85, "Phân loại & Mapping ATT&CK v20.1", C_PURPLE, TINT_PURPLE,
            [
                "• Đánh giá H.6: gán đúng 13/13 phiên (B1=2, B2=8, B3=4, B4=0, B5=1), phân biệt rõ rải mật khẩu (T1110.003) với đoán mật khẩu (T1110.001).",
                "• 41 observable có ngữ cảnh (2 IP lab, 2 version SSH, 2 HASSH, 14 cặp credential, 20 mẫu lệnh, 1 SHA-256 ghi file `>>`).",
                "• 13 kỹ thuật ATT&CK có `raw_ref` cụ thể (đối chiếu v20.1, tactic `Stealth` cho T1070.003); 3 mã chưa đủ căn cứ (T1078, T1595, T1105) để riêng.",
            ],
            font_size=12, badge_w=3.5,
        )
        add_card(
            s12, 7.2, 4.3, 5.55, 2.4, "Mở rộng KB-04 trên lab Docker (15/12)", C_ORANGE, TINT_ORANGE,
            [
                "• Chạy `wget http://192.168.239.10:8000/test_kb04.txt` (tệp vô hại 78 B) trên mạng `internal: true`.",
                "• `analysis.classify` phát hiện đúng **`B4` + `T1105 Ingress Tool Transfer`** (`cowrie.json:7`).",
                "• Phát hiện thêm: Cowrie 3.1.6 chặn SSRF tới IP RFC1918 (`Attempt to access blocked network address`), nên không sinh `file_download` ở dải IP riêng.",
            ],
            font_size=12, badge_w=3.8,
        )

        # --- SLIDE 13: Divider 04
        add_section_divider(prs, "04", "Deception, Giới hạn & Tổng kết", "11 điểm lộ O7 · Thử nghiệm cải thiện mồi v1 vs v2 · Đóng góp nhóm")

        # --- SLIDE 14: Deception & So sánh v1 vs v2 (9/11)
        s14 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s14, "Phân tích Deception (O7) & Cải thiện mồi v1 → v2", 9)
        t14 = s14.shapes.add_table(7, 4, Inches(0.55), Inches(1.18), Inches(12.23), Inches(3.85))
        r14 = [
            ["Điểm lộ", "Quan sát trên mặc định (v1)", "Sau tinh chỉnh cowrie.cfg (v2, Docker)", "Kết quả"],
            ["D9 · Tên máy", "`hostname` trả `svr04` (mặc định công khai)", "Đổi `hostname = app-srv-01` → trả `app-srv-01`", "Đã khắc phục"],
            ["D2/D5 · SSH & OS", "Banner OpenSSH 9.2p1 vs `ssh -V` 7.9p1 (2018)", "Chỉnh `ssh_version` khớp OpenSSH 9.2p1 Debian 12", "Đã khắc phục"],
            ["D4 · ifconfig", "Báo IP `192.168.0.1` + MAC multicast", "Đặt `internet_facing_ip = 192.168.239.20` → IP khớp", "Khắc phục IP (MAC còn lộ)"],
            ["D3 · /etc/passwd", "Thiếu `labuser`, lộ user mặc định `phil`", "Giống hệt v1 (cần sửa `honeyfs/etc/passwd`)", "Chưa sửa bằng cfg"],
            ["D6 · Terminal", "Kẹp `ESC[4h` / `ESC[4l` quanh dấu nhắc", "Giống hệt v1 (nằm trong shell giả lập)", "Chưa sửa bằng cfg"],
            ["D1/D7 · Lệnh giả", "`ps aux` trống/cụt cột; `crontab -` không lưu", "Giống hệt v1; log JSON chỉ báo 1/27 `command.failed`", "Cần đọc TTY mới thấy"],
        ]
        for r_i, r_data in enumerate(r14):
            for c_i, val in enumerate(r_data):
                t14.table.cell(r_i, c_i).text = val
        style_table(t14.table, [1.85, 3.85, 4.18, 2.35], font_size=11)

        add_card(
            s14, 0.55, 5.25, 12.23, 1.5, "Phát hiện chính về telemetry deception", C_BLUE, TINT_BLUE,
            [
                "• 10/11 điểm lộ trong RUN-01 đều đến từ lệnh 'chạy thành công' nhưng trả đầu ra giả mâu thuẫn (`cowrie.json` chỉ báo 1/27 `command.failed`). Do đó, đánh giá độ giống thật của honeypot bắt buộc phải kết hợp đọc TTY/transcript.",
                "• Chỉ sửa 3 dòng trong `cowrie.cfg` đã xử lý ngay D9, D2/D5 và IP của D4 mà không ảnh hưởng luồng log JSON.",
            ],
            font_size=12, badge_w=3.8,
        )

        # --- SLIDE 15: Điểm mạnh, Giới hạn & Khuyến nghị (10/11)
        s15 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s15, "Điểm mạnh, giới hạn và khuyến nghị phòng vệ", 10)
        add_card(
            s15, 0.6, 1.18, 5.9, 2.75, "Điểm mạnh", C_GREEN, TINT_GREEN,
            [
                "• Chuỗi tự động hóa hoàn chỉnh, tái lập từng byte (`process_run` → `make_tables` → `classify` → `generate_report`).",
                "• Kiểm chứng đa tầng: SHA-256, đếm độc lập, đối chiếu 100/26/0/0, tái lập Docker 0 ô lệch, 40/40 test & 40/40 khẳng định khớp.",
                "• Gắn lý thuyết deception với bằng chứng thực nghiệm (O7 + so sánh v1 vs v2).",
            ],
            font_size=12, badge_w=2.0,
        )
        add_card(
            s15, 6.83, 1.18, 5.9, 2.75, "Giới hạn (trung thực)", C_RED, TINT_RED,
            [
                "• Dữ liệu lab do nhóm tự tạo (1 lượt chính thức RUN-01), không suy rộng thành tần suất attacker ngoài Internet.",
                "• Kiểm cách ly VMware là tự kiểm của TV1 (TV3 đọc lại); đánh giá H.6 cần thêm lượt hỗn hợp độc lập do người dùng tự soạn.",
                "• Shell giả lập: các kỹ thuật Execution/Persistence/Stealth chỉ là hành vi phía kết nối.",
            ],
            font_size=12, badge_w=2.4,
        )
        add_card(
            s15, 0.6, 4.18, 12.13, 2.55, "Khuyến nghị phòng vệ (chỉ gắn với hành vi đã quan sát)", C_ORANGE, TINT_ORANGE,
            [
                "• Brute force / Password spraying (B2, T1110.x): tắt SSH password (dùng khóa), tắt Telnet, đổi mật khẩu mặc định IoT, cảnh báo `login.failed` theo mẫu rải/đoán.",
                "• Trinh sát & bot exec (B3, KB-07): giám sát chuỗi lệnh khám phá ngay sau đăng nhập, chú ý phiên SSH chạy lệnh nhưng không xin PTY.",
                "• Bám trụ & xóa dấu vết (B5, KB-08): giám sát toàn vẹn `~/.ssh/authorized_keys` và `crontab`; đẩy log lệnh ra máy chủ tập trung để chống xóa history cục bộ.",
            ],
            font_size=12.5, badge_w=5.0,
        )

        # --- SLIDE 16: Đóng góp nhóm & Kết thúc (11/11)
        s16 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s16, "Đóng góp thành viên & Tổng kết", 11)
        t16 = s16.shapes.add_table(5, 3, Inches(0.6), Inches(1.2), Inches(12.13), Inches(3.25))
        r16 = [
            ["Thành viên", "Đóng góp chính", "Minh chứng tiêu biểu"],
            ["TV1 – Lab & Thu thập", "Chọn công cụ, thiết kế & dựng lab VMware, cấu hình Cowrie, smoke test, tự kiểm cách ly, chạy RUN-01", "Implement/lab/, data/raw/RUN-01/, report/TV1_bao_cao_cuoi_ky.md"],
            ["TV2 – Xử lý & Tự động hóa", "Hợp đồng dữ liệu, bộ xử lý process_run, bảng O1–O6, tích hợp classify & generate_report (WP-12), 40 test, mở rộng KB-04 & mồi v2, slide", "docs/04_hop_dong_du_lieu.md, analysis/, report/security_report.md, report/TV2_bao_cao_cuoi_ky.md"],
            ["TV3 – Kiểm chứng & Deception", "Review & 7 issues (0 lỗi mở), lab Docker tái lập WP-09 (0 ô lệch), đếm độc lập 40/40, ghi chú deception & 11 điểm lộ O7", "review/, Implement/lab_docker/, results/RUN-01/diem_lo.md, report/TV3_bao_cao_cuoi_ky.md"],
            ["TV4 – Kịch bản & Phân tích", "Câu hỏi & 9 kịch bản KB-01→09, quy ước nhật ký, nhận xét RUN-01, quy tắc B1–B5/observable/ATT&CK (WP-11), ghép báo cáo cuối kỳ", "docs/03_kich_ban_thu_nghiem.md, results/RUN-01/nhan_xet.md, report/bao_cao_cuoi_ky.md"],
        ]
        for r_i, r_data in enumerate(r16):
            for c_i, val in enumerate(r_data):
                t16.table.cell(r_i, c_i).text = val
        style_table(t16.table, [2.35, 5.78, 4.0], font_size=11)

        # Bottom thank-you banner
        add_rect(s16, 0.6, 4.85, 12.13, 1.85, fill=C_NAVY, radius=True)
        add_textbox(s16, 0.9, 5.05, 11.5, 1.45, [
            ("Xin cảm ơn Thầy/Cô và các bạn đã lắng nghe!", 24, True, C_WHITE),
            ("Câu hỏi và thảo luận  ·  NT140 – An toàn mạng (UIT) · Đề tài 13: Honeypot", 13.5, False, C_SKY),
        ], align=PP_ALIGN.CENTER, line_spacing=1.35)

        OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
        prs.save(str(OUT_PPTX))
    return OUT_PPTX


if __name__ == "__main__":
    out = build_deck()
    print(f"Đã sinh slide: {out}")
