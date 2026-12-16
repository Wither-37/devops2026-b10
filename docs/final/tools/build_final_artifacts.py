from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor as DocxRGBColor
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parents[3]
FINAL = ROOT / "docs" / "final"
OUTPUT = FINAL / "output"
ASSETS = FINAL / "assets"
REPORT_MD = FINAL / "期末项目报告.md"

NAVY = "0B1020"
INK = "172033"
BLUE = "2563EB"
CYAN = "0F9D8A"
LIGHT = "F4F7FB"
MUTED = "64748B"
AMBER = "D97706"
RED = "DC2626"
GREEN = "16A34A"


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=80, start=100, bottom=80, end=100) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for margin, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{margin}"))
        if node is None:
            node = OxmlElement(f"w:{margin}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_run_font(run, name="Microsoft YaHei", size=10.5, color=INK, bold=None) -> None:
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.font.color.rgb = DocxRGBColor.from_string(color)
    if bold is not None:
        run.bold = bold


def add_page_field(paragraph) -> None:
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    fld_char1 = OxmlElement("w:fldChar")
    fld_char1.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = " PAGE "
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "end")
    run._r.extend([fld_char1, instr_text, fld_char2])
    set_run_font(run, size=8, color=MUTED)


def add_md_runs(paragraph, text: str, size=9.5, color=INK) -> None:
    text = re.sub(r"\[([^]]+)\]\(([^)]+)\)", r"\1（\2）", text)
    pieces = re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", text)
    for piece in pieces:
        if not piece:
            continue
        if piece.startswith("**") and piece.endswith("**"):
            run = paragraph.add_run(piece[2:-2])
            set_run_font(run, size=size, color=color, bold=True)
        elif piece.startswith("`") and piece.endswith("`"):
            run = paragraph.add_run(piece[1:-1])
            set_run_font(run, name="Microsoft YaHei", size=size - 0.3, color=BLUE)
        else:
            run = paragraph.add_run(piece)
            set_run_font(run, size=size, color=color)


def create_architecture_image(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    canvas = Image.new("RGB", (1700, 470), "white")
    draw = ImageDraw.Draw(canvas)
    font_path = r"C:\Windows\Fonts\msyh.ttc"
    bold_path = r"C:\Windows\Fonts\msyhbd.ttc"
    title_font = ImageFont.truetype(bold_path, 34)
    body_font = ImageFont.truetype(font_path, 25)
    small_font = ImageFont.truetype(font_path, 20)
    draw.text((35, 22), "四服务五阶段流水线与可追溯证据链", fill="#172033", font=title_font)
    labels = [
        ("项目请求", "base / target\n候选环境"),
        ("DRAFT", "构建候选\n真实运行"),
        ("BuildChecker", "全量依赖\n检查"),
        ("EChecker", "跨提交\n增量检查"),
        ("MDFixer", "补丁生成\n验证回滚"),
        ("复验", "MISSING 清零\n结果归档"),
    ]
    colors = ["#E8EEF9", "#DCEAFE", "#DDF7F2", "#FDF0D5", "#FCE7F3", "#DCFCE7"]
    x_positions = [35, 300, 565, 830, 1095, 1360]
    for idx, ((title, detail), x) in enumerate(zip(labels, x_positions)):
        draw.rounded_rectangle((x, 120, x + 220, 285), radius=20, fill=colors[idx], outline="#94A3B8", width=3)
        tw = draw.textbbox((0, 0), title, font=body_font)[2]
        draw.text((x + (220 - tw) / 2, 147), title, fill="#0B1020", font=body_font)
        lines = detail.splitlines()
        for li, line in enumerate(lines):
            lw = draw.textbbox((0, 0), line, font=small_font)[2]
            draw.text((x + (220 - lw) / 2, 205 + li * 30), line, fill="#475569", font=small_font)
        if idx < len(labels) - 1:
            draw.line((x + 224, 202, x_positions[idx + 1] - 10, 202), fill="#2563EB", width=6)
            draw.polygon([(x_positions[idx + 1] - 10, 192), (x_positions[idx + 1], 202), (x_positions[idx + 1] - 10, 212)], fill="#2563EB")
    draw.rounded_rectangle((240, 340, 1460, 430), radius=18, fill="#0B1020")
    evidence = "job_id / trace_id  ·  commit SHA  ·  artifact URI  ·  byte size  ·  SHA-256  ·  status"
    ew = draw.textbbox((0, 0), evidence, font=body_font)[2]
    draw.text(((1700 - ew) / 2, 370), evidence, fill="white", font=body_font)
    canvas.save(path)


def configure_document(doc: Document) -> None:
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.2)
    section.bottom_margin = Cm(1.7)
    section.left_margin = Cm(2.0)
    section.right_margin = Cm(2.0)
    section.header_distance = Cm(0.7)
    section.footer_distance = Cm(0.7)

    doc.settings.element.find(qn("w:themeFontLang")).set(qn("w:eastAsia"), "zh-CN")
    doc.styles.element.find("w:docDefaults/w:rPrDefault/w:rPr/w:lang",
                            doc.styles.element.nsmap).set(qn("w:eastAsia"), "zh-CN")
    normal = doc.styles["Normal"]
    normal.font.name = "Microsoft YaHei"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    normal.font.size = Pt(9.5)
    normal.paragraph_format.space_after = Pt(3)
    normal.paragraph_format.line_spacing = Pt(16)

    for name, size, color in (("Title", 26, NAVY), ("Heading 1", 17, BLUE), ("Heading 2", 13, NAVY), ("Heading 3", 11, CYAN)):
        style = doc.styles[name]
        style.font.name = "Microsoft YaHei"
        fonts = style._element.rPr.rFonts
        # Word prioritizes theme bindings over explicit font names.
        for attr in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
            fonts.attrib.pop(qn("w:" + attr), None)
        fonts.set(qn("w:eastAsia"), "Microsoft YaHei")
        style.paragraph_format.line_spacing = 1.0
        style.font.size = Pt(size)
        style.font.color.rgb = DocxRGBColor.from_string(color)
        style.font.bold = True
        style.paragraph_format.keep_with_next = True
        style.paragraph_format.space_before = Pt(8 if name != "Title" else 0)
        style.paragraph_format.space_after = Pt(4)

    if "Code Block" not in [s.name for s in doc.styles]:
        code = doc.styles.add_style("Code Block", WD_STYLE_TYPE.PARAGRAPH)
        code.font.name = "Consolas"
        code.font.size = Pt(8)
        code.paragraph_format.left_indent = Cm(0.4)
        code.paragraph_format.right_indent = Cm(0.4)
        code.paragraph_format.space_before = Pt(2)
        code.paragraph_format.space_after = Pt(4)

    header = section.header.paragraphs[0]
    header.text = "NANJING UNIVERSITY  /  DEVOPS 2026  /  B10"
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for run in header.runs:
        set_run_font(run, size=7.5, color=MUTED)
    add_page_field(section.footer.paragraphs[0])


def add_cover(doc: Document, members: list[str]) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(60)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run("DEVOPS 2026 / FINAL PROJECT")
    set_run_font(run, size=11, color=CYAN, bold=True)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(32)
    p.paragraph_format.line_spacing = Pt(43)
    p.paragraph_format.space_after = Pt(12)
    run = p.add_run("构建依赖自动诊断、修复\n与质量门禁")
    set_run_font(run, size=29, color=NAVY, bold=True)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    run = p.add_run("从可重复构建到四服务 E2E、可观测性与故障恢复")
    set_run_font(run, size=14, color=MUTED)

    p.paragraph_format.line_spacing = Pt(23)
    p.paragraph_format.space_after = Pt(30)
    table = doc.add_table(rows=5, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    table.columns[0].width = Cm(3.1)
    table.columns[1].width = Cm(13.7)
    for row in table.rows:
        row.cells[0].width = Cm(3.1)
        row.cells[1].width = Cm(13.7)
    values = [
        ("课程", "DevOps，2026 年秋季学期"),
        ("小组", "B10，配对组 A10-B10"),
        ("成员", "\n".join("　　".join(members[i:i + 2]) for i in range(0, len(members), 2))),
        ("仓库", "git.nju.edu.cn/devops2026/devops2026\ngithub.com/Wither-37/devops2026-e7-b10"),
        ("报告状态", "2026 年 12 月 16 日提交候选，尚未发布 RC"),
    ]
    for row, (key, value) in zip(table.rows, values):
        row.cells[0].text = key
        row.cells[1].text = value
        for cell in row.cells:
            set_cell_margins(cell, 100, 120, 100, 120)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for para in cell.paragraphs:
                for run in para.runs:
                    set_run_font(run, size=10.2, color=INK, bold=(cell._tc is row.cells[0]._tc))
        set_cell_shading(row.cells[0], "E8EEF9")

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(38)
    run = p.add_run("2026 年 12 月  ·  南京大学鼓楼校区")
    set_run_font(run, size=10, color=MUTED)
    p.add_run().add_break(WD_BREAK.PAGE)



def add_table(doc: Document, rows: list[list[str]]) -> None:
    if not rows:
        return
    width = max(len(row) for row in rows)
    table = doc.add_table(rows=len(rows), cols=width)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    table.autofit = False
    sizes = ([3.3, 4.1, 4.2, 5.4] if width == 4 else [3.9, 6.5, 6.6])
    for col, cm in zip(table.columns, sizes):
        col.width = Cm(cm)
    for ri, row in enumerate(rows):
        for ci in range(width):
            cell = table.cell(ri, ci)
            cell.width = Cm(sizes[ci])
            cell.text = row[ci].replace("`","") if ci < len(row) else ""
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell)
            if ri == 0:
                set_cell_shading(cell, NAVY)
            elif ri % 2 == 0:
                set_cell_shading(cell, "F2F6FB")
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after = Pt(0)
                for run in paragraph.runs:
                    set_run_font(run, size=8.5 if width >= 4 else 9.0, color="FFFFFF" if ri == 0 else INK, bold=(ri == 0))
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def build_report() -> Path:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    architecture = ASSETS / "architecture.png"
    create_architecture_image(architecture)
    doc = Document()
    configure_document(doc)
    lines = REPORT_MD.read_text(encoding="utf-8").splitlines()
    members = next(line for line in lines if line.startswith("**成员：**")).removeprefix("**成员：**").strip()
    add_cover(doc, members.split("、"))
    start = next(i for i, line in enumerate(lines) if line.strip() == "## 摘要")
    i = start
    while i < len(lines):
        line = lines[i].rstrip()
        if not line:
            i += 1
            continue
        if line.startswith("```"):
            language = line[3:].strip()
            block = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                block.append(lines[i])
                i += 1
            if language == "mermaid":
                doc.add_picture(str(architecture), width=Cm(16.6))
                doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
                doc.paragraphs[-1].paragraph_format.line_spacing = 1.0
                caption = doc.add_paragraph("图 1  四服务五阶段流水线与证据链")
                caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
                for run in caption.runs:
                    set_run_font(run, size=8, color=MUTED)
            else:
                p = doc.add_paragraph(style="Code Block")
                p.paragraph_format.keep_together = True
                p.paragraph_format.line_spacing = Pt(13)
                set_cell = OxmlElement("w:shd")
                set_cell.set(qn("w:fill"), "F3F6FA")
                p._p.get_or_add_pPr().append(set_cell)
                run = p.add_run("\n".join(block))
                set_run_font(run, name="Consolas", size=8.5, color=INK)
            i += 1
            continue
        if line.startswith("|") and i + 1 < len(lines) and re.match(r"^\|?[\s:|-]+\|", lines[i + 1]):
            table_lines = [line]
            i += 1
            while i < len(lines) and lines[i].startswith("|"):
                table_lines.append(lines[i])
                i += 1
            parsed = []
            for idx, table_line in enumerate(table_lines):
                if idx == 1:
                    continue
                parsed.append([cell.strip() for cell in table_line.strip().strip("|").split("|")])
            add_table(doc, parsed)
            continue
        if line.startswith("### "):
            h = doc.add_heading(line[4:].strip(), level=2)
            if line.startswith(("### 2.4", "### 3.3")):
                h.paragraph_format.page_break_before = True
        elif line.startswith("## "):
            title = line[3:].strip()
            level = 1 if re.match(r"^\d+\.", title) or title in {"摘要", "参考与证据索引"} else 2
            heading = doc.add_heading(title, level=level)
            if title.startswith(("2.", "4.", "5.", "6.", "8.", "9.")):
                heading.paragraph_format.page_break_before = True
        elif re.match(r"^\d+\. ", line):
            p = doc.add_paragraph(style="List Number")
            add_md_runs(p, re.sub(r"^\d+\. ", "", line), size=9.4)
        elif line.startswith("- "):
            p = doc.add_paragraph(style="List Bullet")
            add_md_runs(p, line[2:], size=9.4)
        elif line.startswith("> "):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.5)
            p.paragraph_format.right_indent = Cm(0.5)
            add_md_runs(p, line[2:], size=9, color=AMBER)
        else:
            p = doc.add_paragraph()
            p.paragraph_format.first_line_indent = Cm(0.5)
            p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            add_md_runs(p, line, size=10.5)
        i += 1

    properties = doc.core_properties
    properties.title = "B10 DevOps 期末项目报告"
    properties.subject = "构建依赖自动诊断、修复与质量门禁"
    properties.author = "B10"
    path = OUTPUT / "B10_DevOps期末项目报告.docx"
    doc.save(path)
    return path



if __name__ == "__main__":
    print(build_report())
