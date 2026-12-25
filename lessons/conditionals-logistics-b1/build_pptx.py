"""Build the lesson slide deck: python3 build_pptx.py -> conditionals_logistics_B1.pptx"""

import re
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

import content as C

NAVY = RGBColor(0x0B, 0x25, 0x45)
BLUE = RGBColor(0x13, 0x4F, 0x8C)
ORANGE = RGBColor(0xF2, 0x8C, 0x28)
LIGHT = RGBColor(0xF3, 0xF6, 0xFA)
PALE_ORANGE = RGBColor(0xFF, 0xF1, 0xE3)
PALE_BLUE = RGBColor(0xE4, 0xEE, 0xF8)
GREEN = RGBColor(0x1E, 0x8E, 0x5A)
PALE_GREEN = RGBColor(0xE3, 0xF4, 0xEA)
GREY = RGBColor(0x5B, 0x67, 0x75)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
DARK = RGBColor(0x1C, 0x24, 0x30)
FONT = "Calibri"

TYPE_COLORS = {
    "Zero": RGBColor(0x2A, 0x9D, 0x8F),
    "First": BLUE,
    "Second": RGBColor(0x8E, 0x44, 0xAD),
    "Third": RGBColor(0xC0, 0x39, 0x2B),
}

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SW, SH = prs.slide_width, prs.slide_height


def rect(slide, x, y, w, h, fill, shape=MSO_SHAPE.RECTANGLE, line=None):
    s = slide.shapes.add_shape(shape, x, y, w, h)
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(1.25)
    s.shadow.inherit = False
    return s


def add_runs(p, text, size, color, bold=False, italic=False):
    """Append text to paragraph p; **...** marks bold segments."""
    for i, part in enumerate(re.split(r"\*\*", text)):
        if not part:
            continue
        r = p.add_run()
        r.text = part
        f = r.font
        f.name = FONT
        f.size = Pt(size)
        f.bold = bold or (i % 2 == 1)
        f.italic = italic
        f.color.rgb = color


def text(slide, x, y, w, h, lines, size=20, color=DARK, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, bullet=None, spacing=6, italic=False):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.08)
    if isinstance(lines, str):
        lines = [lines]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(spacing)
        prefix = ""
        if bullet == "num":
            prefix = f"{i + 1}. "
        elif bullet:
            prefix = f"{bullet}  "
        if prefix:
            add_runs(p, prefix, size, ORANGE, bold=True)
        add_runs(p, line, size, color, bold=bold, italic=italic)
    return tb


def card(slide, x, y, w, h, title, lines, accent=BLUE, fill=LIGHT, size=18, bullet="•",
         title_size=18):
    rect(slide, x, y, w, h, fill, MSO_SHAPE.ROUNDED_RECTANGLE).adjustments[0] = 0.06
    rect(slide, x, y + Inches(0.15), Inches(0.09), h - Inches(0.3), accent)
    top = y + Inches(0.12)
    if title:
        text(slide, x + Inches(0.25), top, w - Inches(0.4), Inches(0.5), title,
             size=title_size, color=accent, bold=True)
        top += Inches(0.5)
    text(slide, x + Inches(0.25), top, w - Inches(0.4), h - (top - y) - Inches(0.1), lines,
         size=size, bullet=bullet)


def table(slide, x, y, w, rows, col_w, size=15, header_fill=NAVY, row_h=0.45, first_col_bold=True,
          col_colors=None, italic_cols=None):
    italic_cols = italic_cols or set()
    shape = slide.shapes.add_table(len(rows), len(rows[0]), x, y, w, Inches(row_h * len(rows)))
    tbl = shape.table
    for j, cw in enumerate(col_w):
        tbl.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        tbl.rows[i].height = Inches(row_h)
        for j, val in enumerate(row):
            cell = tbl.cell(i, j)
            cell.margin_left = cell.margin_right = Inches(0.08)
            cell.margin_top = cell.margin_bottom = Inches(0.04)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if i == 0:
                cell.fill.fore_color.rgb = header_fill
            else:
                cell.fill.fore_color.rgb = WHITE if i % 2 else LIGHT
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            color = WHITE if i == 0 else DARK
            bold = i == 0 or (j == 0 and first_col_bold)
            if i > 0 and j == 0 and col_colors:
                color = col_colors.get(val, NAVY)
            if i > 0 and j in italic_cols:
                color = BLUE
            add_runs(p, val, size, color, bold=bold, italic=i > 0 and j in italic_cols)
    return tbl


def slide_base(title, stage=None, section=None):
    s = prs.slides.add_slide(BLANK)
    rect(s, 0, 0, SW, SH, WHITE)
    rect(s, 0, 0, SW, Inches(1.05), NAVY)
    rect(s, 0, Inches(1.05), SW, Inches(0.06), ORANGE)
    text(s, Inches(0.5), Inches(0.12), Inches(9.6), Inches(0.85), title, size=30, color=WHITE,
         bold=True, anchor=MSO_ANCHOR.MIDDLE)
    if stage:
        tag = rect(s, Inches(10.25), Inches(0.28), Inches(2.75), Inches(0.5), ORANGE,
                   MSO_SHAPE.ROUNDED_RECTANGLE)
        tag.adjustments[0] = 0.5
        tf = tag.text_frame
        tf.margin_left = tf.margin_right = Inches(0.05)
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        add_runs(p, stage, 14, WHITE, bold=True)
    footer = "Conditionals in Business & Logistics · B1+"
    if section:
        footer += f"  |  {section}"
    text(s, Inches(0.5), Inches(7.05), Inches(9), Inches(0.35), footer, size=11, color=GREY)
    text(s, Inches(11.8), Inches(7.05), Inches(1.0), Inches(0.35), str(len(prs.slides)), size=11,
         color=GREY, align=PP_ALIGN.RIGHT)
    return s


def notes(slide, body):
    slide.notes_slide.notes_text_frame.text = body.strip()


def section_slide(kicker, title, subtitle, note):
    s = prs.slides.add_slide(BLANK)
    rect(s, 0, 0, SW, SH, NAVY)
    rect(s, Inches(0.8), Inches(3.55), Inches(1.6), Inches(0.08), ORANGE)
    text(s, Inches(0.8), Inches(2.1), Inches(11), Inches(0.6), kicker, size=20, color=ORANGE, bold=True)
    text(s, Inches(0.8), Inches(2.6), Inches(11.5), Inches(1.0), title, size=44, color=WHITE, bold=True)
    text(s, Inches(0.8), Inches(3.85), Inches(11.5), Inches(1.5), subtitle, size=22,
         color=RGBColor(0xC9, 0xD6, 0xE8))
    notes(s, note)
    return s


def answer_box(slide, x, y, w, h, lines, size=17, title="Answer key"):
    card(slide, x, y, w, h, title, lines, accent=GREEN, fill=PALE_GREEN, size=size, bullet=None)


# 1. Title ---------------------------------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, SW, SH, NAVY)
rect(s, Inches(8.4), 0, Inches(4.933), SH, BLUE)
for i, (yy, ww) in enumerate([(1.3, 3.2), (2.5, 2.4), (3.7, 3.6), (4.9, 2.8)]):
    box = rect(s, Inches(12.6) - Inches(ww), Inches(yy), Inches(ww), Inches(0.95),
               [ORANGE, RGBColor(0x2A, 0x9D, 0x8F), RGBColor(0x8E, 0x44, 0xAD),
                RGBColor(0xC0, 0x39, 0x2B)][i], MSO_SHAPE.ROUNDED_RECTANGLE)
    box.adjustments[0] = 0.15
    p = box.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    add_runs(p, ["0  · facts", "1  · real future", "2  · imaginary now", "3  · imaginary past"][i],
             20, WHITE, bold=True)
rect(s, Inches(0.8), Inches(3.75), Inches(1.6), Inches(0.08), ORANGE)
text(s, Inches(0.8), Inches(1.6), Inches(7.4), Inches(0.6), "BUSINESS ENGLISH LESSON", size=18,
     color=ORANGE, bold=True)
text(s, Inches(0.8), Inches(2.1), Inches(7.4), Inches(1.6), C.TITLE, size=44, color=WHITE, bold=True)
text(s, Inches(0.8), Inches(4.0), Inches(7.4), Inches(1.2), C.SUBTITLE, size=24,
     color=RGBColor(0xC9, 0xD6, 0xE8))
text(s, Inches(0.8), Inches(5.6), Inches(7.4), Inches(0.5), C.LEVEL, size=18, color=WHITE)
notes(s, """
Урок 60 минут, взрослые B1+. Тема: условные предложения 0–3 + лексика бизнеса, логистики и транспортных перевозок.
Структура: разминка → лексика → чтение (грамматика в контексте) → правило → контролируемая практика → кейс (говорение) → итоговый тест → итоги и ДЗ.
После урока в презентации есть блок дополнительных упражнений (домашнее задание) и ключи ко всему.
Распечатайте раздаточный материал (handout .docx): упражнения и тест — для работы на уроке и дома.
""")

# 2. Objectives & agenda -------------------------------------------------------------------------
s = slide_base("Today’s lesson", "0:00 · 1 min")
card(s, Inches(0.5), Inches(1.45), Inches(5.6), Inches(5.3), "By the end of the lesson you can…",
     C.OBJECTIVES, accent=ORANGE, fill=PALE_ORANGE, size=19)
table(s, Inches(6.5), Inches(1.45), Inches(6.3),
      [("Min", "Stage")] + C.AGENDA, [1.2, 5.1], size=15, row_h=0.58)
notes(s, """
1 мин. Коротко озвучьте цели урока и план. Подчеркните практическую пользу: условные предложения нужны в переговорах ("If you order more, we'll give a discount"), в анализе ошибок ("If we had checked…") и в описании процедур компании.
""")

# 3. Warm-up -------------------------------------------------------------------------------------
s = slide_base("Warm-up: when things go wrong", "Stage 1 · 3 min", "Warm-up")
text(s, Inches(0.6), Inches(1.4), Inches(12), Inches(0.6), "Discuss in pairs:", size=22, color=BLUE,
     bold=True)
for i, q in enumerate(C.WARMUP):
    y = Inches(2.1 + i * 1.5)
    num = rect(s, Inches(0.6), y, Inches(0.9), Inches(0.9), ORANGE, MSO_SHAPE.OVAL)
    p = num.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    add_runs(p, str(i + 1), 26, WHITE, bold=True)
    rect(s, Inches(1.7), y - Inches(0.1), Inches(11.0), Inches(1.1), LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, Inches(1.9), y - Inches(0.1), Inches(10.6), Inches(1.1), q, size=22,
         anchor=MSO_ANCHOR.MIDDLE)
notes(s, """
3 мин (0:01–0:04). Пары, 2 минуты на обсуждение, 1 минута — 2–3 ответа в классе.
Не исправляйте грамматику, просто слушайте. Обратите внимание: вопрос 3 уже содержит второй тип ("What would happen if…") — запишите на доске 1–2 фразы студентов с "if", вернётесь к ним на этапе грамматики.
Возможные ответы: delays, damaged goods, lost documents, customs problems, strikes, bad weather, wrong address.
""")

# 4-5. Vocabulary --------------------------------------------------------------------------------
for idx, (vocab, title, stage) in enumerate([
    (C.VOCAB_1, "Vocabulary 1: moving & storing goods", "Stage 2 · 3 min"),
    (C.VOCAB_2, "Vocabulary 2: documents & problems", "Stage 2 · 3 min"),
]):
    s = slide_base(title, stage, "Vocabulary")
    table(s, Inches(0.5), Inches(1.4), Inches(12.3),
          [("Word / phrase", "Russian", "Meaning")] + list(vocab),
          [3.5, 3.1, 5.7], size=16, row_h=0.5, italic_cols={1})
    if idx == 0:
        notes(s, """
3 мин (0:04–0:07). Студенты читают слова вслух, преподаватель проверяет произношение: freight /freɪt/, consignment /kənˈsaɪnmənt/, haulier /ˈhɔːliə/, warehouse /ˈweəhaʊs/, inventory /ˈɪnvəntri/.
Разница: carrier — тот, кто везёт (перевозчик); freight forwarder — экспедитор, организует перевозку, может не иметь своих машин.
freight: «груз» (то, что везут) и «фрахт» (плата за перевозку / сам фрахтовый договор).
Русский столбец — опора; на практике просите студентов использовать английские слова.
Быстрый вопрос: "Who does your company use as a carrier?" / "What is the lead time for your products?"
""")
    else:
        notes(s, """
3 мин (0:07–0:10). bill of lading /ˈleɪdɪŋ/ — коносамент; customs clearance — таможенное оформление; Incoterms — правила распределения расходов и рисков (EXW — покупатель забирает со склада продавца; FOB — продавец грузит на судно; DAP — продавец доставляет до места назначения).
bottleneck — «узкое место»; backlog — накопившиеся невыполненные заказы; surcharge — надбавка (fuel surcharge, peak season surcharge).
Попросите студентов привести пример bottleneck в их работе.
""")

# 6. Collocations --------------------------------------------------------------------------------
s = slide_base("Match the collocations", "Stage 2 · 3 min", "Vocabulary")
text(s, Inches(0.6), Inches(1.35), Inches(12), Inches(0.5),
     "Which verb goes with which noun? Match 1–8 with a–h.", size=20, color=BLUE, bold=True)
for i, w in enumerate(C.COLLOC_LEFT):
    y = Inches(2.0 + i * 0.6)
    rect(s, Inches(1.2), y, Inches(3.6), Inches(0.5), PALE_BLUE, MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, Inches(1.3), y, Inches(3.4), Inches(0.5), f"{i + 1}.  {w}", size=19, bold=True,
         color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
for i, w in enumerate(C.COLLOC_RIGHT):
    y = Inches(2.0 + i * 0.6)
    rect(s, Inches(6.6), y, Inches(5.0), Inches(0.5), PALE_ORANGE, MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, Inches(6.7), y, Inches(4.8), Inches(0.5), f"{'abcdefgh'[i]})  {w}", size=19,
         anchor=MSO_ANCHOR.MIDDLE)
notes(s, f"""
3 мин (0:10–0:13). Индивидуально 1,5 мин, затем проверка в парах и с классом (ключ — на следующем слайде).
Ключ: {C.COLLOC_KEY}
clear goods through customs, place an order, meet a deadline, track a shipment, negotiate freight rates, reduce lead time, cause a delay, issue a bill of lading.
Если есть время — попросите составить предложение с "if" и любой коллокацией.
""")

s = slide_base("Collocations: answers", "Stage 2", "Vocabulary")
pairs = dict(re.findall(r"(\d) ([a-h])", C.COLLOC_KEY))
rows = [("Verb", "Noun", "Russian", "Example")]
examples = [
    "It took two days to clear the goods through customs.",
    "The client placed an order for 500 units.",
    "We worked overtime to meet the deadline.",
    "You can track the shipment online.",
    "We negotiate freight rates every January.",
    "A local warehouse will reduce lead time.",
    "Heavy snow caused a delay at the border.",
    "The carrier issues the bill of lading.",
]
for i, verb in enumerate(C.COLLOC_LEFT):
    noun = C.COLLOC_RIGHT["abcdefgh".index(pairs[str(i + 1)])]
    rows.append((verb, noun, C.COLLOC_RU[verb], examples[i]))
table(s, Inches(0.5), Inches(1.4), Inches(12.3), rows, [1.6, 2.4, 3.5, 4.8], size=15, row_h=0.6,
      italic_cols={2})
notes(s, "Покажите после проверки. Обратите внимание на предлог: clear goods THROUGH customs.")

# 8. Reading -------------------------------------------------------------------------------------
s = slide_base("Reading: a delayed consignment", "Stage 3 · 4 min", "Reading")
rect(s, Inches(0.5), Inches(1.35), Inches(7.6), Inches(5.6), LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE).adjustments[0] = 0.03
text(s, Inches(0.75), Inches(1.5), Inches(7.2), Inches(5.4),
     [l.replace("**", "") if i > 0 else l for i, l in enumerate(C.EMAIL)], size=16, spacing=9)
card(s, Inches(8.4), Inches(1.35), Inches(4.45), Inches(5.6), "Tasks", C.EMAIL_TASKS,
     accent=ORANGE, fill=PALE_ORANGE, size=17, bullet=None)
notes(s, f"""
4 мин (0:13–0:17). Студенты читают письмо индивидуально (2 мин) и отвечают на вопросы. Проверка — на следующем слайде (предложения с "if" выделены).
1) Because the customs documents were incomplete (wrong HS code — код ТН ВЭД).
2) {C.EMAIL_KEY}
Цель этапа — студенты сами замечают, что "if"-предложения бывают про правило, реальное будущее, воображаемое настоящее и прошлое. Это мост к объяснению грамматики (guided discovery).
""")

s = slide_base("Reading: find the conditionals", "Stage 3", "Reading")
rect(s, Inches(0.5), Inches(1.35), Inches(7.6), Inches(5.6), LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE).adjustments[0] = 0.03
text(s, Inches(0.75), Inches(1.5), Inches(7.2), Inches(5.4), C.EMAIL, size=16, spacing=9)
answer_box(s, Inches(8.4), Inches(1.35), Inches(4.45), Inches(5.6), [
    "1) The customs documents were incomplete (wrong HS code).",
    "a) rule: if a container stays… the port **charges** → **zero**",
    "b) future: if we **send**… it **will be released** → **first**",
    "c) imaginary now: if we **had**… we **wouldn’t face** → **second**",
    "d) past: if the B/L **had included**… customs **would have cleared** → **third**",
], size=16)
notes(s, "Проверка. Спросите: Did customs clear the goods last Friday? (No.) Do they have a customs broker? (No.) — это и есть суть 2-го и 3-го типов.")

# 10. Overview -----------------------------------------------------------------------------------
s = slide_base("Conditionals: the big picture", "Stage 4 · 3 min", "Grammar")
table(s, Inches(0.4), Inches(1.4), Inches(12.5), C.OVERVIEW, [1.15, 1.75, 2.6, 2.6, 4.4], size=15,
      row_h=1.0, col_colors=TYPE_COLORS)
text(s, Inches(0.5), Inches(6.5), Inches(12.3), Inches(0.5),
     "The if-clause can come first (use a comma) or second (no comma): We would deliver faster if we had more trucks.",
     size=16, color=GREY, italic=True)
notes(s, """
3 мин (0:17–0:20). Обзорная таблица. Ключевая идея: чем «дальше от реальности», тем «дальше назад» время глагола (present → past → past perfect).
Реальное: 0 и 1. Нереальное: 2 (сейчас/будущее) и 3 (прошлое).
Напомните про запятую: если if-часть стоит первой — ставим запятую.
""")

# 11-14. Each conditional ------------------------------------------------------------------------
for name, data, stage, note in [
    ("Zero", C.ZERO, "Stage 4 · 2 min", """
2 мин. Нулевой тип — факты, правила, процедуры (SOP — standard operating procedures). If можно заменить на when без изменения смысла.
Concept check: "If a pallet weighs over 1,000 kg, we use a forklift. — Is this true only once or every time?" (Every time.)
Попросите студентов назвать одно правило их компании: "If a client pays late, we…"
"""),
    ("First", C.FIRST, "Stage 4 · 3 min", """
3 мин. Первый тип — реальная возможность в будущем. Самая частая ошибка русскоговорящих: will после if (калька с «если грузовик опоздает»). В if-части — Present Simple!
Unless = if not: "Unless we receive payment" = "If we don't receive payment". Нельзя: "Unless we don't receive…".
As long as / provided that = «при условии, что» — очень частотны в контрактах и переговорах.
Concept check: "If the ship leaves on time… — Is it possible? (Yes.) Are we sure? (No.)"
"""),
    ("Second", C.SECOND, "Stage 4 · 3 min", """
3 мин. Второй тип — воображаемое настоящее/будущее. Past Simple здесь НЕ про прошлое!
Concept check: "If we had our own fleet… — Do we have our own fleet? (No.) Is this about the past? (No, about now.)"
Переговоры: второй тип звучит мягче и вежливее, чем первый: "If you ordered 20 containers, we could offer…" — гипотетическое предложение, ни к чему не обязывает.
If I were you — стандартная формула совета.
"""),
    ("Third", C.THIRD, "Stage 4 · 3 min", """
3 мин. Третий тип — воображаемое прошлое; изменить ничего нельзя. Используется для разборов ошибок (post-mortem, lessons learned) и сожалений.
Concept check: "If we had checked the documents… — Did we check them? (No.) Was the container held? (Yes.)"
Произношение: 'd в if-части = had, 'd в главной = would. "would have" в речи звучит как /ˈwʊdəv/.
"""),
]:
    col = TYPE_COLORS[name]
    s = slide_base(f"{name} conditional", stage, "Grammar")
    form = rect(s, Inches(0.5), Inches(1.35), Inches(12.3), Inches(0.75), col, MSO_SHAPE.ROUNDED_RECTANGLE)
    form.adjustments[0] = 0.2
    tf = form.text_frame
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER
    add_runs(tf.paragraphs[0], data["form"], 24, WHITE, bold=True)
    card(s, Inches(0.5), Inches(2.35), Inches(4.0), Inches(3.55), "When do we use it?", data["use"],
         accent=col, size=18)
    card(s, Inches(4.75), Inches(2.35), Inches(8.05), Inches(3.55), "Examples", data["examples"],
         accent=col, fill=WHITE if False else LIGHT, size=18, bullet="▸")
    tip = rect(s, Inches(0.5), Inches(6.1), Inches(12.3), Inches(0.75), PALE_ORANGE,
               MSO_SHAPE.ROUNDED_RECTANGLE)
    tip.adjustments[0] = 0.2
    text(s, Inches(0.7), Inches(6.1), Inches(11.9), Inches(0.75), "💡  " + data["tip"], size=18,
         anchor=MSO_ANCHOR.MIDDLE)
    notes(s, note)

# 15. Compare ------------------------------------------------------------------------------------
s = slide_base("Real or imaginary? Compare", "Stage 4 · 2 min", "Grammar")
for i, (sent, q, a) in enumerate(C.COMPARE):
    y = Inches(1.4 + i * 1.8)
    col = [TYPE_COLORS["First"], TYPE_COLORS["Second"], TYPE_COLORS["Third"]][i]
    rect(s, Inches(0.5), y, Inches(0.12), Inches(1.55), col)
    text(s, Inches(0.8), y, Inches(12), Inches(0.6), sent, size=22, bold=True, color=col)
    text(s, Inches(0.8), y + Inches(0.6), Inches(5.5), Inches(0.5), "❓ " + q, size=18)
    text(s, Inches(6.4), y + Inches(0.6), Inches(6.4), Inches(0.5), "→ " + a, size=18, color=GREY)
notes(s, """
2 мин (0:28–0:30). Сначала покажите только предложения и задайте вопросы классу, затем обсудите ответы.
Главное: одна и та же ситуация, но разная степень реальности → разный тип.
""")

# 17. Practice 1 ---------------------------------------------------------------------------------
s = slide_base("Practice 1: open the brackets", "Stage 5 · 4 min", "Practice")
text(s, Inches(0.5), Inches(1.3), Inches(12.3), Inches(5.6), C.PRACTICE_1, size=19, bullet="num",
     spacing=11)
notes(s, "4 мин (0:30–0:34). Индивидуально, затем сверка в парах. Попросите назвать тип условного предложения в каждом пункте. Ключ — на следующем слайде.\n"
      + "\n".join(f"{i + 1}. {k}" for i, k in enumerate(C.PRACTICE_1_KEY)))

s = slide_base("Practice 1: answers", "Stage 5", "Practice")
rows = [("#", "Answer")] + [(str(i + 1), k) for i, k in enumerate(C.PRACTICE_1_KEY)]
table(s, Inches(2.0), Inches(1.4), Inches(9.3), rows, [0.8, 8.5], size=19, row_h=0.58)
notes(s, "Обратите внимание на п. 5: unless + утвердительный глагол; п. 8: if-часть стоит второй — без запятой.")

# 19. Practice 2 ---------------------------------------------------------------------------------
s = slide_base("Practice 2: find and correct the mistake", "Stage 5 · 4 min", "Practice")
text(s, Inches(0.5), Inches(1.4), Inches(12.3), Inches(5.4), C.PRACTICE_2, size=21, bullet="num",
     spacing=16)
notes(s, "4 мин (0:34–0:38). В каждом предложении одна ошибка. Работа в парах. Это типичные ошибки русскоговорящих студентов — обсудите, почему так говорить нельзя.\n"
      + "\n".join(f"{i + 1}. {k.replace('**', '')}" for i, k in enumerate(C.PRACTICE_2_KEY)))

s = slide_base("Practice 2: answers", "Stage 5", "Practice")
answer_box(s, Inches(0.5), Inches(1.4), Inches(12.3), Inches(5.4),
           [f"{i + 1}.  {k}" for i, k in enumerate(C.PRACTICE_2_KEY)], size=21)
notes(s, "Правило-подсказка: в if-части НИКОГДА нет will / would (в условных предложениях этих типов).")

# 21. Case study ---------------------------------------------------------------------------------
s = slide_base("Case study: Crisis at the Port", "Stage 6 · 10 min", "Speaking")
rect(s, Inches(0.5), Inches(1.35), Inches(7.4), Inches(2.45), PALE_BLUE, MSO_SHAPE.ROUNDED_RECTANGLE).adjustments[0] = 0.06
text(s, Inches(0.7), Inches(1.45), Inches(7.0), Inches(2.3), C.CASE_SITUATION, size=17, spacing=4)
card(s, Inches(8.15), Inches(1.35), Inches(4.7), Inches(2.45), "Options", C.CASE_OPTIONS,
     accent=ORANGE, fill=PALE_ORANGE, size=15, title_size=17)
rows = [("Type", "Task", "Start like this…")] + [(t, q, e) for t, q, e in C.CASE_TASKS]
table(s, Inches(0.5), Inches(4.0), Inches(12.35), rows, [1.0, 4.9, 6.45], size=16, row_h=0.56,
      col_colors={"0": TYPE_COLORS["Zero"], "1st": TYPE_COLORS["First"],
                  "2nd": TYPE_COLORS["Second"], "3rd": TYPE_COLORS["Third"]})
notes(s, """
10 мин (0:38–0:48). Группы по 3–4 человека (если урок индивидуальный — обсуждение преподаватель + студент, преподаватель играет роль директора).
7 мин — обсуждение по 4 вопросам, 3 мин — каждая группа представляет своё решение (1 спикер).
Студенты должны выбрать вариант из Options и обосновать: "If we choose air freight, it will cost five times more, but the factory won't stop."
Пока группы работают — записывайте ошибки с условными предложениями и разберите 2–3 в конце (без указания автора).
Сильным студентам: добавьте ограничение — бюджет не более +50% к обычной стоимости.
""")

# 22. Final test intro & parts -------------------------------------------------------------------
section_slide("STAGE 7 · 10 MIN", "Final test", "Part A — Grammar (10 points)  ·  Part B — Vocabulary (10 points)",
              """
Итоговый тест: 10 минут (0:48–0:58), 20 баллов. Студенты работают индивидуально, на раздаточном листе (handout) или в тетради.
Если времени не хватает — часть B можно задать на дом. Ключи и шкала оценивания — после слайдов теста.
""")

s = slide_base("Test · Part A: Grammar — choose a, b or c", "Stage 7", "Final test")
lines = []
for i, (q, opts, _) in enumerate(C.TEST_A):
    lines.append(f"**{i + 1}.** {q}   " + "   ".join(f"**{'abc'[j]})** {o}" for j, o in enumerate(opts)))
text(s, Inches(0.5), Inches(1.3), Inches(12.3), Inches(5.7), lines, size=16, spacing=9)
notes(s, "5 мин. Ключ: " + ", ".join(f"{i + 1}{'abc'[a]}" for i, (_, _, a) in enumerate(C.TEST_A)))

s = slide_base("Test · Part B: Vocabulary — complete the sentences", "Stage 7", "Final test")
rect(s, Inches(0.5), Inches(1.3), Inches(12.3), Inches(0.85), PALE_ORANGE, MSO_SHAPE.ROUNDED_RECTANGLE).adjustments[0] = 0.2
text(s, Inches(0.7), Inches(1.3), Inches(11.9), Inches(0.85), "   ·   ".join(C.TEST_B_BOX), size=16,
     bold=True, color=NAVY, anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER)
text(s, Inches(0.5), Inches(2.3), Inches(12.3), Inches(4.7), [q for q, *_ in C.TEST_B], size=17,
     bullet="num", spacing=7)
notes(s, "5 мин. Каждое слово используется один раз. Ключ: " + "; ".join(
    f"{i + 1} {a} ({ru})" for i, (_, a, ru) in enumerate(C.TEST_B)))

s = slide_base("Final test: answer key & scores", "Stage 7", "Final test")
answer_box(s, Inches(0.5), Inches(1.35), Inches(3.7), Inches(5.5),
           [f"{i + 1}.  {'abc'[a]})  {opts[a]}" for i, (_, opts, a) in enumerate(C.TEST_A)],
           size=16, title="Part A")
answer_box(s, Inches(4.4), Inches(1.35), Inches(4.3), Inches(5.5),
           [f"{i + 1}.  {a} — {ru}" for i, (_, a, ru) in enumerate(C.TEST_B)], size=15, title="Part B")
table(s, Inches(8.9), Inches(1.35), Inches(3.95), [("Score", "Result")] + C.SCALE, [1.0, 2.95],
      size=14, row_h=0.9)
notes(s, "Взаимопроверка в парах (обмен листами) или самопроверка. 1 балл за каждый правильный ответ, максимум 20.")

# 26. Wrap-up ------------------------------------------------------------------------------------
s = slide_base("Wrap-up: exit ticket", "Stage 8 · 2 min", "Wrap-up")
card(s, Inches(0.5), Inches(1.4), Inches(6.6), Inches(5.4), "Finish the sentences (say or write):",
     C.EXIT_TICKET, accent=ORANGE, fill=PALE_ORANGE, size=21, bullet="▸")
card(s, Inches(7.4), Inches(1.4), Inches(5.45), Inches(5.4), "Homework", [
    "Extra exercises A–D (next slides / handout)",
    "Learn the 20 words from Vocabulary 1 & 2",
    "Exercise D: email to a client (100–120 words)",
], accent=BLUE, size=19)
notes(s, """
2 мин (0:58–1:00). Каждый студент устно заканчивает одно предложение. Похвалите удачные идеи из кейса.
Домашнее задание: упражнения A–D из блока Extra practice (в handout). Ключи A–C — в конце презентации; упражнение D (письмо) — проверяет преподаватель.
""")

# 27+. Extra practice ----------------------------------------------------------------------------
section_slide("AFTER THE LESSON", "Extra practice", "Exercises A–D for homework or fast finishers · answer keys at the end",
              "Блок дополнительных упражнений. Используйте как домашнее задание, для сильных студентов, закончивших раньше, или для повторения на следующем уроке.")

s = slide_base("Exercise A: match the halves", "Homework", "Extra practice")
for i, (l, r) in enumerate(zip(C.EX_A_LEFT, C.EX_A_RIGHT)):
    y = Inches(1.4 + i * 0.67)
    rect(s, Inches(0.5), y, Inches(5.9), Inches(0.57), PALE_BLUE, MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, Inches(0.6), y, Inches(5.7), Inches(0.57), f"**{i + 1}.** {l}", size=16, anchor=MSO_ANCHOR.MIDDLE)
    rect(s, Inches(6.7), y, Inches(6.1), Inches(0.57), PALE_ORANGE, MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, Inches(6.8), y, Inches(5.9), Inches(0.57), f"**{'abcdefgh'[i]})** {r}", size=16,
         anchor=MSO_ANCHOR.MIDDLE)
notes(s, f"Ключ: {C.EX_A_KEY}. Попросите также определить тип условного предложения.")

s = slide_base("Exercise B: rewrite the sentences", "Homework", "Extra practice")
rows = [("#", "Sentence", "Start with")] + [(str(i + 1), a, b) for i, (a, b, _) in enumerate(C.EX_B)]
table(s, Inches(0.5), Inches(1.4), Inches(12.3), rows, [0.6, 9.2, 2.5], size=17, row_h=0.75)
notes(s, "Перефразирование: реальная ситуация → условное предложение. Подсказка: если в исходном предложении прошлое — используем 3-й тип, если настоящее — 2-й, если возможное будущее — 1-й.")

s = slide_base("Exercise C: unless, as long as, provided that…", "Homework", "Extra practice")
rect(s, Inches(0.5), Inches(1.35), Inches(12.3), Inches(0.75), PALE_ORANGE, MSO_SHAPE.ROUNDED_RECTANGLE).adjustments[0] = 0.2
text(s, Inches(0.7), Inches(1.35), Inches(11.9), Inches(0.75), C.EX_C_OPTIONS, size=20, bold=True,
     color=NAVY, anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER)
text(s, Inches(0.5), Inches(2.4), Inches(12.3), Inches(4.5), [q for q, _ in C.EX_C], size=20,
     bullet="num", spacing=14)
notes(s, "Ключ: " + "; ".join(f"{i + 1} {a}" for i, (_, a) in enumerate(C.EX_C))
      + "\nas soon as — «как только»; when — «когда/всякий раз когда»; unless = if not.")

s = slide_base("Exercise D: write an email", "Homework", "Extra practice")
text(s, Inches(0.5), Inches(1.4), Inches(12.3), Inches(0.9), C.EX_D[0], size=21, bold=True, color=BLUE)
card(s, Inches(0.5), Inches(2.4), Inches(7.3), Inches(4.4), "Include:", C.EX_D[1:], accent=BLUE, size=20,
     bullet="✓")
card(s, Inches(8.1), Inches(2.4), Inches(4.75), Inches(4.4), "Useful phrases", [
    "I’m writing to inform you that…",
    "Unfortunately, …",
    "We apologise for any inconvenience.",
    "Please let me know if…",
    "Kind regards,",
], accent=ORANGE, fill=PALE_ORANGE, size=18, bullet="▸")
notes(s, """
Письменное задание, проверяет преподаватель. Критерии: 4 типа условных предложений использованы корректно (4 балла), 5+ слов из урока (3 балла), структура и вежливый тон делового письма (3 балла).
Можно использовать письмо Марка Тейлора с этапа Reading как образец.
""")

s = slide_base("Answer keys: exercises A–C", "Homework", "Extra practice")
answer_box(s, Inches(0.5), Inches(1.35), Inches(3.0), Inches(5.5),
           [p for p in C.EX_A_KEY.split(" · ")], size=18, title="A")
answer_box(s, Inches(3.7), Inches(1.35), Inches(5.7), Inches(5.5),
           [f"{i + 1}. {k}" for i, (_, _, k) in enumerate(C.EX_B)], size=14, title="B")
answer_box(s, Inches(9.6), Inches(1.35), Inches(3.25), Inches(5.5),
           [f"{i + 1}. {a}" for i, (_, a) in enumerate(C.EX_C)], size=15, title="C")
notes(s, "Ключи к домашним упражнениям. Показывайте на следующем уроке при проверке ДЗ.")

out = Path(__file__).with_name("conditionals_logistics_B1.pptx")
prs.save(out)
print(f"Saved {out} ({len(prs.slides)} slides)")
