from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


BASE_DIR = Path(__file__).resolve().parents[1]
SOURCE = BASE_DIR / "面向AI生图的多智能体协作科研自助系统-架构设计文档.md"
OUTPUT = BASE_DIR / "面向AI生图的多智能体协作科研自助系统-架构设计文档.docx"

DOC_TITLE = "面向 AI 生图的多智能体协作科研自助系统"
DOC_SUBTITLE = "架构设计文档"

BLUE = RGBColor(46, 116, 181)
DARK_BLUE = RGBColor(31, 77, 120)
INK = RGBColor(20, 31, 43)
MUTED = RGBColor(91, 103, 112)
LIGHT_FILL = "F2F4F7"
CODE_FILL = "F6F8FA"
BORDER = "D9E2EC"


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, v in {"top": top, "start": start, "bottom": bottom, "end": end}.items():
        node = tc_mar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def set_table_borders(table, color=BORDER, size="6") -> None:
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = f"w:{edge}"
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), size)
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)


def set_table_width(table, width_dxa=9360, indent_dxa=120) -> None:
    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.first_child_found_in("w:tblW")
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(width_dxa))
    tbl_w.set(qn("w:type"), "dxa")

    tbl_ind = tbl_pr.first_child_found_in("w:tblInd")
    if tbl_ind is None:
        tbl_ind = OxmlElement("w:tblInd")
        tbl_pr.append(tbl_ind)
    tbl_ind.set(qn("w:w"), str(indent_dxa))
    tbl_ind.set(qn("w:type"), "dxa")

    layout = tbl_pr.first_child_found_in("w:tblLayout")
    if layout is None:
        layout = OxmlElement("w:tblLayout")
        tbl_pr.append(layout)
    layout.set(qn("w:type"), "fixed")


def set_paragraph_border_bottom(paragraph, color="2E74B5", size="10", space="8") -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    p_bdr = p_pr.find(qn("w:pBdr"))
    if p_bdr is None:
        p_bdr = OxmlElement("w:pBdr")
        p_pr.append(p_bdr)
    bottom = p_bdr.find(qn("w:bottom"))
    if bottom is None:
        bottom = OxmlElement("w:bottom")
        p_bdr.append(bottom)
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), size)
    bottom.set(qn("w:space"), space)
    bottom.set(qn("w:color"), color)


def set_run_font(run, name="Calibri", east_asia="Microsoft YaHei", size=None, color=None, bold=None, italic=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:ascii"), name)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), name)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), east_asia)
    if size is not None:
        run.font.size = Pt(size)
    if color is not None:
        run.font.color.rgb = color
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def configure_document(doc: Document) -> None:
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    normal.font.size = Pt(11)
    normal.font.color.rgb = INK
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.10

    for style_name, size, color, before, after in [
        ("Heading 1", 16, BLUE, 16, 8),
        ("Heading 2", 13, BLUE, 12, 6),
        ("Heading 3", 12, DARK_BLUE, 8, 4),
    ]:
        style = styles[style_name]
        style.font.name = "Calibri"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
        style.font.size = Pt(size)
        style.font.color.rgb = color
        style.font.bold = True
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.line_spacing = 1.10
        style.paragraph_format.keep_with_next = True

    for style_name in ("List Bullet", "List Number"):
        style = styles[style_name]
        style.font.name = "Calibri"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
        style.font.size = Pt(11)
        style.paragraph_format.space_after = Pt(8)
        style.paragraph_format.line_spacing = 1.167


def add_header_footer(doc: Document) -> None:
    section = doc.sections[0]
    header = section.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    header.paragraph_format.space_after = Pt(0)
    run = header.add_run("架构设计文档 | AI 生图多智能体协作系统")
    set_run_font(run, size=9, color=MUTED)

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.paragraph_format.space_after = Pt(0)
    run = footer.add_run("第 ")
    set_run_font(run, size=9, color=MUTED)
    add_field(footer, "PAGE")
    run = footer.add_run(" 页")
    set_run_font(run, size=9, color=MUTED)


def add_field(paragraph, field_code: str) -> None:
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = field_code
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "1"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_sep)
    run._r.append(text)
    run._r.append(fld_end)


def add_cover(doc: Document) -> None:
    for _ in range(2):
        doc.add_paragraph()

    kicker = doc.add_paragraph()
    kicker.alignment = WD_ALIGN_PARAGRAPH.LEFT
    kicker.paragraph_format.space_after = Pt(8)
    run = kicker.add_run("SYSTEM ARCHITECTURE DESIGN")
    set_run_font(run, size=10, color=BLUE, bold=True)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    title.paragraph_format.space_after = Pt(4)
    run = title.add_run(DOC_TITLE)
    set_run_font(run, size=24, color=INK, bold=True)

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.LEFT
    subtitle.paragraph_format.space_after = Pt(18)
    run = subtitle.add_run(DOC_SUBTITLE)
    set_run_font(run, size=15, color=MUTED)

    meta_rows = [
        ("项目类型", "本地 AI 图像生成、参考图学习与科研自助系统原型"),
        ("技术栈", "FastAPI / Diffusers / Transformers / Vue 3 / Element Plus"),
        ("代码位置", str(BASE_DIR)),
        ("生成日期", datetime.now().strftime("%Y-%m-%d")),
    ]
    for label, value in meta_rows:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(2)
        label_run = p.add_run(f"{label}: ")
        set_run_font(label_run, size=10.5, color=INK, bold=True)
        value_run = p.add_run(value)
        set_run_font(value_run, size=10.5, color=INK)

    rule = doc.add_paragraph()
    set_paragraph_border_bottom(rule)
    rule.paragraph_format.space_after = Pt(16)

    lead = doc.add_paragraph()
    lead.paragraph_format.space_after = Pt(10)
    run = lead.add_run(
        "本文档基于当前工程项目代码生成，描述系统的总体架构、多智能体职责、核心流程、"
        "数据存储、API、运行环境与后续科研扩展方向。"
    )
    set_run_font(run, size=11.5, color=INK)

    doc.add_page_break()


def add_toc(doc: Document, headings: list[tuple[int, str]]) -> None:
    p = doc.add_paragraph("目录", style="Heading 1")
    p.paragraph_format.keep_with_next = False
    for level, text in headings:
        if level > 2:
            continue
        para = doc.add_paragraph()
        para.paragraph_format.left_indent = Inches(0.22 if level == 2 else 0)
        para.paragraph_format.space_after = Pt(2)
        run = para.add_run(text)
        set_run_font(run, size=10.5 if level == 2 else 11, color=INK, bold=(level == 1))
    doc.add_page_break()


def add_inline_code(paragraph, text: str) -> None:
    parts = re.split(r"(`[^`]+`)", text)
    for part in parts:
        if not part:
            continue
        if part.startswith("`") and part.endswith("`"):
            run = paragraph.add_run(part[1:-1])
            set_run_font(run, name="Courier New", east_asia="Microsoft YaHei", size=10, color=DARK_BLUE)
        else:
            run = paragraph.add_run(part)
            set_run_font(run, size=11, color=INK)


def add_code_block(doc: Document, code: str, language: str = "") -> None:
    label = "代码块" if language != "mermaid" else "流程图描述（Mermaid 源码）"
    caption = doc.add_paragraph()
    caption.paragraph_format.space_before = Pt(4)
    caption.paragraph_format.space_after = Pt(3)
    run = caption.add_run(label)
    set_run_font(run, size=9.5, color=MUTED, bold=True)

    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    set_table_width(table)
    set_table_borders(table, color="E1E7EF", size="4")
    cell = table.cell(0, 0)
    set_cell_shading(cell, CODE_FILL)
    set_cell_margins(cell, top=120, bottom=120, start=160, end=160)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    for i, line in enumerate(code.rstrip().splitlines()):
        if i:
            p.add_run().add_break()
        run = p.add_run(line)
        set_run_font(run, name="Courier New", east_asia="Microsoft YaHei", size=8.5, color=INK)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(4)


def parse_table(lines: list[str], start: int) -> tuple[list[list[str]], int]:
    rows: list[list[str]] = []
    i = start
    while i < len(lines) and lines[i].strip().startswith("|") and lines[i].strip().endswith("|"):
        row = [cell.strip() for cell in lines[i].strip().strip("|").split("|")]
        rows.append(row)
        i += 1
    if len(rows) >= 2 and all(re.fullmatch(r":?-{3,}:?", cell.replace(" ", "")) for cell in rows[1]):
        rows.pop(1)
    return rows, i


def add_markdown_table(doc: Document, rows: list[list[str]]) -> None:
    if not rows:
        return
    col_count = max(len(row) for row in rows)
    table = doc.add_table(rows=len(rows), cols=col_count)
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    set_table_width(table)
    set_table_borders(table)

    usable_width = 6.5
    for row_idx, row in enumerate(rows):
        for col_idx in range(col_count):
            cell = table.cell(row_idx, col_idx)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell)
            if row_idx == 0:
                set_cell_shading(cell, LIGHT_FILL)
            text = row[col_idx] if col_idx < len(row) else ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            if row_idx == 0:
                run = p.add_run(text)
                set_run_font(run, size=9.5, color=INK, bold=True)
            else:
                add_inline_code(p, text)
                for run in p.runs:
                    run.font.size = Pt(9.2)
            cell.width = Inches(usable_width / col_count)

    after = doc.add_paragraph()
    after.paragraph_format.space_after = Pt(6)


def add_paragraph_from_markdown(doc: Document, line: str) -> None:
    stripped = line.strip()
    if not stripped:
        return

    bullet_match = re.match(r"^- (.+)", stripped)
    number_match = re.match(r"^\d+\. (.+)", stripped)
    if bullet_match:
        p = doc.add_paragraph(style="List Bullet")
        add_inline_code(p, bullet_match.group(1))
        return
    if number_match:
        p = doc.add_paragraph(style="List Number")
        add_inline_code(p, number_match.group(1))
        return

    p = doc.add_paragraph()
    add_inline_code(p, stripped)


def build_docx() -> Path:
    markdown = SOURCE.read_text(encoding="utf-8")
    lines = markdown.splitlines()
    headings: list[tuple[int, str]] = []
    for line in lines:
        match = re.match(r"^(#{1,3})\s+(.+)$", line)
        if match:
            level = len(match.group(1))
            title = match.group(2).strip()
            if not title.startswith("面向 AI 生图"):
                headings.append((level, title))

    doc = Document()
    configure_document(doc)
    add_header_footer(doc)
    add_cover(doc)
    add_toc(doc, headings)

    in_code = False
    code_language = ""
    code_lines: list[str] = []
    i = 0
    skip_title = True
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if stripped.startswith("```"):
            if not in_code:
                in_code = True
                code_language = stripped.strip("`").strip()
                code_lines = []
            else:
                add_code_block(doc, "\n".join(code_lines), code_language)
                in_code = False
                code_language = ""
                code_lines = []
            i += 1
            continue

        if in_code:
            code_lines.append(line)
            i += 1
            continue

        heading_match = re.match(r"^(#{1,3})\s+(.+)$", line)
        if heading_match:
            level = len(heading_match.group(1))
            title = heading_match.group(2).strip()
            if level == 1 and skip_title:
                skip_title = False
                i += 1
                continue
            style = "Heading 1" if level == 2 else "Heading 2" if level == 3 else "Heading 3"
            doc.add_paragraph(title, style=style)
            i += 1
            continue

        if stripped.startswith("|") and stripped.endswith("|"):
            rows, next_i = parse_table(lines, i)
            add_markdown_table(doc, rows)
            i = next_i
            continue

        add_paragraph_from_markdown(doc, line)
        i += 1

    doc.core_properties.title = DOC_TITLE
    doc.core_properties.subject = DOC_SUBTITLE
    doc.core_properties.author = "Codex"
    doc.core_properties.keywords = "AI生图,多智能体,架构设计,科研自助系统"
    doc.save(OUTPUT)
    return OUTPUT


if __name__ == "__main__":
    print(build_docx())
