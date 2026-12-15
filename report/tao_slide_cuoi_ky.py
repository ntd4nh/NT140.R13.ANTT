"""Sinh slide báo cáo cuối kỳ NT140.R13.ANTT (tông sáng UIT, 16:9, 20 slide thoáng & chữ lớn).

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
C_BLUE = RGBColor(0x1A, 0x82, 0xD2)
C_SKY = RGBColor(0x39, 0xB8, 0xF0)
C_SKY_LIGHT = RGBColor(0xD9, 0xEC, 0xFA)
C_TEXT = RGBColor(0x1B, 0x24, 0x32)
C_MUTED = RGBColor(0x4B, 0x5B, 0x70)
C_ORANGE = RGBColor(0xE0, 0x74, 0x1A)
C_GREEN = RGBColor(0x1B, 0x99, 0x5E)
C_RED = RGBColor(0xD6, 0x36, 0x49)
C_PURPLE = RGBColor(0x6D, 0x43, 0xC4)
C_TEAL = RGBColor(0x0E, 0x8A, 0x8F)

TINT_BLUE = RGBColor(0xF2, 0xF8, 0xFE)
TINT_GREEN = RGBColor(0xF1, 0xFB, 0xF5)
TINT_RED = RGBColor(0xFF, 0xF4, 0xF5)
TINT_PURPLE = RGBColor(0xF6, 0xF3, 0xFD)
TINT_ORANGE = RGBColor(0xFF, 0xF7, 0xEE)
TINT_TEAL = RGBColor(0xEF, 0xFA, 0xFA)
ROW_ALT = RGBColor(0xEE, 0xF6, 0xFC)

FONT = "Segoe UI"
TOTAL_CONTENT = 15  # 15 slide nội dung đánh số 1/15 .. 15/15


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(l for l in f if not l.startswith("#")))


def set_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill: RGBColor, line: RGBColor | None = None, radius: bool = False, line_pt: float = 1.4):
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
            sh.adjustments[0] = 0.07
        except Exception:
            pass
    return sh


def add_pill(slide, x, y, w, h, text: str, fill: RGBColor, text_color: RGBColor = C_WHITE, size: float = 14, bold: bool = True):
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
    tf.margin_left = Inches(0.14)
    tf.margin_right = Inches(0.14)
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


def add_textbox(slide, x, y, w, h, lines: list[tuple[str, float, bool, RGBColor]], align=PP_ALIGN.LEFT, line_spacing: float = 1.28, space_after: float = 7):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.08)
    tf.margin_right = Inches(0.08)
    tf.margin_top = Inches(0.05)
    tf.margin_bottom = Inches(0.05)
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


def add_card(slide, x, y, w, h, badge: str, badge_color: RGBColor, tint: RGBColor, bullets: list[str], font_size: float = 15.5, badge_w: float = 3.2, space_after: float = 8):
    add_rect(slide, x, y + 0.22, w, h - 0.22, fill=tint, line=badge_color, radius=True, line_pt=1.5)
    add_pill(slide, x + 0.24, y, badge_w, 0.44, badge, fill=badge_color, size=14)
    lines = [(b, font_size, False, C_TEXT) for b in bullets]
    add_textbox(slide, x + 0.26, y + 0.56, w - 0.52, h - 0.66, lines, line_spacing=1.28, space_after=space_after)


def add_chrome(slide, title: str, page_no: int):
    set_bg(slide, C_WHITE)
    add_rect(slide, 0, 0, 13.333, 0.9, fill=C_BLUE)
    add_rect(slide, 0, 0, 1.45, 0.9, fill=C_WHITE)
    add_textbox(slide, 0.05, 0.14, 1.35, 0.62, [("UIT · ĐHQG", 11.5, True, C_NAVY), ("NT140.R13", 10, False, C_BLUE)], align=PP_ALIGN.CENTER, line_spacing=1.05, space_after=1)
    add_rect(slide, 11.883, 0, 1.45, 0.9, fill=C_WHITE)
    add_textbox(slide, 11.93, 0.14, 1.35, 0.62, [("ANTT", 13.5, True, C_NAVY), ("Đề tài 13", 10, False, C_BLUE)], align=PP_ALIGN.CENTER, line_spacing=1.05, space_after=1)
    add_textbox(slide, 1.55, 0.16, 10.23, 0.58, [(title, 25, True, C_WHITE)], align=PP_ALIGN.CENTER, space_after=0)

    # Bottom footer bar
    add_pill(slide, 0.24, 7.03, 2.0, 0.34, "NT140.R13.ANTT", fill=C_NAVY, size=11)
    add_pill(slide, 5.65, 7.03, 6.35, 0.34, "Nhóm Đề tài 13 · Honeypot thu thập & phân tích hành vi tấn công", fill=C_SKY, size=11)
    add_rect(slide, 12.12, 7.03, 1.213, 0.34, fill=C_SKY_LIGHT)
    add_textbox(slide, 12.12, 7.06, 1.213, 0.3, [(f"{page_no}/{TOTAL_CONTENT}", 11.5, True, C_NAVY)], align=PP_ALIGN.CENTER, space_after=0)


def add_section_divider(prs: Presentation, num: str, title: str, subtitle: str):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, C_NAVY)
    add_rect(slide, 9.5, 0, 3.833, 7.5, fill=RGBColor(0x16, 0x39, 0x66))
    nodes = [(10.25, 2.15), (10.25, 3.3), (10.25, 4.45), (11.45, 2.7), (11.45, 3.85), (12.45, 3.3)]
    for nx, ny in nodes:
        c = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(nx), Inches(ny), Inches(0.24), Inches(0.24))
        c.fill.solid()
        c.fill.fore_color.rgb = RGBColor(0x2F, 0x6F, 0xA8)
        c.line.fill.background()

    add_textbox(slide, 1.0, 1.9, 4.0, 1.6, [(num, 86, True, C_SKY)], space_after=0)
    add_textbox(slide, 1.0, 3.5, 8.2, 1.15, [(title, 38, True, C_WHITE)], space_after=4)
    add_textbox(slide, 1.0, 4.6, 8.2, 0.85, [(subtitle, 18, False, RGBColor(0xC2, 0xDC, 0xF4))], space_after=0)
    add_textbox(slide, 1.0, 6.45, 8.0, 0.45, [("NT140.R13.ANTT · Honeypot thu thập và phân tích hành vi tấn công", 12.5, False, RGBColor(0x8C, 0xB2, 0xD6))], space_after=0)


def style_table(table, col_widths: list[float], font_size: float = 13.5):
    for i, w in enumerate(col_widths):
        table.columns[i].width = Inches(w)
    for r_idx, row in enumerate(table.rows):
        for cell in row.cells:
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.1)
            cell.margin_right = Inches(0.1)
            cell.margin_top = Inches(0.06)
            cell.margin_bottom = Inches(0.06)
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

    login_map = {(r["src_ip"], r["protocol"]): int(r["login_attempt_count"]) for r in o6_l}
    labels, sess_vals, login_vals = [], [], []
    for r in o6_s:
        ip_lbl = "VM-A (.10)" if r["src_ip"].endswith(".10") else "Host (.1)"
        labels.append(f"{ip_lbl}\n{r['protocol'].upper()}")
        sess_vals.append(int(r["session_count"]))
        login_vals.append(login_map.get((r["src_ip"], r["protocol"]), 0))

    fig, ax = plt.subplots(figsize=(6.3, 4.6), dpi=200)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    x = range(len(labels))
    w = 0.36
    b1 = ax.bar([i - w / 2 for i in x], sess_vals, width=w, color="#1A82D2", label="Số phiên (O6)")
    b2 = ax.bar([i + w / 2 for i in x], login_vals, width=w, color="#E0741A", label="Lần đăng nhập (O6)")
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 0.35, str(int(h)), ha="center", va="bottom", fontsize=12, fontweight="bold", color="#132545")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, fontsize=11.5, color="#1B2432")
    ax.set_ylabel("Số lượng", fontsize=12, color="#132545")
    ax.set_title("Phiên & Lần đăng nhập theo Nguồn × Dịch vụ (RUN-01)", fontsize=12.5, fontweight="bold", color="#132545", pad=12)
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
    colors = ["#64748B", "#E0741A", "#1A82D2", "#94A3B8", "#D63649"]

    fig, ax = plt.subplots(figsize=(6.3, 4.6), dpi=200)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    bars = ax.bar(groups, vals, color=colors, width=0.56)
    for bar, v in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 0.25, str(v), ha="center", va="bottom", fontsize=12.5, fontweight="bold", color="#132545")
    ax.set_ylabel("Số phiên có nhãn", fontsize=12, color="#132545")
    ax.set_title("Nhóm hành vi B1–B5 trên RUN-01 (13/13 đúng H.6)", fontsize=12.5, fontweight="bold", color="#132545", pad=12)
    ax.tick_params(axis="x", labelsize=11.5)
    ax.set_ylim(0, max(vals) + 2.2)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.text(0.0, -0.17, "*B4=0 ở RUN-01 (VMware); đã xác nhận B4/T1105 trên Docker (KB-04 & HH-02).",
            transform=ax.transAxes, fontsize=9.5, color="#4B5B70", style="italic")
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

        # --- SLIDE 1: Trang bìa
        s1 = prs.slides.add_slide(prs.slide_layouts[6])
        set_bg(s1, C_BG)
        top_blk = add_rect(s1, -0.4, -0.4, 4.1, 2.9, fill=C_SKY, radius=True)
        try:
            top_blk.adjustments[0] = 0.18
        except Exception:
            pass
        add_rect(s1, -0.3, 5.1, 2.4, 2.7, fill=RGBColor(0x7B, 0xA4, 0xD4))
        badge = s1.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.82), Inches(5.42), Inches(1.42), Inches(1.42))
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
        r.font.size = Pt(13)
        r.font.bold = True
        r.font.color.rgb = C_WHITE

        add_textbox(s1, 8.1, 0.42, 4.8, 0.72, [("ĐẠI HỌC QUỐC GIA TP. HỒ CHÍ MINH  |  UIT", 13, True, C_NAVY), ("Môn học: NT140 – An toàn mạng", 12, False, C_MUTED)], align=PP_ALIGN.RIGHT, line_spacing=1.18, space_after=2)
        add_textbox(s1, 3.8, 1.88, 9.0, 0.5, [("Báo cáo cuối kỳ  |  Nhóm 4 thành viên (TV1–TV4)", 17, True, C_ORANGE)], align=PP_ALIGN.RIGHT)
        add_textbox(s1, 3.4, 2.48, 9.4, 1.65, [("Honeypot thu thập và\nphân tích hành vi tấn công", 42, True, C_ORANGE)], align=PP_ALIGN.RIGHT, line_spacing=1.12)
        add_textbox(s1, 3.8, 4.3, 9.0, 0.6, [("Cowrie 3.1.6 (SSH & Telnet) · Lab cô lập · Pipeline chuẩn hóa · MITRE ATT&CK v20.1", 15, False, C_MUTED)], align=PP_ALIGN.RIGHT)

        add_rect(s1, 2.9, 5.58, 9.9, 1.28, fill=C_WHITE, line=RGBColor(0xD5, 0xE2, 0xF0), radius=True, line_pt=1.3)
        add_textbox(s1, 3.18, 5.72, 9.4, 1.0, [
            ("Thực hiện: Nhóm Đề tài 13 (TV1 · TV2 · TV3 · TV4)   |   Ngày báo cáo: 12/2026", 15, True, C_NAVY),
            ("Trường Đại học Công nghệ Thông tin, ĐHQG-HCM  ·  Repo: NT140.R13.ANTT", 14, False, C_MUTED),
        ], line_spacing=1.35, space_after=4)

        # --- SLIDE 2 (1/15): Đồ án trong một slide
        s2 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s2, "Đồ án trong một slide", 1)
        add_rect(s2, 0.65, 1.2, 12.03, 2.7, fill=TINT_BLUE, line=C_BLUE, radius=True, line_pt=1.5)
        add_textbox(s2, 0.95, 1.38, 11.4, 2.35, [
            ("Đề tài 13: Honeypot thu thập và phân tích hành vi tấn công", 19.5, True, C_ORANGE),
            ("• Môi trường: Cowrie 3.1.6 (SSH 2222, Telnet 2223) trên lab VMware 3 máy + lab Docker tái lập.", 15.5, False, C_TEXT),
            ("• RUN-01: 8 kịch bản (9 lượt), 2 nguồn → 13 phiên · 19 lần đăng nhập · 27 lệnh · 121 sự kiện.", 15.5, False, C_TEXT),
            ("• Kiểm chứng: 40/40 khẳng định khớp · 40/40 test passed · 0 ô lệch Docker · 0 lỗi mở.", 15.5, False, C_TEXT),
        ], line_spacing=1.3, space_after=8)
        add_card(
            s2, 0.65, 4.2, 12.03, 2.45, "Một câu tóm tắt", C_BLUE, TINT_BLUE,
            [
                "Nhóm xây dựng quy trình khép kín và tái lập từng byte từ honeypot cô lập → log gốc SHA-256 → bảng O1–O6 → phân loại B1–B5 (13/13 RUN-01, 5/5 lượt hỗn hợp), 41 observable, 13 kỹ thuật MITRE ATT&CK v20.1, 11 điểm lộ O7 và tự sinh Security Report H.9.",
            ],
            font_size=16, badge_w=2.7,
        )

        # --- SLIDE 3 (2/15): Nội dung trình bày
        s3 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s3, "Nội dung trình bày", 2)
        toc = [
            ("1", "Bối cảnh, bài toán và nguyên lý an toàn", "Câu hỏi nghiên cứu Q1–Q3, phạm vi lab cô lập"),
            ("2", "Kiến trúc lab và pipeline tự động hóa", "Cowrie 3.1.6, cách ly nhiều lớp, 4 mô-đun Python trong analysis/"),
            ("3", "Thực nghiệm RUN-01, kết quả và mở rộng", "O1–O6, phân loại B1–B5 (5/5 lượt hỗn hợp), ATT&CK v20.1, KB-04"),
            ("4", "Deception, giới hạn và đóng góp nhóm", "11 điểm lộ O7, thử cải thiện mồi v1 → v2, khuyến nghị phòng vệ"),
        ]
        for idx, (num, heading, sub) in enumerate(toc):
            y = 1.48 + idx * 1.32
            c = s3.shapes.add_shape(MSO_SHAPE.OVAL, Inches(1.25), Inches(y), Inches(0.7), Inches(0.7))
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
            r.font.size = Pt(21)
            r.font.bold = True
            r.font.color.rgb = C_WHITE
            add_textbox(s3, 2.2, y - 0.05, 9.8, 0.85, [(heading, 21, True, C_NAVY), (sub, 15, False, C_MUTED)], line_spacing=1.15, space_after=2)

        # --- SLIDE 4: Divider 01
        add_section_divider(prs, "01", "Bối cảnh và Bài toán", "Câu hỏi nghiên cứu Q1–Q3 · Phạm vi · Nguyên tắc an toàn")

        # --- SLIDE 5 (3/15): Bài toán & Câu hỏi nghiên cứu
        s5 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s5, "Bài toán và 3 câu hỏi nghiên cứu (Q1–Q3)", 3)
        add_rect(s5, 0.65, 1.18, 0.12, 0.95, fill=C_ORANGE)
        add_rect(s5, 0.77, 1.18, 11.91, 0.95, fill=TINT_ORANGE)
        add_textbox(s5, 0.98, 1.28, 11.5, 0.78, [
            ("Bài toán: Làm sao thu thập security telemetry trung thực từ honeypot trong lab cô lập, biến log thô thành bằng chứng hành vi kiểm chứng được và chỉ ra chỗ lộ của mồi?", 15.5, True, C_NAVY),
        ], space_after=0)

        q_cards = [
            ("Q1 · Thu thập & Deception", C_BLUE, TINT_BLUE, [
                "• Với từng loại tương tác (kết nối, đăng nhập, lệnh), Cowrie ghi được gì?",
                "• Thao tác nào không để lại dấu vết trong JSON?",
                "• Phản hồi nào của shell giả làm lộ đây là honeypot?",
            ]),
            ("Q2 · Truy vết & Timeline", C_PURPLE, TINT_PURPLE, [
                "• Từ log JSON có dựng lại được diễn biến đầy đủ một phiên không?",
                "• Thời điểm, nguồn, dịch vụ và thứ tự lệnh có khớp với nhật ký thử nghiệm thực tế không?",
            ]),
            ("Q3 · Chỉ dấu & ATT&CK", C_TEAL, TINT_TEAL, [
                "• Trích xuất được những observable nào (credential, lệnh, HASSH, hash)?",
                "• Phân loại nhóm hành vi B1–B5 ra sao?",
                "• Tới mức nào thì đủ căn cứ gắn mã MITRE ATT&CK?",
            ]),
        ]
        for i, (badge_t, col, tint, blts) in enumerate(q_cards):
            add_card(s5, 0.65 + i * 4.1, 2.45, 3.83, 4.25, badge_t, col, tint, blts, font_size=14.5, badge_w=3.2)

        # --- SLIDE 6 (4/15): Phạm vi & Nguyên tắc an toàn
        s6 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s6, "Phạm vi thực nghiệm và nguyên tắc an toàn", 4)
        add_card(
            s6, 0.65, 1.35, 5.85, 5.25, "Cách ly & Quyền tối thiểu", C_GREEN, TINT_GREEN,
            [
                "• Chỉ chạy trong lab cô lập (VMnet1 host-only / Docker internal), tuyệt đối không đưa ra Internet.",
                "• Phòng thủ nhiều lớp (defense in depth, fail closed): tháo NAT + tường lửa ufw chặn mặc định cả 2 chiều.",
                "• Cowrie chạy bằng user không phải root (`cowrie` / UID 999), tắt SSH forwarding (`forwarding = false`).",
                "• Chỉ dùng tài khoản giả (`labuser:x:LabOnly-2026`), không dùng mật khẩu thật của thành viên.",
            ],
            font_size=15.5, badge_w=3.4, space_after=10,
        )
        add_card(
            s6, 6.83, 1.35, 5.85, 5.25, "Trung thực dữ liệu & Đơn vị đếm", C_BLUE, TINT_BLUE,
            [
                "• Không sửa log gốc trong `data/raw/`; mọi lượt đều có `SHA256SUMS` kiểm trước khi xử lý.",
                "• Tách rõ 3 đơn vị đếm: sự kiện (dòng JSON) ≠ lần đăng nhập (`login.*`) ≠ phiên (`session_id`).",
                "• Không gọi IP lab (`192.168.239.x`) là IOC độc hại; không suy rộng kết quả lab ra attacker ngoài Internet.",
                "• Chỉ gắn mã MITRE ATT&CK khi có dòng `raw_ref` cụ thể; mã chưa đủ căn cứ để tách riêng.",
            ],
            font_size=15.5, badge_w=3.8, space_after=10,
        )

        # --- SLIDE 7: Divider 02
        add_section_divider(prs, "02", "Kiến trúc Lab & Pipeline", "Cowrie 3.1.6 · Cách ly 2 môi trường · 4 mô-đun tự động trong analysis/")

        # --- SLIDE 8 (5/15): Kiến trúc lab & Luồng dữ liệu
        s8 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s8, "Kiến trúc lab cô lập và luồng dữ liệu", 5)
        boxes = [
            ("1. Nguồn tạo mẫu", "VM-A (.10) + Host (.1)\nSSH 2222 · Telnet 2223", TINT_BLUE, C_BLUE, C_TEXT),
            ("2. Honeypot VM-H", "Cowrie 3.1.6 (.20)\nShell giả · user cowrie", C_ORANGE, C_ORANGE, C_WHITE),
            ("3. Kho log gốc", "data/raw/RUN-01/\nJSONL + TTY + SHA256", TINT_BLUE, C_BLUE, C_TEXT),
            ("4. Xử lý Python", "analysis/ (4 CLI)\nO1–O6 · B1–B5 · ATT&CK", TINT_PURPLE, C_PURPLE, C_TEXT),
            ("5. Đầu ra H.9", "results/RUN-01/\nsecurity_report.md", TINT_GREEN, C_GREEN, C_TEXT),
        ]
        for i, (h, body, bg, bd, fg) in enumerate(boxes):
            bx = 0.45 + i * 2.54
            add_rect(s8, bx, 1.32, 2.24, 1.62, fill=bg, line=bd, radius=True, line_pt=1.5)
            add_textbox(s8, bx + 0.06, 1.44, 2.12, 1.4, [(h, 13.5, True, fg), (body, 11.5, False, fg)], align=PP_ALIGN.CENTER, line_spacing=1.22, space_after=4)
            if i < len(boxes) - 1:
                arr = s8.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(bx + 2.28), Inches(2.0), Inches(0.22), Inches(0.26))
                arr.fill.solid()
                arr.fill.fore_color.rgb = C_NAVY
                arr.line.fill.background()

        add_card(
            s8, 0.45, 3.35, 6.05, 3.35, "Kiểm soát cách ly (VMware & Docker)", C_TEAL, TINT_TEAL,
            [
                "• VMware (RUN-01): 1 card host-only VMnet1 (`192.168.239.0/24`); ufw deny 2 chiều; ping/DNS/HTTP/TCP ra ngoài đều thất bại.",
                "• Lab Docker tái lập (`Implement/lab_docker`): mạng `internal: true`, `Ports={}`, `cap_drop: [ALL]`, kiểm cách ly 15/15 đạt.",
            ],
            font_size=14.5, badge_w=4.1, space_after=10,
        )
        add_card(
            s8, 6.83, 3.35, 6.05, 3.35, "Lý do chọn Cowrie 3.1.6", C_BLUE, TINT_BLUE,
            [
                "• Mức tương tác trung bình (`backend = shell`): ghi đủ kết nối, credential, lệnh sau đăng nhập và bản ghi TTY.",
                "• Log JSON lines theo UTC có `session_id` sẵn; chỉ đổi 3 điểm so với mặc định (`forwarding`, Telnet, `userdb.txt`).",
            ],
            font_size=14.5, badge_w=3.2, space_after=10,
        )

        # --- SLIDE 9 (6/15): Pipeline tự động hóa analysis/
        s9 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s9, "Pipeline xử lý và phân tích tự động (analysis/)", 6)
        tbl_sh = s9.shapes.add_table(5, 3, Inches(0.6), Inches(1.25), Inches(12.13), Inches(3.55))
        rows = [
            ["Mô-đun CLI", "Chức năng & Đầu ra chính", "Chốt an toàn & Kiểm chứng"],
            ["analysis.process_run", "Đọc log gốc + nhật ký H.2 → events.csv, sessions.csv, bao_cao_chat_luong.txt", "Kiểm SHA-256 trước khi đọc; chặn ghi data/raw/; tách phiên dò cổng"],
            ["analysis.make_tables", "Sinh bảng O1, O2, O3 (logins/commands), O4, O6 (.csv & .md)", "Ghi metadata đơn vị đếm/nguồn; cắt gốc lệnh ghép/pipe (ISS-07)"],
            ["analysis.classify", "Phân loại B1–B5, trích observable.csv, mapping attack_mapping.md", "Không dùng scenario_id khi gán nhãn; khớp 100% WP-11 trên RUN-01"],
            ["analysis.generate_report", "Tự sinh report/security_report.md đủ 10 phần mẫu H.9 từ results/", "Không gõ tay số liệu; không ghi giờ chạy → tái lập từng byte"],
        ]
        for r_i, r_data in enumerate(rows):
            for c_i, val in enumerate(r_data):
                tbl_sh.table.cell(r_i, c_i).text = val
        style_table(tbl_sh.table, [2.75, 4.75, 4.63], font_size=13.5)

        add_card(
            s9, 0.6, 5.08, 12.13, 1.68, "Kiểm thử tự động & tái lập", C_GREEN, TINT_GREEN,
            [
                "• 40/40 test tự động (`pytest analysis/tests -q`): kiểm fixture độc lập LF/CRLF, tái lập byte, ẩn mật khẩu `tham_khao`, sửa ISS-01→07.",
                "• 40/40 khẳng định số liệu trong báo cáo được kiểm lại tự động bằng `review/tai_hien/kiem_so_bao_cao_cuoi_ky.py` (0 lệch).",
            ],
            font_size=14.5, badge_w=3.2, space_after=6,
        )

        # --- SLIDE 10: Divider 03
        add_section_divider(prs, "03", "Thực nghiệm và Kết quả", "RUN-01 (8 kịch bản / 9 lượt) · O1–O6 · B1–B5 (5/5 hỗn hợp) · ATT&CK v20.1")

        # --- SLIDE 11 (7/15): Thiết lập thực nghiệm RUN-01 (Phần 1)
        s11 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s11, "Thiết lập thực nghiệm RUN-01 – Nhóm kết nối & xác thực", 7)
        t11 = s11.shapes.add_table(6, 4, Inches(0.6), Inches(1.25), Inches(12.13), Inches(3.45))
        r11 = [
            ["Kịch bản", "Hành vi mô phỏng", "Nguồn · Dịch vụ", "Kỳ vọng H.6"],
            ["KB-01 (×2)", "Kết nối rồi ngắt ngay, không đăng nhập", "VM-A & Host · SSH", "B1"],
            ["KB-02", "Đoán mật khẩu: 5 lần sai rồi đúng (2 phiên)", "VM-A · SSH", "B2 (T1110.001)"],
            ["KB-05", "Telnet từ nguồn thứ 2: sai 2, đúng 1, gõ 3 lệnh", "Host · Telnet", "B2 + B3"],
            ["KB-06", "Rải mật khẩu: 1 mật khẩu × 4 username (4 phiên)", "VM-A · SSH", "B2 (T1110.003)"],
            ["KB-09", "Botnet IoT: thử credential mặc định + khám phá", "VM-A · Telnet", "B2 + B3"],
        ]
        for r_i, r_data in enumerate(r11):
            for c_i, val in enumerate(r_data):
                t11.table.cell(r_i, c_i).text = val
        style_table(t11.table, [1.7, 5.43, 2.7, 2.3], font_size=14)

        add_card(
            s11, 0.6, 5.05, 12.13, 1.7, "Đối chiếu nhật ký ↔ log gốc (RUN-01)", C_BLUE, TINT_BLUE,
            [
                "• Nhật ký thử nghiệm 91 dòng UTC (`experiments/nhat_ky_thu_nghiem.csv`) đối chiếu với 121 dòng `cowrie.json`:",
                "  100 `khop` · 26 `khong_co_su_kien_rieng` · 0 `khong_khop` · 13/13 phiên gắn đúng kịch bản.",
            ],
            font_size=14.5, badge_w=4.0, space_after=6,
        )

        # --- SLIDE 12 (8/15): Thiết lập thực nghiệm RUN-01 (Phần 2) & Tái lập
        s12 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s12, "Thiết lập thực nghiệm – Sau đăng nhập, KB-04 & Tái lập", 8)
        t12 = s12.shapes.add_table(5, 4, Inches(0.6), Inches(1.25), Inches(12.13), Inches(3.2))
        r12 = [
            ["Kịch bản", "Hành vi mô phỏng", "Môi trường", "Kỳ vọng H.6"],
            ["KB-03", "Chuỗi 11 lệnh khám phá + 1 lệnh không tồn tại (`nt140_cmd_khong_ton_tai`)", "RUN-01 (VMware)", "B3"],
            ["KB-07", "Bot SSH `exec` không mở PTY, chạy lệnh ghép dấu `;`", "RUN-01 (VMware)", "B3 (exec)"],
            ["KB-08", "Duy trì truy cập & xóa dấu vết (`authorized_keys`, `crontab -`, `history -c`)", "RUN-01 (VMware)", "B5"],
            ["KB-04*", "Chạy `wget` tải tệp văn bản vô hại từ HTTP server nội bộ (78 B)", "Bổ sung Docker", "B4 (T1105)"],
        ]
        for r_i, r_data in enumerate(r12):
            for c_i, val in enumerate(r_data):
                t12.table.cell(r_i, c_i).text = val
        style_table(t12.table, [1.55, 6.23, 2.35, 2.0], font_size=14)

        add_card(
            s12, 0.6, 4.85, 12.13, 1.9, "Kiểm thử tích hợp & tái lập độc lập (WP-09)", C_RED, TINT_RED,
            [
                "• TV3 chạy lại toàn bộ phần nguồn VM-A trên máy khác bằng lab Docker (`RUN-TEST-DOCKER-01`).",
                "• Kết quả so từng kịch bản (`review/tai_hien/so_voi_RUN-01.py`): **0 ô lệch** về số phiên, số sự kiện, lần đăng nhập, danh sách lệnh và thứ tự lệnh.",
            ],
            font_size=15, badge_w=4.4, space_after=8,
        )

        # --- SLIDE 13 (9/15): Kết quả thống kê chính O1-O6
        s13 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s13, "Kết quả thống kê chính (O1–O6, RUN-01)", 9)
        s13.shapes.add_picture(str(chart1), Inches(0.45), Inches(1.22), width=Inches(6.45))
        add_card(
            s13, 7.15, 1.22, 5.65, 2.65, "Số liệu cốt lõi (40/40 khớp)", C_TEAL, TINT_TEAL,
            [
                "• 13 phiên (11 VM-A, 2 Host; 11 SSH, 2 Telnet).",
                "• 19 lần đăng nhập (13 thất bại, 6 thành công).",
                "• 27 lệnh, 121 sự kiện, 6 file TTY, 1 `command.failed`.",
                "• O4 (KB-03): 21 sự kiện, 16,213 s, nhịp 1,41–1,44 s.",
            ],
            font_size=14.5, badge_w=3.2, space_after=6,
        )
        add_card(
            s13, 7.15, 4.1, 5.65, 2.65, "Ý nghĩa phân tích", C_BLUE, TINT_BLUE,
            [
                "• Tách đơn vị đếm làm rõ mẫu tấn công: KB-06 tạo 4 phiên × 1 sai, KB-02 tạo 2 phiên với 5 sai.",
                "• KB-07 thiếu `cowrie.client.size` → dấu hiệu nhận diện bot `exec` tự động.",
                "• O3 sau sửa ISS-07: 16 gốc lệnh, tổng 27 = O1, có cột `compound_count`.",
            ],
            font_size=14.5, badge_w=2.6, space_after=6,
        )

        # --- SLIDE 14 (10/15): Phân loại hành vi H.6 & Lượt hỗn hợp 5/5
        s14 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s14, "Phân loại hành vi (H.6) và Kiểm thử lượt hỗn hợp", 10)
        s14.shapes.add_picture(str(chart2), Inches(0.45), Inches(1.22), width=Inches(6.45))
        add_card(
            s14, 7.15, 1.22, 5.65, 2.5, "Kết quả trên RUN-01 (13/13 đúng)", C_PURPLE, TINT_PURPLE,
            [
                "• Bộ quy tắc B1–B5 (không dùng `scenario_id`) gán đúng toàn bộ 13/13 phiên (0 FP, 0 FN).",
                "• Phân biệt rõ rải mật khẩu (`T1110.003`) với đoán mật khẩu (`T1110.001`) trong cửa sổ 5 phút.",
            ],
            font_size=14.5, badge_w=3.6, space_after=8,
        )
        add_card(
            s14, 7.15, 3.98, 5.65, 2.78, "Lượt hỗn hợp 5 phiên (Docker, 15/12)", C_GREEN, TINT_GREEN,
            [
                "• Chạy 5 phiên đa hành vi + ca bẫy (`HH-01` → `HH-05`): đạt **5/5 đúng**, 0 FP, 0 FN.",
                "• Vượt ca bẫy: `crontab -l` không gán nhầm B5; lệnh thường `pwd`/`echo` không gán nhầm B3.",
                "• Bắt trọn phiên đa nhãn `B3+B4+B5` (`HH-02`) và bot `exec` ghép `&&` (`HH-04`).",
            ],
            font_size=14.5, badge_w=3.9, space_after=6,
        )

        # --- SLIDE 15 (11/15): Observable, ATT&CK v20.1 & Mở rộng KB-04
        s15 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s15, "Observable (H.7), MITRE ATT&CK v20.1 (H.8) & KB-04", 11)
        add_card(
            s15, 0.65, 1.3, 5.9, 5.35, "Observable & ATT&CK v20.1 (RUN-01)", C_PURPLE, TINT_PURPLE,
            [
                "• 41 observable có ngữ cảnh: 2 IP lab, 2 version SSH, 2 HASSH, 14 cặp credential, 20 mẫu lệnh, 1 SHA-256 ghi file `>>`.",
                "• 13 kỹ thuật ATT&CK có căn cứ `raw_ref` (kiểm trực tiếp trên attack.mitre.org v20.1, dùng tactic `Stealth` cho T1070.003).",
                "• 3 kỹ thuật chưa đủ căn cứ để riêng: T1078 (tài khoản giả), T1595 (1 kết nối đơn lẻ), T1105 (KB-04 chưa chạy ở RUN-01).",
            ],
            font_size=15, badge_w=4.1, space_after=10,
        )
        add_card(
            s15, 6.8, 1.3, 5.9, 5.35, "Thực nghiệm bổ sung KB-04 (Docker)", C_ORANGE, TINT_ORANGE,
            [
                "• Chạy `wget http://192.168.239.10:8000/test_kb04.txt` (tệp vô hại 78 B) trong mạng `internal: true`.",
                "• `analysis.classify` phát hiện đúng **`B4` + `T1105 Ingress Tool Transfer`** (`cowrie.json:7`).",
                "• Phát hiện kỹ thuật mới: Cowrie 3.1.6 có cơ chế chống SSRF chặn IP riêng RFC1918 (`Attempt to access blocked network address`) và in lỗi DNS bất thường cho IP số.",
            ],
            font_size=15, badge_w=4.0, space_after=10,
        )

        # --- SLIDE 16: Divider 04
        add_section_divider(prs, "04", "Deception, Giới hạn & Tổng kết", "11 điểm lộ O7 · Thử cải thiện mồi v1 → v2 · Khuyến nghị & Đóng góp")

        # --- SLIDE 17 (12/15): Deception & So sánh v1 vs v2
        s17 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s17, "Điểm lộ Deception (O7) & Cải thiện mồi v1 → v2", 12)
        t17 = s17.shapes.add_table(6, 4, Inches(0.55), Inches(1.2), Inches(12.23), Inches(3.65))
        r17 = [
            ["Điểm lộ", "Mặc định (v1)", "Sau chỉnh cowrie.cfg (v2, Docker)", "Kết quả"],
            ["D9 · Tên máy", "`hostname` trả `svr04`", "Đổi `hostname = app-srv-01`", "Đã khắc phục"],
            ["D2/D5 · SSH", "Banner 9.2p1 vs `ssh -V` 7.9p1", "Chỉnh `ssh_version` khớp 9.2p1 Debian 12", "Đã khắc phục"],
            ["D4 · ifconfig", "IP `192.168.0.1` + MAC multicast", "`internet_facing_ip = 192.168.239.20`", "Khớp IP (MAC còn lộ)"],
            ["D3 / D6", "Thiếu `labuser` ở `/etc/passwd`; `ESC[4h`", "Giống hệt v1 (không có trong `cowrie.cfg`)", "Chưa sửa bằng cfg"],
            ["D1 / D7", "`ps aux` rỗng/cụt cột; `crontab -` không lưu", "Giống hệt v1; JSON chỉ báo 1/27 `command.failed`", "Phải đọc TTY mới thấy"],
        ]
        for r_i, r_data in enumerate(r17):
            for c_i, val in enumerate(r_data):
                t17.table.cell(r_i, c_i).text = val
        style_table(t17.table, [1.85, 3.65, 4.33, 2.4], font_size=13)

        add_card(
            s17, 0.55, 5.1, 12.23, 1.65, "Kết luận về deception & telemetry", C_BLUE, TINT_BLUE,
            [
                "• 10/11 điểm lộ đến từ lệnh 'chạy thành công' nhưng đầu ra mâu thuẫn → đánh giá độ giống thật bắt buộc phải đọc TTY/transcript.",
                "• Chỉ đổi 3 dòng trong `cowrie.cfg` đã khắc phục ngay D9, D2/D5 và phần IP của D4 mà không ảnh hưởng luồng log JSON.",
            ],
            font_size=14.5, badge_w=3.8, space_after=6,
        )

        # --- SLIDE 18 (13/15): Điểm mạnh & Giới hạn
        s18 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s18, "Điểm mạnh và giới hạn của đồ án", 13)
        add_card(
            s18, 0.65, 1.35, 5.85, 5.25, "Điểm mạnh nổi bật", C_GREEN, TINT_GREEN,
            [
                "• Chuỗi tự động hóa khép kín, tái lập từng byte (`process_run` → `make_tables` → `classify` → `generate_report`).",
                "• Kiểm chứng đa tầng: SHA-256, đếm độc lập, đối chiếu 100/26/0/0, tái lập Docker 0 ô lệch, 40/40 test & 40/40 khẳng định khớp.",
                "• Gắn lý thuyết deception với thực nghiệm thật (11 điểm lộ O7 + đối chiếu cải thiện mồi v1 vs v2).",
                "• Đóng hết 7/7 lỗi (`ISS-01` → `ISS-07`), minh bạch ranh giới giữa bằng chứng thật và mục dự kiến.",
            ],
            font_size=15, badge_w=2.8, space_after=10,
        )
        add_card(
            s18, 6.83, 1.35, 5.85, 5.25, "Giới hạn (báo cáo trung thực)", C_RED, TINT_RED,
            [
                "• Dữ liệu lab do nhóm tự tạo (1 lượt chính thức RUN-01), không suy rộng thành xu hướng attacker ngoài Internet.",
                "• Kiểm cách ly VMware là tự kiểm của TV1 (TV3 đọc lại); các mở rộng KB-04, mồi v2 và lượt hỗn hợp chạy trên lab Docker.",
                "• Shell giả lập: các kỹ thuật Execution/Persistence/Stealth phản ánh hành vi phía kết nối, không tác động máy thật.",
                "• Dataset công khai tham khảo giữ ở trạng thái dự kiến (chỉ dùng khi giảng viên đồng ý).",
            ],
            font_size=15, badge_w=3.5, space_after=10,
        )

        # --- SLIDE 19 (14/15): Khuyến nghị phòng vệ
        s19 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s19, "Khuyến nghị phòng vệ (gắn với hành vi đã quan sát)", 14)
        recs = [
            ("B2 · Đoán & Rải mật khẩu (T1110.x)", C_ORANGE, TINT_ORANGE, [
                "• Tắt đăng nhập SSH bằng mật khẩu, chuyển sang xác thực khóa.",
                "• Tắt Telnet; đổi mật khẩu mặc định trước khi đưa thiết bị vào mạng.",
                "• Cảnh báo nhiều `login.failed` theo mẫu 1 mật khẩu/nhiều user (rải) hoặc nhiều mật khẩu/1 user (đoán).",
            ]),
            ("B3 · Trinh sát & Bot exec (KB-03, KB-07)", C_BLUE, TINT_BLUE, [
                "• Ghi log và cảnh báo khi phiên mới chạy liền chuỗi lệnh khám phá (`whoami`, `id`, `uname`, `cat /etc/passwd`).",
                "• Theo dõi đặc biệt các phiên SSH thực thi lệnh nhưng không mở PTY (`exec` tự động).",
            ]),
            ("B5 · Bám trụ & Xóa dấu vết (KB-08)", C_RED, TINT_RED, [
                "• Giám sát toàn vẹn `~/.ssh/authorized_keys` (T1098.004) và `crontab` (T1053.003).",
                "• Đẩy log lệnh ra máy chủ tập trung để `history -c` / xóa `.bash_history` cục bộ không xóa được dấu vết.",
            ]),
        ]
        for i, (b_title, col, tint, blts) in enumerate(recs):
            add_card(s19, 0.6 + i * 4.12, 1.4, 3.88, 5.2, b_title, col, tint, blts, font_size=14.5, badge_w=3.6, space_after=10)

        # --- SLIDE 20 (15/15): Đóng góp 4 thành viên & Cảm ơn
        s20 = prs.slides.add_slide(prs.slide_layouts[6])
        add_chrome(s20, "Đóng góp 4 thành viên & Tổng kết", 15)
        t20 = s20.shapes.add_table(5, 3, Inches(0.55), Inches(1.18), Inches(12.23), Inches(3.6))
        r20 = [
            ["Thành viên", "Đóng góp chính", "Minh chứng tiêu biểu"],
            ["TV1 – Lab & Thu thập", "Chọn công cụ, dựng lab VMware, cấu hình Cowrie, smoke test, tự kiểm cách ly, chạy RUN-01", "Implement/lab/, data/raw/RUN-01/, report/TV1_bao_cao_cuoi_ky.md"],
            ["TV2 – Xử lý & Tự động hóa", "Hợp đồng dữ liệu, process_run, make_tables, classify, generate_report (40 test), mở rộng KB-04, mồi v2, lượt hỗn hợp 5/5 & slide", "analysis/, report/security_report.md, report/TV2_bao_cao_cuoi_ky.md, Slide .pptx"],
            ["TV3 – Kiểm chứng & Deception", "Review & đóng 7 issues, lab Docker tái lập (0 ô lệch), đếm độc lập 40/40, ghi chú deception & 11 điểm lộ O7", "review/, Implement/lab_docker/, results/RUN-01/diem_lo.md"],
            ["TV4 – Kịch bản & Phân tích", "Câu hỏi & kịch bản KB-01→09, quy ước nhật ký, nhận xét RUN-01, quy tắc B1–B5/observable/ATT&CK, ghép báo cáo cuối kỳ", "docs/03_kich_ban_thu_nghiem.md, results/RUN-01/nhan_xet.md, report/bao_cao_cuoi_ky.md"],
        ]
        for r_i, r_data in enumerate(r20):
            for c_i, val in enumerate(r_data):
                t20.table.cell(r_i, c_i).text = val
        style_table(t20.table, [2.5, 5.73, 4.0], font_size=12.5)

        add_rect(s20, 0.55, 5.02, 12.23, 1.75, fill=C_NAVY, radius=True)
        add_textbox(s20, 0.85, 5.2, 11.6, 1.4, [
            ("Xin cảm ơn Thầy/Cô và các bạn đã lắng nghe!", 26, True, C_WHITE),
            ("Câu hỏi và thảo luận  ·  NT140 – An toàn mạng (UIT) · Đề tài 13: Honeypot", 15, False, C_SKY),
        ], align=PP_ALIGN.CENTER, line_spacing=1.35, space_after=6)

        OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
        prs.save(str(OUT_PPTX))
    return OUT_PPTX


if __name__ == "__main__":
    out = build_deck()
    print(f"Đã sinh slide: {out}")
