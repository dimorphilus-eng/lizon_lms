"""Build the printable student handout: python3 build_handout.py -> handout_conditionals_logistics_B1.docx"""

import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_BREAK
from docx.shared import Pt, RGBColor

import content as C

NAVY = RGBColor(0x0B, 0x25, 0x45)
ORANGE = RGBColor(0xF2, 0x8C, 0x28)

doc = Document()
style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11.5)


def para(text, bold=False, size=None, color=None, space_after=4):
    p = doc.add_paragraph()
    for i, part in enumerate(re.split(r"\*\*", text)):
        if part:
            r = p.add_run(part)
            r.bold = bold or i % 2 == 1
            if size:
                r.font.size = Pt(size)
            if color:
                r.font.color.rgb = color
    p.paragraph_format.space_after = Pt(space_after)
    return p


def heading(text, size=15):
    para(text, bold=True, size=size, color=NAVY, space_after=6)


def numbered(items, start=1):
    for i, item in enumerate(items, start):
        para(f"{i}. {item}")


def page_break():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def name_line():
    para("Name: ______________________________     Date: ______________")


para("BUSINESS ENGLISH · B1+", bold=True, size=10, color=ORANGE)
heading(f"{C.TITLE} {C.SUBTITLE}", size=18)
name_line()

heading("Vocabulary")
t = doc.add_table(rows=1, cols=3)
t.style = "Light Grid Accent 1"
t.rows[0].cells[0].text = "Word / phrase"
t.rows[0].cells[1].text = "Russian"
t.rows[0].cells[2].text = "Meaning"
for w, ru, m in C.VOCAB_1 + C.VOCAB_2:
    row = t.add_row().cells
    row[0].text, row[1].text, row[2].text = w, ru, m

heading("Grammar summary")
t = doc.add_table(rows=0, cols=5)
t.style = "Light Grid Accent 1"
for r in C.OVERVIEW:
    cells = t.add_row().cells
    for c, v in zip(cells, r):
        c.text = v

page_break()
heading("Practice 1. Open the brackets")
numbered(C.PRACTICE_1)
heading("Practice 2. Find and correct the mistake")
numbered(C.PRACTICE_2)

heading("Case study: Crisis at the Port")
para(C.CASE_SITUATION)
para("**Options:** " + " · ".join(C.CASE_OPTIONS))
for typ, q, ex in C.CASE_TASKS:
    para(f"**{typ}:** {q}  ({ex})")

page_break()
para("FINAL TEST · 20 points · 10 minutes", bold=True, size=10, color=ORANGE)
heading("Final test", size=18)
name_line()
heading("Part A. Grammar — circle a, b or c (10 points)")
for i, (q, opts, _) in enumerate(C.TEST_A, 1):
    para(f"{i}. {q}")
    para("      " + "      ".join(f"{'abc'[j]}) {o}" for j, o in enumerate(opts)), space_after=6)
heading("Part B. Vocabulary — complete the sentences. Use each word once (10 points)")
para("**" + "  ·  ".join(C.TEST_B_BOX) + "**")
numbered([q for q, *_ in C.TEST_B])
para("Score: ______ / 20", bold=True, size=13)

page_break()
para("HOMEWORK · EXTRA PRACTICE", bold=True, size=10, color=ORANGE)
heading("Extra practice", size=18)
heading("Exercise A. Match the halves")
t = doc.add_table(rows=0, cols=2)
for i, (l, r) in enumerate(zip(C.EX_A_LEFT, C.EX_A_RIGHT)):
    cells = t.add_row().cells
    cells[0].text, cells[1].text = f"{i + 1}. {l}", f"{'abcdefgh'[i]}) {r}"
heading("Exercise B. Rewrite the sentences")
for i, (s, start, _) in enumerate(C.EX_B, 1):
    para(f"{i}. {s}")
    para(f"    {start} ____________________________________________________________", space_after=8)
heading("Exercise C. Complete with: " + C.EX_C_OPTIONS)
numbered([q for q, _ in C.EX_C])
heading("Exercise D. Writing")
para(C.EX_D[0])
for item in C.EX_D[1:]:
    para("• " + item)

out = Path(__file__).with_name("handout_conditionals_logistics_B1.docx")
doc.save(out)
print(f"Saved {out}")
