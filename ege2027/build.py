"""Сборка DOCX (Palatino Linotype) и PDF (через LibreOffice, шрифт P052) для двух версий варианта."""
import os
import re
import shutil
import subprocess
import sys

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

import content as C
import figures
from genetic_code import BASES, CODE

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")
OUT = os.path.join(HERE, "out")
FONT = "Palatino Linotype"
TG_URL = "https://t.me/lizchenbio"
ACCENT = RGBColor(0x1F, 0x4E, 0x8C)
GREY = RGBColor(0x55, 0x55, 0x55)
TOKEN = re.compile(r"(\*\*.+?\*\*|//.+?//|\^.+?\^|~.+?~)")


# ------------------------------------------------------------------ низкоуровневые помощники
def set_run_font(run, size=None, bold=None, italic=None, color=None):
    run.font.name = FONT
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), FONT)
    if size:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color is not None:
        run.font.color.rgb = color
    return run


def add_rich(par, text, size=None, bold=False, italic=False, color=None):
    for part in TOKEN.split(text):
        if not part:
            continue
        b, i, sup, sub = bold, italic, False, False
        if part.startswith("**"):
            part, b = part[2:-2], True
        elif part.startswith("//"):
            part, i = part[2:-2], True
        elif part.startswith("^"):
            part, sup = part[1:-1], True
        elif part.startswith("~"):
            part, sub = part[1:-1], True
        r = set_run_font(par.add_run(part), size=size, bold=b, italic=i, color=color)
        if sup:
            r.font.superscript = True
        if sub:
            r.font.subscript = True
    return par


def para(container, text="", align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=None, bold=False, italic=False,
         color=None, before=0, after=4, keep=False, indent=None, first=None):
    p = container.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.keep_with_next = keep
    if indent is not None:
        pf.left_indent = Cm(indent)
    if first is not None:
        pf.first_line_indent = Cm(first)
    if text:
        add_rich(p, text, size=size, bold=bold, italic=italic, color=color)
    return p


def cell_borders(cell, **edges):
    tcpr = cell._tc.get_or_add_tcPr()
    b = tcpr.find(qn("w:tcBorders"))
    if b is None:
        b = OxmlElement("w:tcBorders")
        tcpr.append(b)
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{edge}")
        val = edges.get(edge, edges.get("all", "nil"))
        el.set(qn("w:val"), val)
        if val != "nil":
            el.set(qn("w:sz"), "8")
            el.set(qn("w:color"), "000000")
        b.append(el)


def cell_shade(cell, fill):
    tcpr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), fill)
    tcpr.append(sh)


def set_widths(table, widths):
    table.autofit = False
    tbl = table._tbl
    tblpr = tbl.tblPr
    tw = tblpr.find(qn("w:tblW"))
    if tw is None:
        tw = OxmlElement("w:tblW")
        tblpr.append(tw)
    tw.set(qn("w:type"), "dxa")
    tw.set(qn("w:w"), str(int(sum(widths) * 567)))
    lay = OxmlElement("w:tblLayout")
    lay.set(qn("w:type"), "fixed")
    tblpr.append(lay)
    grid = tbl.tblGrid
    for i, gc in enumerate(grid.findall(qn("w:gridCol"))):
        if i < len(widths):
            gc.set(qn("w:w"), str(int(widths[i] * 567)))
    for row in table.rows:
        for i, w in enumerate(widths):
            if i < len(row.cells):
                row.cells[i].width = Cm(w)


def keep_table(table):
    for row in table.rows[:-1]:
        for c in row.cells:
            for p in c.paragraphs:
                p.paragraph_format.keep_with_next = True


def no_split(row):
    trpr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:cantSplit")
    trpr.append(el)


def cell_text(cell, text, bold=False, align=WD_ALIGN_PARAGRAPH.LEFT, size=10.5, italic=False):
    cell.text = ""
    lines = text.split("\n")
    for k, line in enumerate(lines):
        p = cell.paragraphs[0] if k == 0 else cell.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.space_before = Pt(1)
        add_rich(p, line, size=size, bold=bold, italic=italic)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def add_hyperlink(par, url, text, part, size=None, bold=False):
    r_id = part.relate_to(url, RT.HYPERLINK, is_external=True)
    h = OxmlElement("w:hyperlink")
    h.set(qn("r:id"), r_id)
    r = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    fonts = OxmlElement("w:rFonts")
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        fonts.set(qn(attr), FONT)
    rpr.append(fonts)
    if bold:
        rpr.append(OxmlElement("w:b"))
    col = OxmlElement("w:color")
    col.set(qn("w:val"), "1F5FAF")
    rpr.append(col)
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    rpr.append(u)
    if size:
        sz = OxmlElement("w:sz")
        sz.set(qn("w:val"), str(int(size * 2)))
        rpr.append(sz)
    r.append(rpr)
    t = OxmlElement("w:t")
    t.text = text
    t.set(qn("xml:space"), "preserve")
    r.append(t)
    h.append(r)
    par._p.append(h)


def add_field(par, instr, size=9):
    r = set_run_font(par.add_run(), size=size, color=GREY)
    for kind, txt in (("begin", None), (None, instr), ("separate", None), (None, "1"), ("end", None)):
        if kind:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), kind)
            r._element.append(el)
        elif txt == instr:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = f" {instr} "
            r._element.append(el)
        else:
            el = OxmlElement("w:t")
            el.text = txt
            r._element.append(el)


def bottom_rule(par, color="1F4E8C", sz="10"):
    ppr = par._p.get_or_add_pPr()
    bdr = OxmlElement("w:pBdr")
    b = OxmlElement("w:bottom")
    b.set(qn("w:val"), "single")
    b.set(qn("w:sz"), sz)
    b.set(qn("w:space"), "1")
    b.set(qn("w:color"), color)
    bdr.append(b)
    ppr.append(bdr)


def top_rule(par, color="1F4E8C", sz="6"):
    ppr = par._p.get_or_add_pPr()
    bdr = OxmlElement("w:pBdr")
    b = OxmlElement("w:top")
    b.set(qn("w:val"), "single")
    b.set(qn("w:sz"), sz)
    b.set(qn("w:space"), "1")
    b.set(qn("w:color"), color)
    bdr.append(b)
    ppr.append(bdr)


def run_box(run, fill="DCE8F5"):
    rpr = run._element.get_or_add_rPr()
    bdr = OxmlElement("w:bdr")
    bdr.set(qn("w:val"), "single")
    bdr.set(qn("w:sz"), "8")
    bdr.set(qn("w:space"), "0")
    bdr.set(qn("w:color"), "1F4E8C")
    rpr.append(bdr)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    rpr.append(shd)


# ------------------------------------------------------------------ колонтитулы и стили
def setup(doc):
    st = doc.styles["Normal"]
    st.font.name = FONT
    st.font.size = Pt(11)
    rpr = st.element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.insert(0, rf)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(attr), FONT)
    st.paragraph_format.line_spacing = 1.08
    lang = OxmlElement("w:lang")
    lang.set(qn("w:val"), "ru-RU")
    rpr.append(lang)

    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.0)
    sec.top_margin = Cm(2.4)
    sec.bottom_margin = Cm(2.0)
    sec.header_distance = Cm(0.8)
    sec.footer_distance = Cm(0.8)

    hdr = sec.header
    hp = hdr.paragraphs[0]
    tbl = hdr.add_table(rows=1, cols=2, width=Cm(17))
    set_widths(tbl, [8.5, 8.5])
    left, right = tbl.rows[0].cells
    for c in (left, right):
        cell_borders(c)
    lp = left.paragraphs[0]
    lp.add_run().add_picture(os.path.join(FIG, "snowflake.png"), height=Cm(0.75))
    lp.add_run("  ")
    lp.add_run().add_picture(os.path.join(FIG, "logo.png"), height=Cm(0.95))
    rp = right.paragraphs[0]
    rp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    rp.paragraph_format.space_after = Pt(0)
    set_run_font(rp.add_run("Автор: Фофанова Е.Г."), size=9.5, bold=True, color=ACCENT)
    rp2 = right.add_paragraph()
    rp2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    rp2.paragraph_format.space_after = Pt(0)
    set_run_font(rp2.add_run("Telegram: "), size=9.5, color=GREY)
    add_hyperlink(rp2, TG_URL, "@lizchenbio", hdr.part, size=9.5, bold=True)
    hp._p.getparent().remove(hp._p)
    hdr._element.append(hp._p)
    hp.paragraph_format.space_after = Pt(0)
    bottom_rule(hp)

    ftr = sec.footer
    fp = ftr.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    top_rule(fp)
    set_run_font(fp.add_run("ЕГЭ-2027 · Биология · «Новогодняя сказка» · © Фофанова Е.Г. · "), size=9, color=GREY)
    add_hyperlink(fp, TG_URL, "t.me/lizchenbio", ftr.part, size=9)
    set_run_font(fp.add_run(" · стр. "), size=9, color=GREY)
    add_field(fp, "PAGE")


# ------------------------------------------------------------------ блоки заданий
def answer_prefix(row_cells):
    c = row_cells[0]
    cell_borders(c)
    cell_text(c, "Ответ:", size=11)


def block_ans_cells(doc, n):
    t = doc.add_table(rows=1, cols=n + 1)
    t.alignment = WD_TABLE_ALIGNMENT.LEFT
    set_widths(t, [1.8] + [0.85] * n)
    answer_prefix(t.rows[0].cells)
    for c in t.rows[0].cells[1:]:
        cell_borders(c, all="single")
        cell_text(c, " ")
    t.rows[0].height = Cm(0.8)
    para(doc, after=6)


def block_ans_grid(doc, headers, widths):
    t = doc.add_table(rows=2, cols=len(headers) + 1)
    set_widths(t, [1.8] + widths)
    a = t.cell(0, 0).merge(t.cell(1, 0))
    cell_borders(a)
    cell_text(a, "Ответ:", size=11)
    for i, h in enumerate(headers):
        c = t.cell(0, i + 1)
        cell_borders(c, all="single")
        cell_text(c, h, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=10)
        c2 = t.cell(1, i + 1)
        cell_borders(c2, all="single")
        cell_text(c2, " ")
    t.rows[1].height = Cm(0.8)
    for r in t.rows:
        no_split(r)
    keep_table(t)
    para(doc, after=6)


def block_table(doc, header, rows, widths):
    t = doc.add_table(rows=1 + len(rows), cols=len(header))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_widths(t, widths)
    for i, h in enumerate(header):
        c = t.cell(0, i)
        cell_borders(c, all="single")
        cell_shade(c, "E8EEF6")
        cell_text(c, h, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    for r, row in enumerate(rows, start=1):
        for i, v in enumerate(row):
            c = t.cell(r, i)
            cell_borders(c, all="single")
            al = WD_ALIGN_PARAGRAPH.CENTER if len(v) < 22 else WD_ALIGN_PARAGRAPH.LEFT
            cell_text(c, v, align=al, bold=v in ("?", "(А)", "(Б)", "(В)"))
    for r in t.rows:
        no_split(r)
    keep_table(t)
    para(doc, after=4, keep=True)


def block_match(doc, lt, left, rt, right):
    n = max(len(left), len(right))
    t = doc.add_table(rows=n + 1, cols=2)
    set_widths(t, [12.2, 4.8])
    for i, h in enumerate((lt, rt)):
        c = t.cell(0, i)
        cell_borders(c)
        cell_text(c, h, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=10.5)
    for k in range(n):
        c = t.cell(k + 1, 0)
        cell_borders(c)
        if k < len(left):
            cell_text(c, f"{left[k][0]}) {left[k][1]}", size=10.5)
        c = t.cell(k + 1, 1)
        cell_borders(c)
        if k < len(right):
            num, txt = right[k]
            cell_text(c, f"{num}) {txt}" if txt else f"{num})", size=10.5)
    for r in t.rows:
        no_split(r)
    keep_table(t)
    para(doc, after=2, keep=True)


def block_code_table(doc):
    t = doc.add_table(rows=6, cols=6)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_widths(t, [2.4, 2.6, 2.6, 2.6, 2.6, 2.4])
    rus = dict(zip(BASES, "УЦАГ"))
    top = t.cell(0, 1).merge(t.cell(0, 4))
    first = t.cell(0, 0).merge(t.cell(1, 0))
    third = t.cell(0, 5).merge(t.cell(1, 5))
    cell_text(first, "Первое\nоснование", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=9.5)
    cell_text(top, "Второе основание", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=9.5)
    cell_text(third, "Третье\nоснование", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=9.5)
    for j, b in enumerate(BASES):
        cell_text(t.cell(1, j + 1), rus[b], bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=10)
    for i, a in enumerate(BASES):
        cell_text(t.cell(i + 2, 0), rus[a], bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=10)
        for j, b in enumerate(BASES):
            cell_text(t.cell(i + 2, j + 1), "\n".join(CODE[a + b + c] for c in BASES),
                      align=WD_ALIGN_PARAGRAPH.CENTER, size=9.5)
        cell_text(t.cell(i + 2, 5), "\n".join(rus[c] for c in BASES), bold=True,
                  align=WD_ALIGN_PARAGRAPH.CENTER, size=9.5)
    for row in t.rows:
        no_split(row)
        for c in row.cells:
            cell_borders(c, all="single")
    for c in (t.cell(0, 0), t.cell(0, 1), t.cell(0, 5), t.cell(1, 1), t.cell(1, 2), t.cell(1, 3), t.cell(1, 4)):
        cell_shade(c, "E8EEF6")
    keep_table(t)
    para(doc, "Правила пользования таблицей", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=10, before=4, after=1)
    para(doc, C.CODE_TABLE_NOTE, size=9.5, italic=True, after=6)


def render_block(doc, b):
    kind = b[0]
    if kind == "p":
        para(doc, b[1], keep=True)
    elif kind == "note":
        para(doc, b[1], size=9.5, italic=True, color=GREY, keep=True)
    elif kind == "list":
        for i, item in enumerate(b[1], start=1):
            para(doc, f"{i}) {item}", align=WD_ALIGN_PARAGRAPH.LEFT, indent=0.9, first=-0.6, after=1, keep=True)
        para(doc, after=3, keep=True)
    elif kind == "img":
        p = para(doc, align=WD_ALIGN_PARAGRAPH.CENTER, after=4, keep=True)
        p.add_run().add_picture(os.path.join(FIG, b[1]), width=Cm(b[2]))
    elif kind == "table":
        block_table(doc, b[1], b[2], b[3])
    elif kind == "match":
        block_match(doc, *b[1:])
    elif kind == "ans_line":
        para(doc, "Ответ: ___________________________.", align=WD_ALIGN_PARAGRAPH.LEFT, before=2, after=8)
    elif kind == "ans_cells":
        block_ans_cells(doc, b[1])
    elif kind == "ans_match":
        block_ans_grid(doc, list(C.LETTERS[:b[1]]), [0.95] * b[1])
    elif kind == "ans_table":
        block_ans_grid(doc, b[1], [5.2] * len(b[1]))
    elif kind == "dna":
        for line in b[1:]:
            p = para(doc, align=WD_ALIGN_PARAGRAPH.CENTER, after=1)
            r = set_run_font(p.add_run(line), size=11.5, bold=True)
            sp = OxmlElement("w:spacing")
            sp.set(qn("w:val"), "8")
            r._element.get_or_add_rPr().append(sp)
        para(doc, after=3)
    elif kind == "code_table":
        para(doc, "Генетический код (иРНК от 5′ к 3′ концу)", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True,
             before=4, after=3, keep=True)
        block_code_table(doc)
    else:
        raise ValueError(kind)


def points_word(n):
    return {1: "1 балл", 2: "2 балла", 3: "3 балла", 4: "4 балла"}[n]


def task_heading(doc, t):
    p = para(doc, align=WD_ALIGN_PARAGRAPH.LEFT, before=8, after=3, keep=True)
    r = set_run_font(p.add_run(f" {t['n']} "), size=12.5, bold=True, color=ACCENT)
    run_box(r)
    set_run_font(p.add_run(f"   максимальный балл: {points_word(t['points'])}"), size=9, italic=True, color=GREY)


def page_break(doc):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def part_heading(doc, title, note):
    p = para(doc, title, align=WD_ALIGN_PARAGRAPH.CENTER, size=15, bold=True, color=ACCENT, after=4)
    p.paragraph_format.keep_with_next = True
    para(doc, note, italic=True, size=10, color=GREY, after=6)


# ------------------------------------------------------------------ титул и приложения
def title_page(doc, teacher):
    para(doc, after=30)
    p = para(doc, align=WD_ALIGN_PARAGRAPH.CENTER, after=10)
    for _ in range(5):
        p.add_run().add_picture(os.path.join(FIG, "snowflake.png"), height=Cm(1.0))
        p.add_run("   ")
    para(doc, "Единый государственный экзамен 2027 года", align=WD_ALIGN_PARAGRAPH.CENTER, size=13, color=GREY, after=4)
    para(doc, C.TITLE, align=WD_ALIGN_PARAGRAPH.CENTER, size=22, bold=True, color=ACCENT, after=4)
    para(doc, C.SUBTITLE, align=WD_ALIGN_PARAGRAPH.CENTER, size=20, italic=True, color=ACCENT, after=6)
    para(doc, "28 заданий · 235 минут · 57 первичных баллов", align=WD_ALIGN_PARAGRAPH.CENTER, size=12, after=4)
    para(doc, "Версия для учителя: с ответами и критериями оценивания" if teacher else "Версия для ученика",
         align=WD_ALIGN_PARAGRAPH.CENTER, size=11, italic=True, color=GREY, after=4)
    p = para(doc, align=WD_ALIGN_PARAGRAPH.CENTER, after=18)
    set_run_font(p.add_run("Автор-составитель: Фофанова Е.Г. · Telegram-канал "), size=11)
    add_hyperlink(p, TG_URL, "@lizchenbio", doc.part, size=11, bold=True)
    para(doc, "Инструкция по выполнению работы", align=WD_ALIGN_PARAGRAPH.CENTER, size=13, bold=True, after=6)
    for s in C.INSTRUCTION:
        para(doc, s, first=0.8, after=4)
    para(doc, C.THEME_NOTE, italic=True, size=10, color=GREY, before=6, first=0.8)
    para(doc, "Желаем успеха и волшебного Нового года!", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True,
         color=ACCENT, before=10)


def criteria_table(doc, t, crit):
    tb = doc.add_table(rows=2, cols=2)
    tb.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_widths(tb, [14.8, 2.2])
    cell_text(tb.cell(0, 0), "Содержание верного ответа и указания по оцениванию\n"
                             "(допускаются иные формулировки ответа, не искажающие его смысла)",
              bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=10)
    cell_text(tb.cell(0, 1), "Баллы", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=10)
    cell_shade(tb.cell(0, 0), "E8EEF6")
    cell_shade(tb.cell(0, 1), "E8EEF6")
    body = tb.cell(1, 0).merge(tb.cell(1, 1))
    lines = ["**Правильный ответ должен содержать следующие элементы:**"]
    lines += [f"{i}) {e}" for i, e in enumerate(crit["elements"], start=1)]
    if crit.get("note"):
        lines.append(f"//{crit['note']}//")
    cell_text(body, "\n".join(lines), size=10, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    for text, pts in C.SCALES[crit["scale"]]:
        row = tb.add_row()
        cell_text(row.cells[0], text, size=10, align=WD_ALIGN_PARAGRAPH.LEFT)
        cell_text(row.cells[1], str(pts), size=10, align=WD_ALIGN_PARAGRAPH.CENTER)
    row = tb.add_row()
    cell_text(row.cells[0], "Максимальный балл", bold=True, size=10, align=WD_ALIGN_PARAGRAPH.RIGHT)
    cell_text(row.cells[1], str(t["points"]), bold=True, size=10, align=WD_ALIGN_PARAGRAPH.CENTER)
    for r in tb.rows:
        no_split(r)
        for c in r.cells:
            cell_borders(c, all="single")
    para(doc, after=8)


def answers_appendix(doc):
    page_break(doc)
    para(doc, "Ответы и критерии оценивания", align=WD_ALIGN_PARAGRAPH.CENTER, size=16, bold=True,
         color=ACCENT, after=8)
    para(doc, "Часть 1", align=WD_ALIGN_PARAGRAPH.CENTER, size=13, bold=True, after=4)
    part1 = [t for t in C.TASKS if t["n"] <= 21]
    tb = doc.add_table(rows=1, cols=4)
    tb.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_widths(tb, [1.6, 4.2, 8.6, 2.0])
    for i, h in enumerate(("№", "Ответ", "Примечание", "Балл")):
        cell_text(tb.cell(0, i), h, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
        cell_shade(tb.cell(0, i), "E8EEF6")
    for t in part1:
        r = tb.add_row()
        cell_text(r.cells[0], str(t["n"]), align=WD_ALIGN_PARAGRAPH.CENTER)
        cell_text(r.cells[1], t["key"], bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
        cell_text(r.cells[2], t.get("key_note", ""), size=9.5)
        cell_text(r.cells[3], str(t["points"]), align=WD_ALIGN_PARAGRAPH.CENTER)
    r = tb.add_row()
    cell_text(r.cells[2], "Итого за часть 1", bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT)
    cell_text(r.cells[3], str(sum(t["points"] for t in part1)), bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    for row in tb.rows:
        no_split(row)
        for c in row.cells:
            cell_borders(c, all="single")
    para(doc, after=4)
    for s in C.PART1_RULES:
        para(doc, s, size=10, first=0.6, after=3)

    page_break(doc)
    para(doc, "Часть 2", align=WD_ALIGN_PARAGRAPH.CENTER, size=13, bold=True, after=4)
    for t in C.TASKS:
        if t["n"] < 22:
            continue
        crit = t["criteria"]
        if crit == "dynamic27":
            crit, _ = C.criteria_27(CODE)
        p = para(doc, align=WD_ALIGN_PARAGRAPH.LEFT, before=6, after=3, keep=True)
        r = set_run_font(p.add_run(f" {t['n']} "), size=12.5, bold=True, color=ACCENT)
        run_box(r)
        set_run_font(p.add_run(f"   максимальный балл: {points_word(t['points'])}"), size=9, italic=True, color=GREY)
        criteria_table(doc, t, crit)


# ------------------------------------------------------------------ сборка
def build_docx(teacher, path):
    doc = Document()
    setup(doc)
    title_page(doc, teacher)
    page_break(doc)
    part_heading(doc, C.PART1_HEAD, C.PART1_NOTE)
    for t in C.TASKS:
        if t["n"] == 22:
            page_break(doc)
            part_heading(doc, C.PART2_HEAD, C.PART2_NOTE)
        task_heading(doc, t)
        for b in t["blocks"]:
            render_block(doc, b)
        doc.paragraphs[-1].paragraph_format.keep_with_next = False
    if teacher:
        answers_appendix(doc)
    doc.core_properties.author = "Фофанова Е.Г."
    doc.core_properties.title = f"{C.TITLE} {C.SUBTITLE}"
    doc.save(path)


def to_pdf(docx_path):
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", OUT, docx_path],
                   check=True, capture_output=True)


def main():
    figures.build_all()
    os.makedirs(OUT, exist_ok=True)
    names = {True: "novogodniy_variant_2027", False: "novogodniy_variant_2027_bez_otvetov"}
    for teacher, name in names.items():
        p = os.path.join(OUT, name + ".docx")
        build_docx(teacher, p)
        to_pdf(p)
        print("built", name)


if __name__ == "__main__":
    sys.exit(main())
