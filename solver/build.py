#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Сборка данных комплекта.

1. Запускает verify_sequences.py (эталонные модельные последовательности) в qa/sequences_check/.
2. Строит список последовательностей для анимации из verified_data.json.
3. Составляет задачи линии 27; эталоны получает решателем bio.solve().
4. Проверяет задачи (слово поздравления не встречается в условии, баллы, уникальность фраз...).
5. Пишет data/sequences.json, data/data.js, tasks/source/tasks.json,
   tasks/tasks_student.html, tasks/tasks_teacher.html, qa/logs/python_build.log.

Запуск из корня комплекта: python3 solver/build.py
"""
import base64
import html
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "solver"))
import bio  # noqa: E402

AUTHOR = "Составитель: Фофанова Е.Г."
DISCLAIMER = "Тренировочный материал, не является официальным вариантом ФИПИ"
MODEL_NOTE = "Модельная учебная последовательность"
P = "ʹ"

LOG = []
ERRORS = []


def check(cond, msg):
    LOG.append(("OK   " if cond else "FAIL ") + msg)
    if not cond:
        ERRORS.append(msg)


def enc(obj):
    raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
    return base64.b64encode(bytes(b ^ 42 for b in raw)).decode("ascii")


def c(s):
    return bio.cyr(s)


def nuc(s, five_first=True):
    return f"5{P}-{c(s)}-3{P}" if five_first else f"3{P}-{c(s)}-5{P}"


def pep_str(lst):
    return "-".join(lst)


# ---------------------------------------------------------------- 1. эталонная проверка
def run_reference():
    wd = os.path.join(ROOT, "qa", "sequences_check")
    os.makedirs(wd, exist_ok=True)
    r = subprocess.run([sys.executable, os.path.join(ROOT, "solver", "verify_sequences.py")],
                       cwd=wd, capture_output=True, text=True)
    check(r.returncode == 0, "verify_sequences.py завершился с кодом 0 (ошибок 0)")
    tail = [l for l in r.stdout.splitlines() if l.startswith("ИТОГО")]
    LOG.append("     verify_sequences.py: " + (tail[0] if tail else "нет итоговой строки"))
    with open(os.path.join(wd, "verified_data.json"), encoding="utf-8") as f:
        return json.load(f)


# Последовательности, напечатанные в промпте заказчика (для сверки с выводом verify_sequences.py)
PROMPT_DNA = {
    "M1": ("ТЦАЦЦГАТГГАГАГГАГАТАЦТГЦЦАЦАГГАТЦТЦТАЦГАТГГЦЦАГТТААГТЦГГА",
           "АГТГГЦТАЦЦТЦТЦЦТЦТАТГАЦГГТГТЦЦТАГАГАТГЦТАЦЦГГТЦААТТЦАГЦЦТ"),
    "M2": ("ЦАЦГЦЦЦЦГЦЦТТАЦААЦГАГТГГТАЦГАГГЦААГА", "ГТГЦГГГГЦГГААТГТТГЦТЦАЦЦАТГЦТЦЦГТТЦТ"),
    "M3": ("ТГТЦАЦЦГААТТТЦААЦГАТГГЦЦТЦА", "АЦАГТГГЦТТАААГТТГЦТАЦЦГГАГТ"),
    "M3mut": ("ТГТЦААЦГААТТТЦААЦГАТГГЦЦТЦА", "АЦАГТТГЦТТАААГТТГЦТАЦЦГГАГТ"),
    "MAKE A WISH": ("ГЦЦАААТГГЦААААГААГЦЦТГГАТАТЦГЦАТТАГТГГГГ", "ЦГГТТТАЦЦГТТТТЦТТЦГГАЦЦТАТАГЦГТААТЦАЦЦЦЦ"),
    "MERRY NEW YEAR": ("АТЦАТГГАГАГАЦГТТАЦААЦГАГТГГТАЦГАГГЦТЦГГТАГТТАЦАГЦ",
                       "ТАГТАЦЦТЦТЦТГЦААТГТТГЦТЦАЦЦАТГЦТЦЦГАГЦЦАТЦААТГТЦГ"),
    "NEW YEAR WISH": ("ААЦГАГТГГТАЦГАГГЦАЦГЦТГГАТАТЦГЦАЦ", "ТТГЦТЦАЦЦАТГЦТЦЦГТГЦГАЦЦТАТАГЦГТГ"),
    "DEAR SANTA": ("ГАЦГААГЦГАГГАГЦГЦГААТАЦТГЦГ", "ЦТГЦТТЦГЦТЦЦТЦГЦГЦТТАТГАЦГЦ"),
    "WINTER MAGIC": ("ТГГАТЦААТАЦЦГАГАГГАТГГЦТГГААТАТГТ", "АЦЦТАГТТАТГГЦТЦТЦЦТАЦЦГАЦЦТТАТАЦА"),
    "NEW YEAR TREE": ("ААЦГАГТГГТАЦГАГГЦГЦГААЦЦЦГЦГААГАГ", "ТТГЦТЦАЦЦАТГЦТЦЦГЦГЦТТГГГЦГЦТТЦТЦ"),
    "ELKA": ("ГААЦТЦАААГЦЦ", "ЦТТГАГТТТЦГГ"),
}
PROMPT_BONUS_MRNA = {
    "MAGIC": "АУГГЦГГГУАУАУГЦ", "MIRACLE": "АУГАУУЦГУГЦУУГУУУАГАА", "SANTA": "АГУГЦАААЦАЦУГЦУ",
    "GIFT": "ГГУАУУУУЦАЦА", "WISH": "УГГАУАУЦУЦАЦ", "TREE": "АЦГЦГГГААГАА",
    "PEACE": "ЦЦАГААГЦГУГЦГАА", "WINTER": "УГГАУЦААУАЦЦГААЦГЦ",
}
RU_WORDS = {"SNEG": "снег", "ELKA": "ёлка", "SCHASTYA": "счастья"}


# ---------------------------------------------------------------- 2. последовательности
def build_sequences(vd):
    seqs = []

    def add(sid, group, code, phrase, kind, mrna, utr5=0, coding_len=None, stop="", note="", ru=None):
        letters = phrase.replace(" ", "")
        if coding_len is None:
            coding_len = len(mrna) - utr5 - len(stop)
        coding = mrna[utr5:utr5 + coding_len]
        pep = bio.translate(coding)
        check(pep == letters, f"[{code}] решатель bio.py транслирует кодирующую часть в {letters} (получено {pep})")
        if kind == "orf":
            orf = bio.first_orf(mrna)
            check(orf is not None and orf["start"] == utr5 and len(orf["coding"]) == coding_len and orf["stop"] == stop,
                  f"[{code}] решатель bio.py: рамка начинается с первого АУГ молекулы и кончается стоп-кодоном {c(stop)}")
        sense = mrna.replace("U", "T")
        seqs.append({
            "id": sid, "group": group, "code": code, "kind": kind,
            "length_aa": len(letters), "mrna": mrna, "sense": sense, "template_3to5": bio.comp_dna(sense),
            "utr5": utr5, "coding_len": coding_len, "stop": stop, "note": note,
            "model": MODEL_NOTE,
            "secret": enc({"phrase": phrase, "letters": letters, "ru": ru}),
            "phrase": phrase, "letters": letters, "ru": ru,
        })

    m1, m2, m3 = vd["models"]
    add("m1", "Основные модели", "Модель 1", "MERRY CHRISTMAS", "orf", m1["mrna"], len(m1["five_utr"]),
        len(m1["coding"]), m1["stop"], "Полная открытая рамка: 5ʹ-НТО — АУГ — кодирующая часть — стоп — 3ʹ-НТО. "
        "Внутренний АУГ (12-й кодон) кодирует Мет внутри цепи и не является вторым стартом.")
    add("m2", "Основные модели", "Модель 2", "HAPPY NEW YEAR", "fragment", m2["mrna"],
        note="Фрагмент полипептида: участок гена без старт- и стоп-кодонов.")
    add("m3", "Основные модели", "Модель 3", "CHRISTMAS", "fragment", m3["mrna"],
        note="Модельный РНК-содержащий вирус: (+)РНК служит иРНК; ДНК получена обратной транскрипцией.")
    add("m3mut", "Основные модели", "Модель 3 (мутант)", "CQRISTMAS", "fragment", m3["mut_rna"],
        note="Мутантный ген: в 6-м нуклеотиде смысловой цепи Ц→А, второй кодон ЦАЦ→ЦАА (гис→глн).")
    for w, v in vd["bonus"].items():
        add("bonus-" + w.lower(), "Бонусные слова", "Бонус " + w.title(), w, "fragment", v["mrna"],
            note="Вне рамки есть стоп-триплет УГА (стык Мет–Иле); в рамке стоп-кодонов нет." if v["any_stop_triplet"] else "")
    for i, e in enumerate(vd["catalog"]["orf"], 1):
        note = ""
        if e["internal_M_positions_1based"]:
            note = (f"Внутренний Мет в позиции {', '.join(map(str, e['internal_M_positions_1based']))}: "
                    "старт — только первый АУГ от 5ʹ-конца.")
        if e["relaxed_stop_rule"]:
            note += " Вне рамки неизбежен стоп-триплет УГА (Мет–Иле); в рамке стопов нет."
        add(f"a{i}", "Каталог А — полная рамка", f"А-{i}", e["phrase"], "orf", e["mrna"], len(e["five_utr"]),
            len(e["coding"]), e["stop"], note.strip())
    for i, e in enumerate(vd["catalog"]["fragment"], 1):
        note = ""
        if e["internal_M_positions_1based"]:
            note = f"Внутренний Мет в позиции {', '.join(map(str, e['internal_M_positions_1based']))} — обычная аминокислота, не старт."
        add(f"b{i}", "Каталог Б — фрагменты", f"Б-{i}", e["phrase"], "fragment", e["mrna"], note=note)
    for i, e in enumerate(vd["catalog"]["ru"], 1):
        add(f"v{i}", "Каталог В — русские слова транслитом", f"В-{i}", e["phrase"], "fragment", e["mrna"],
            ru=RU_WORDS[e["phrase"]], note="Транслит русского слова.")

    # сверка с промптом
    by_phrase = {s["phrase"]: s for s in seqs}
    mapping = {"M1": "MERRY CHRISTMAS", "M2": "HAPPY NEW YEAR", "M3": "CHRISTMAS", "M3mut": "CQRISTMAS"}
    for k, (top, bottom) in PROMPT_DNA.items():
        s = by_phrase[mapping.get(k, k)]
        check(c(s["sense"]) == top and c(s["template_3to5"]) == bottom,
              f"[{s['code']}] ДНК из verified_data.json совпадает с ДНК, напечатанной в промпте")
    for w, m in PROMPT_BONUS_MRNA.items():
        check(c(by_phrase[w]["mrna"]) == m, f"[бонус {w}] иРНК совпадает с таблицей бонусных слов промпта")
    demo = ["CGAAGGTGACAATGT", "ACGCCTACTGCATAGGCAAGCACCTGATAGGC", "GCTTCCACTGTTACA"]
    for s in seqs:
        bad = [d for d in demo if d in s["sense"] or d in s["template_3to5"][::-1] or d in s["template_3to5"]]
        if bad:
            check(False, f"[{s['code']}] совпадение с цепью демоверсии: {bad}")
    check(True, f"ни одна из {len(seqs)} последовательностей не содержит цепей демоверсии 2027")
    return seqs, by_phrase


# ---------------------------------------------------------------- 3. задачи
ZACHIN = ("Известно, что синтез нуклеиновых кислот начинается с 5ʹ конца, рибосома движется по иРНК "
          "в направлении от 5ʹ к 3ʹ концу, а все виды РНК синтезируются на ДНК-матрице.")
ANTIPAR = ("Известно, что комплементарные цепи нуклеиновых кислот антипараллельны "
           "(5ʹ концу одной цепи соответствует 3ʹ конец другой цепи).")
ENDING = ("Ответ поясните. Для решения задания используйте таблицу генетического кода. "
          "При написании нуклеиновых кислот указывайте направление цепи.")

F_MRNA = {"key": "mrna", "kind": "nucleic", "label": "Последовательность иРНК (с концами 5ʹ и 3ʹ)", "expect": ["mrna"]}
F_AC = {"key": "anticodons", "kind": "anticodons",
        "label": "Антикодоны тРНК (5ʹ→3ʹ) через запятую, в порядке участия в синтезе", "expect": "anticodons"}
F_PEP = {"key": "peptide", "kind": "peptide", "label": "Последовательность аминокислот (через дефис, напр.: ала-про-асп)",
         "expect": "peptide"}
F_DNA = {"key": "dna", "kind": "dna2", "label": "Двуцепочечный фрагмент ДНК (верхняя цепь 5ʹ→3ʹ, нижняя 3ʹ→5ʹ)",
         "expect": ["dna_sense", "dna_template"]}


def strand_pick(dep="dna", label="Какая из записанных вами цепей матричная (транскрибируемая)?"):
    return {"key": "tpl", "kind": "strandpick", "dep": dep, "label": label, "expect": "dna_template",
            "options": [["top", "верхняя"], ["bottom", "нижняя"]]}


def scale_for(n):
    words = {1: "один", 2: "два", 3: "три", 4: "четыре", 5: "пять"}
    rows = []
    for score in (3, 2, 1):
        k = n - (3 - score)
        if k == n:
            rows.append((f"Ответ включает в себя все названные выше элементы, не содержит биологических ошибок", 3, k))
        elif k >= 1:
            w = words[k]
            tail = "который не содержит" if k == 1 else "которые не содержат"
            rows.append((f"Ответ включает в себя {w} из названных выше элементов, {tail} биологических ошибок", score, k))
    if n - 3 >= 1:
        rows.append((f"Ответ включает в себя {'не более ' + words[n - 3] if n - 3 > 1 else words[1]} из названных выше "
                     f"элементов, ИЛИ все элементы ответа записаны неверно", 0, 0))
    else:
        rows.append(("Все элементы ответа записаны неверно", 0, 0))
    return rows


def dna_block(top, bottom, label=""):
    return {"seq": [f"5{P}-{c(top)}-3{P}", f"3{P}-{c(bottom)}-5{P}"], "label": label}


def make_tasks(by):
    tasks = []

    def S(phrase):
        return by[phrase]

    # 1. Полная ОРС — модель 1
    s = S("MERRY CHRISTMAS")
    tasks.append(dict(
        id="t1", title="Полная открытая рамка считывания", phrase="MERRY CHRISTMAS", seq_code=s["code"],
        input={"type": "orf_dna", "top": s["sense"], "bottom": s["template_3to5"], "template": "bottom"},
        condition=[
            {"p": ZACHIN},
            {"p": "Фрагмент молекулы ДНК, содержащий участок гена, имеет следующую последовательность нуклеотидов "
                  "(нижняя цепь матричная (транскрибируемая)):"},
            dna_block(s["sense"], s["template_3to5"]),
            {"p": "Синтез полипептида начинается с первого (ближайшего к 5ʹ концу иРНК) кодона АУГ и заканчивается "
                  "стоп-кодоном. Определите последовательность иРНК, открытую рамку считывания и последовательность "
                  "аминокислот в синтезируемом полипептиде. Объясните, почему трансляция начинается не с первого "
                  "нуклеотида иРНК. " + ENDING},
        ],
        fields=[F_MRNA, {"key": "orf", "kind": "nucleic", "label": "Открытая рамка считывания (от АУГ до стоп-кодона, с концами)",
                         "expect": ["orf", "orf_nostop"]}, F_PEP],
        elements=[("mrna", ["mrna"]), ("orf", ["orf"]), ("peptide", ["peptide"])],
    ))
    # 2. Фрагмент по ДНК — модель 2
    s = S("HAPPY NEW YEAR")
    tasks.append(dict(
        id="t2", title="Фрагмент полипептида по ДНК", phrase="HAPPY NEW YEAR", seq_code=s["code"],
        input={"type": "frag_dna", "top": s["sense"], "bottom": s["template_3to5"], "template": "bottom"},
        condition=[
            {"p": ZACHIN},
            {"p": "Фрагмент молекулы ДНК, кодирующий фрагмент полипептида, имеет следующую последовательность "
                  "нуклеотидов (нижняя цепь матричная):"},
            dna_block(s["sense"], s["template_3to5"]),
            {"p": "Определите последовательность иРНК, антикодоны молекул тРНК в порядке их участия в биосинтезе "
                  "и последовательность аминокислот во фрагменте полипептида. " + ENDING},
        ],
        fields=[F_MRNA, F_AC, F_PEP],
        elements=[("mrna", ["mrna"]), ("anticodons", ["anticodons"]), ("peptide", ["peptide"])],
    ))
    # 3. Обратная задача — антикодоны → ДНК
    s = S("NEW YEAR WISH")
    acs = [bio.anticodon(x) for x in bio.codons(s["mrna"])]
    tasks.append(dict(
        id="t3", title="От антикодонов тРНК к ДНК", phrase="NEW YEAR WISH", seq_code=s["code"],
        input={"type": "anticodons_to_dna", "anticodons": acs},
        condition=[
            {"p": ZACHIN + " " + ANTIPAR},
            {"p": "В биосинтезе фрагмента полипептида участвовали молекулы тРНК с антикодонами (антикодоны записаны "
                  "в направлении от 5ʹ к 3ʹ концу, в порядке их участия в биосинтезе):"},
            {"seq": [", ".join(c(a) for a in acs)], "label": ""},
            {"p": "Определите последовательность участка иРНК, двуцепочечного фрагмента ДНК (укажите, какая цепь "
                  "матричная) и последовательность аминокислот во фрагменте полипептида. " + ENDING},
        ],
        fields=[F_MRNA, F_DNA, strand_pick(), F_PEP],
        elements=[("mrna", ["mrna"]), ("dna", ["dna"]), ("tpl", ["tpl"]), ("peptide", ["peptide"])],
    ))
    # 4. Определение матричной цепи (верхняя цепь — матричная, это не сообщается)
    s = S("DEAR SANTA")
    top = bio.revcomp_dna(s["sense"])
    bottom = bio.comp_dna(top)
    first = bio.AA[s["letters"][0]][0]
    tasks.append(dict(
        id="t4", title="Какая цепь матричная?", phrase="DEAR SANTA", seq_code=s["code"],
        input={"type": "which_strand", "top": top, "bottom": bottom, "first_aa": first},
        condition=[
            {"p": ZACHIN + " " + ANTIPAR},
            {"p": "Фрагмент молекулы ДНК, кодирующий фрагмент полипептида, имеет следующую последовательность нуклеотидов:"},
            dna_block(top, bottom),
            {"p": f"Известно, что фрагмент полипептида начинается с аминокислоты {first}. Установите, какая цепь "
                  "ДНК является матричной (транскрибируемой), и объясните почему. Определите последовательность иРНК "
                  "и последовательность аминокислот во фрагменте полипептида. " + ENDING},
        ],
        fields=[{"key": "side", "kind": "choice", "label": "Матричная цепь", "expect": "template_side",
                 "options": [["top", "верхняя"], ["bottom", "нижняя"]]}, F_MRNA, F_PEP],
        elements=[("side", ["side"]), ("mrna", ["mrna"]), ("peptide", ["peptide"])],
    ))
    # 5. Вирусная (+)РНК
    s = S("WINTER MAGIC")
    tasks.append(dict(
        id="t5", title="Вирусная (+)РНК и обратная транскрипция", phrase="WINTER MAGIC", seq_code=s["code"],
        input={"type": "viral", "plus_rna": s["mrna"]},
        condition=[
            {"p": ZACHIN + " " + ANTIPAR},
            {"p": "Геном модельного РНК-содержащего вируса представлен одноцепочечной (+)РНК, и она же служит иРНК. "
                  "Обратная транскриптаза синтезирует на (+)РНК комплементарную цепь ДНК — (−)ДНК, а на ней — вторую "
                  "цепь, (+)ДНК. Вирусная иРНК транскрибируется с (−)ДНК. Фрагмент (+)РНК вируса имеет последовательность:"},
            {"seq": [nuc(s["mrna"])], "label": ""},
            {"p": "Определите последовательность двуцепочечного фрагмента ДНК, укажите, какая из цепей служит "
                  "матрицей для синтеза вирусной иРНК, и определите последовательность аминокислот во фрагменте "
                  "вирусного полипептида. " + ENDING},
        ],
        fields=[F_DNA, strand_pick(label="Какая из записанных вами цепей — матрица для иРНК ((−)ДНК)?"), F_PEP],
        elements=[("dna", ["dna"]), ("tpl", ["tpl"]), ("peptide", ["peptide"])],
    ))
    # 6. Точечная мутация — модель 3
    mut = S("CQRISTMAS")
    tasks.append(dict(
        id="t6", title="Точечная мутация", phrase="CHRISTMAS", seq_code="Модель 3",
        input={"type": "mutation", "top": mut["sense"], "bottom": mut["template_3to5"], "template": "bottom",
               "pos": 6, "orig_nt": "C"},
        condition=[
            {"p": ZACHIN},
            {"p": "В результате мутации во фрагменте гена произошла замена одного нуклеотида. Фрагмент мутантного "
                  "гена имеет следующую последовательность нуклеотидов (нижняя цепь матричная):"},
            dna_block(mut["sense"], mut["template_3to5"]),
            {"p": "Известно, что до мутации шестым нуклеотидом верхней цепи (считая от 5ʹ конца) был цитозин (Ц). "
                  "Определите последовательность иРНК мутантного гена и последовательность аминокислот во фрагменте "
                  "полипептида, синтезируемого по мутантному гену. Определите последовательность иРНК и фрагмента "
                  "полипептида до мутации. Как изменилась первичная структура белка? Назовите тип мутации. " + ENDING},
        ],
        fields=[F_MRNA, dict(F_PEP, label="Фрагмент полипептида мутантного гена"),
                {"key": "orig_mrna", "kind": "nucleic", "label": "иРНК до мутации (с концами)", "expect": ["orig_mrna"]},
                {"key": "orig_peptide", "kind": "peptide", "label": "Фрагмент полипептида до мутации", "expect": "orig_peptide"},
                {"key": "mtype", "kind": "choice", "label": "Тип мутации", "expect_value": "missense",
                 "options": [["", "— выберите —"],
                             ["missense", "генная (точечная) мутация: замена нуклеотида, заменяется одна аминокислота"],
                             ["frameshift", "генная мутация со сдвигом рамки считывания (вставка/выпадение)"],
                             ["nonsense", "замена нуклеотида с образованием стоп-кодона"],
                             ["silent", "замена нуклеотида без замены аминокислоты"],
                             ["chromosomal", "хромосомная мутация"]]}],
        elements=[("mrna", ["mrna"]), ("peptide", ["peptide"]), ("orig", ["orig_mrna", "orig_peptide"]), ("mtype", ["mtype"])],
    ))
    # 7. ОРС, верхняя цепь матричная
    s = S("MERRY NEW YEAR")
    top = bio.revcomp_dna(s["sense"])
    tasks.append(dict(
        id="t7", title="Рамка считывания: верхняя цепь матричная", phrase="MERRY NEW YEAR", seq_code=s["code"],
        input={"type": "orf_dna", "top": top, "bottom": bio.comp_dna(top), "template": "top"},
        condition=[
            {"p": ZACHIN + " " + ANTIPAR},
            {"p": "Фрагмент молекулы ДНК, содержащий участок гена, имеет следующую последовательность нуклеотидов "
                  "(верхняя цепь матричная (транскрибируемая)):"},
            dna_block(top, bio.comp_dna(top)),
            {"p": "Синтез полипептида начинается с первого (ближайшего к 5ʹ концу иРНК) кодона АУГ и заканчивается "
                  "стоп-кодоном. Определите последовательность иРНК, открытую рамку считывания и последовательность "
                  "аминокислот в синтезируемом полипептиде. " + ENDING},
        ],
        fields=[F_MRNA, {"key": "orf", "kind": "nucleic", "label": "Открытая рамка считывания (от АУГ до стоп-кодона, с концами)",
                         "expect": ["orf", "orf_nostop"]}, F_PEP],
        elements=[("mrna", ["mrna"]), ("orf", ["orf"]), ("peptide", ["peptide"])],
    ))
    # 8. Дана только матричная цепь в направлении 5'→3'
    s = S("NEW YEAR TREE")
    tpl = bio.revcomp_dna(s["sense"])
    tasks.append(dict(
        id="t8", title="Матричная цепь записана 5ʹ→3ʹ", phrase="NEW YEAR TREE", seq_code=s["code"],
        input={"type": "template_only", "template": tpl, "written": "5to3"},
        condition=[
            {"p": ZACHIN + " " + ANTIPAR},
            {"p": "Фрагмент матричной (транскрибируемой) цепи ДНК, кодирующий фрагмент полипептида, имеет следующую "
                  "последовательность нуклеотидов:"},
            {"seq": [nuc(tpl)], "label": ""},
            {"p": "Определите последовательность иРНК, антикодоны молекул тРНК в порядке их участия в биосинтезе "
                  "и последовательность аминокислот во фрагменте полипептида. " + ENDING},
        ],
        fields=[F_MRNA, F_AC, F_PEP],
        elements=[("mrna", ["mrna"]), ("anticodons", ["anticodons"]), ("peptide", ["peptide"])],
    ))
    # 9. Бонусная «открытка»
    s = S("GIFT")
    tasks.append(dict(
        id="t9", title="Бонусная «открытка»", phrase="GIFT", seq_code=s["code"],
        input={"type": "frag_dna", "top": s["sense"], "bottom": s["template_3to5"], "template": "bottom"},
        condition=[
            {"p": ZACHIN},
            {"p": "Под ёлкой нашлась «открытка» — короткий фрагмент молекулы ДНК, кодирующий фрагмент полипептида "
                  "(нижняя цепь матричная):"},
            dna_block(s["sense"], s["template_3to5"]),
            {"p": "Определите последовательность иРНК, антикодоны молекул тРНК в порядке их участия в биосинтезе "
                  "и последовательность аминокислот во фрагменте полипептида. " + ENDING},
        ],
        fields=[F_MRNA, F_AC, F_PEP],
        elements=[("mrna", ["mrna"]), ("anticodons", ["anticodons"]), ("peptide", ["peptide"])],
    ))
    # 10. Разминка — каталог В, матричная цепь 3'→5'
    s = S("ELKA")
    tasks.append(dict(
        id="t10", title="Разминка: короткий фрагмент", phrase="ELKA", seq_code=s["code"],
        input={"type": "template_only", "template": s["template_3to5"], "written": "3to5"},
        condition=[
            {"p": ZACHIN},
            {"p": "Фрагмент матричной (транскрибируемой) цепи ДНК имеет следующую последовательность нуклеотидов:"},
            {"seq": [nuc(s["template_3to5"], five_first=False)], "label": ""},
            {"p": "Определите последовательность иРНК, антикодоны молекул тРНК в порядке их участия в биосинтезе "
                  "и последовательность аминокислот во фрагменте полипептида. " + ENDING},
        ],
        fields=[F_MRNA, F_AC, F_PEP],
        elements=[("mrna", ["mrna"]), ("anticodons", ["anticodons"]), ("peptide", ["peptide"])],
    ))
    return tasks


def element_text(task, key, a):
    t = task["input"]["type"]
    if key == "mrna":
        pre = "иРНК мутантного гена" if t == "mutation" else ("последовательность (+)РНК = иРНК" if t == "viral" else "последовательность иРНК")
        txt = f"{pre}: {nuc(a['mrna'])}"
        if t == "orf_dna":
            txt += (" (иРНК комплементарна " + ("верхней" if task["input"]["template"] == "top" else "нижней")
                    + " матричной цепи и антипараллельна ей)")
        return txt
    if key == "orf":
        n = len(a["utr5"])
        return (f"открытая рамка считывания: {nuc(a['orf'])} (или в явном виде указана на последовательности иРНК); "
                f"начинается с первого от 5ʹ конца кодона АУГ (нуклеотиды {n + 1}–{n + 3} иРНК), заканчивается "
                f"стоп-кодоном {c(a['stop'])}; участки 5ʹ-{c(a['utr5'])}-3ʹ и 5ʹ-{c(a['utr3'])}-3ʹ не транслируются "
                f"(допускается запись рамки без стоп-кодона: {nuc(a['orf_nostop'])})")
    if key == "anticodons":
        return f"антикодоны тРНК (5ʹ→3ʹ): {', '.join(c(x) for x in a['anticodons'])}"
    if key == "peptide":
        if t == "orf_dna":
            return f"последовательность полипептида: {pep_str(a['peptide'])}"
        if t == "mutation":
            return f"фрагмент полипептида мутантного гена: {pep_str(a['peptide'])}"
        return f"фрагмент полипептида: {pep_str(a['peptide'])}"
    if key == "dna":
        pre = ("двуцепочечная ДНК: верхняя цепь — (+)ДНК, нижняя — (−)ДНК" if t == "viral"
               else "двуцепочечный фрагмент ДНК (верхняя цепь смысловая, нижняя матричная)")
        return (f"{pre}:<br>{nuc(a['dna_sense'])}<br>{nuc(bio.comp_dna(a['dna_sense']), five_first=False)}")
    if key == "tpl":
        if t == "viral":
            return ("матрицей для синтеза вирусной иРНК служит (−)ДНК — цепь, комплементарная (+)РНК: "
                    f"{nuc(bio.comp_dna(a['dna_sense']), five_first=False)}")
        return ("матричная цепь — комплементарная иРНК (в записи выше — нижняя, "
                f"{nuc(bio.comp_dna(a['dna_sense']), five_first=False)}); смысловая цепь совпадает с иРНК с заменой У на Т")
    if key == "side":
        alt = a["alt_first_aa"]
        other = "bottom" if a["template_side"] == "top" else "top"
        name = {"top": "верхняя", "bottom": "нижняя"}
        return (f"матричная цепь — {name[a['template_side']]}: только при транскрипции с неё первый кодон иРНК "
                f"кодирует {alt[a['template_side']]}; если бы матричной была {name[other]} цепь, первым кодоном был бы "
                f"кодон аминокислоты {alt[other]}")
    if key == "orig":
        i = a["mut_codon_index_1based"]
        return (f"до мутации: иРНК {nuc(a['orig_mrna'])}, фрагмент полипептида {pep_str(a['orig_peptide'])}; "
                f"изменился {i}-й кодон {c(a['orig_codon'])}→{c(a['mut_codon'])}, "
                f"аминокислота {a['orig_peptide'][i - 1]} заменена на {a['peptide'][i - 1]}")
    if key == "mtype":
        return ("тип мутации — генная (точечная) мутация, замена одного нуклеотида; в полипептиде заменена "
                "одна аминокислота (миссенс-мутация), длина полипептида не изменилась")
    raise KeyError(key)


def hints_for(task, a):
    t = task["input"]["type"]
    h = []
    if t in ("orf_dna", "frag_dna", "mutation"):
        side = task["input"]["template"]
        if side == "top":
            h.append("Матричная — верхняя цепь (5ʹ→3ʹ слева направо). иРНК антипараллельна ей, поэтому 5ʹ конец иРНК "
                     "находится напротив 3ʹ конца матрицы, то есть справа. Удобно прочитать матричную цепь справа "
                     "налево (3ʹ→5ʹ) и записывать комплементарные нуклеотиды.")
        else:
            h.append("Матричная — нижняя цепь (3ʹ→5ʹ слева направо). иРНК антипараллельна матрице и записывается "
                     "5ʹ→3ʹ над ней: А→У, Т→А, Г→Ц, Ц→Г.")
        h.append(f"Проверьте себя: иРНК начинается с 5ʹ-{c(a['mrna'][:3])}… — она совпадает со смысловой цепью ДНК, "
                 "только вместо Т стоит У.")
    if t == "orf_dna":
        h.append("Найдите первый от 5ʹ конца иРНК триплет АУГ — с него начинается рамка. Нуклеотиды перед ним "
                 "не транслируются. Делите иРНК на триплеты без перекрывания, начиная с этого АУГ.")
        h.append("Читайте кодоны до первого стоп-кодона (УАА, УАГ, УГА) в той же рамке. Если АУГ встречается "
                 "внутри рамки, это кодон метионина, а не новый старт.")
    if t in ("frag_dna", "template_only", "mutation") or (t == "viral"):
        h.append("Антикодон тРНК антипараллельно комплементарен кодону: кодону 5ʹ-УЦА-3ʹ соответствует антикодон "
                 "3ʹ-АГУ-5ʹ, который записывают 5ʹ→3ʹ: УГА.")
    if t == "template_only":
        if task["input"]["written"] == "5to3":
            h.insert(0, "Цепь дана в направлении 5ʹ→3ʹ. иРНК антипараллельна ей: 5ʹ конец иРНК соответствует 3ʹ концу "
                        "матрицы (последнему нуклеотиду справа). Переверните матрицу в направление 3ʹ→5ʹ и "
                        "запишите комплементарные нуклеотиды.")
        else:
            h.insert(0, "Матрица записана 3ʹ→5ʹ, значит иРНК 5ʹ→3ʹ пишется под ней по принципу комплементарности "
                        "(А→У, Т→А, Г→Ц, Ц→Г).")
        h.insert(1, f"Первый кодон иРНК — 5ʹ-{c(a['mrna'][:3])}-3ʹ.")
    if t == "anticodons_to_dna":
        h += ["Каждый антикодон запишите в направлении 3ʹ→5ʹ (переверните) и подберите комплементарные "
              "нуклеотиды — получится кодон 5ʹ→3ʹ. Пример: антикодон 5ʹ-УГА-3ʹ → кодон 5ʹ-УЦА-3ʹ.",
              f"Первый кодон иРНК — 5ʹ-{c(a['mrna'][:3])}-3ʹ. Кодоны записывайте подряд в порядке участия тРНК.",
              "Смысловая цепь ДНК совпадает с иРНК (У→Т) и записывается 5ʹ→3ʹ; матричная комплементарна иРНК "
              "и записывается под смысловой 3ʹ→5ʹ."]
    if t == "which_strand":
        h += ["Предположите, что матричная — нижняя цепь: тогда иРНК (5ʹ→3ʹ) совпадает с верхней цепью (Т→У). "
              "Какая аминокислота будет первой?",
              "Теперь предположите, что матричная — верхняя: иРНК строится от её 3ʹ конца (справа), то есть совпадает "
              "с нижней цепью, прочитанной справа налево. Сравните первую аминокислоту с условием.",
              "Цепь, при транскрипции которой первая аминокислота совпадает с условием, и есть матричная."]
    if t == "viral":
        h.insert(0, "(−)ДНК комплементарна (+)РНК и антипараллельна ей: под 5ʹ концом РНК — 3ʹ конец ДНК; "
                    "У в РНК соответствует А в ДНК, А — Т.")
        h.insert(1, "(+)ДНК комплементарна (−)ДНК, по последовательности совпадает с (+)РНК, только вместо У — Т. "
                    "Матрица для вирусной иРНК — (−)ДНК, поэтому иРНК совпадает с (+)РНК.")
        h.append("Внутренний кодон АУГ во фрагменте кодирует метионин; это не начало белка, а обычная аминокислота.")
    if t == "mutation":
        h.append("Сначала полностью решите задачу для мутантного гена. Затем восстановите в 6-й позиции верхней цепи "
                 "цитозин, найдите изменившийся кодон и сравните аминокислоты.")
        h.append("Определите тип мутации: изменилась одна аминокислота, длина полипептида та же, стоп-кодон "
                 "не возник.")
    h.append("Аминокислоты ищите по таблице: первое основание — слева, второе — сверху, третье — справа. "
             "Записывайте их строчными трёхбуквенными обозначениями через дефис.")
    return h


def solution_for(task, a):
    t = task["input"]["type"]
    inp = task["input"]
    st = []
    if t in ("orf_dna", "frag_dna", "mutation"):
        side = inp["template"]
        if side == "bottom":
            st.append(f"Матричная — нижняя цепь {nuc(inp['bottom'], False)}. По принципу комплементарности строим "
                      f"антипараллельную ей иРНК: {nuc(a['mrna'])}.")
        else:
            st.append(f"Матричная — верхняя цепь {nuc(inp['top'])}. Читаем её от 3ʹ конца к 5ʹ (справа налево): "
                      f"{nuc(inp['top'][::-1], False)}; комплементарная антипараллельная иРНК: {nuc(a['mrna'])}.")
    if t == "orf_dna":
        n = len(a["utr5"])
        st.append(f"Первый от 5ʹ конца триплет АУГ — нуклеотиды {n + 1}–{n + 3}; участок 5ʹ-{c(a['utr5'])}-3ʹ "
                  "не транслируется (5ʹ-нетранслируемая область).")
        st.append(f"Делим иРНК на триплеты от АУГ: {' '.join(c(x) for x in bio.codons(a['orf']))}. "
                  f"Последний — стоп-кодон {c(a['stop'])}; за ним 3ʹ-нетранслируемая область 5ʹ-{c(a['utr3'])}-3ʹ.")
        st.append(f"Открытая рамка считывания: {nuc(a['orf'])}.")
        st.append(f"По таблице генетического кода: {pep_str(a['peptide'])}. Стоп-кодон аминокислоту не кодирует.")
        if a["letters"].count("M") > 1:
            st.append("Внутри рамки есть ещё один кодон АУГ: он кодирует метионин внутри цепи; трансляция начинается "
                      "только с первого АУГ, поэтому более короткая рамка от внутреннего АУГ не рассматривается.")
    if t in ("frag_dna", "template_only", "mutation", "viral"):
        if t == "template_only":
            if inp["written"] == "5to3":
                st.append(f"Матричная цепь дана 5ʹ→3ʹ: {nuc(inp['template'])}. Переворачиваем: "
                          f"{nuc(inp['template'][::-1], False)}; комплементарная антипараллельная иРНК: {nuc(a['mrna'])}.")
            else:
                st.append(f"Матричная цепь {nuc(inp['template'], False)}; иРНК комплементарна и антипараллельна ей: "
                          f"{nuc(a['mrna'])}.")
        if t == "viral":
            st.append(f"(−)ДНК комплементарна (+)РНК и антипараллельна ей: {nuc(bio.comp_dna(a['dna_sense']), False)}.")
            st.append(f"(+)ДНК комплементарна (−)ДНК: {nuc(a['dna_sense'])}. Двуцепочечная ДНК: верхняя цепь — (+)ДНК, "
                      "нижняя — (−)ДНК.")
            st.append(f"Вирусная иРНК транскрибируется с (−)ДНК и совпадает с (+)РНК: {nuc(a['mrna'])}.")
        cods = bio.codons(a["mrna"])
        st.append("Кодоны иРНК: " + ", ".join(c(x) for x in cods) + ". Антикодоны тРНК — антипараллельно "
                  "комплементарны кодонам, записываем 5ʹ→3ʹ: " + ", ".join(c(bio.anticodon(x)) for x in cods) + ".")
        st.append(f"По таблице генетического кода фрагмент полипептида: {pep_str(a['peptide'])}.")
        if t == "viral" and "M" in a["letters"]:
            st.append("Кодон АУГ внутри фрагмента кодирует метионин; это обычная аминокислота внутри цепи.")
    if t == "mutation":
        i = a["mut_codon_index_1based"]
        st.append(f"До мутации шестой нуклеотид верхней (смысловой) цепи — Ц, значит {i}-й кодон иРНК был "
                  f"{c(a['orig_codon'])}, а стал {c(a['mut_codon'])}. иРНК до мутации: {nuc(a['orig_mrna'])}.")
        st.append(f"Фрагмент до мутации: {pep_str(a['orig_peptide'])}; после мутации: {pep_str(a['peptide'])}. "
                  f"Аминокислота {a['orig_peptide'][i - 1]} заменена на {a['peptide'][i - 1]}.")
        st.append("Это генная (точечная) мутация — замена одного нуклеотида; заменилась одна аминокислота "
                  "(миссенс-мутация), рамка считывания не сдвинулась, стоп-кодон не возник.")
    if t == "anticodons_to_dna":
        cods = [bio.codon_from_anticodon(x) for x in inp["anticodons"]]
        st.append("Переворачиваем каждый антикодон в направление 3ʹ→5ʹ и записываем комплементарные нуклеотиды: "
                  + ", ".join(f"{c(x)}→{c(y)}" for x, y in zip(inp["anticodons"], cods)) + ".")
        st.append(f"иРНК (кодоны подряд в порядке участия тРНК): {nuc(a['mrna'])}.")
        st.append(f"Смысловая цепь ДНК совпадает с иРНК (У→Т): {nuc(a['dna_sense'])}; матричная комплементарна "
                  f"иРНК: {nuc(bio.comp_dna(a['dna_sense']), False)}. Матричная — нижняя цепь этой записи.")
        st.append(f"По таблице генетического кода фрагмент полипептида: {pep_str(a['peptide'])}.")
    if t == "which_strand":
        alt = a["alt_first_aa"]
        st.append(f"Если матричная — нижняя цепь, иРНК совпадает с верхней (Т→У) и начинается с "
                  f"5ʹ-{c(inp['top'][:3].replace('T', 'U'))}… — первая аминокислота {alt['bottom']}.")
        st.append(f"Если матричная — верхняя цепь, иРНК строится от её 3ʹ конца и начинается с "
                  f"5ʹ-{c(bio.transcribe_template_5to3(inp['top'])[:3])}… — первая аминокислота {alt['top']}.")
        side = {"top": "верхняя", "bottom": "нижняя"}[a["template_side"]]
        st.append(f"По условию фрагмент начинается с {inp['first_aa']}, значит матричная — {side} цепь.")
        st.append(f"иРНК: {nuc(a['mrna'])}.")
        st.append(f"По таблице генетического кода фрагмент полипептида: {pep_str(a['peptide'])}.")
    return st


def finalize_tasks(tasks, by):
    out = []
    for n, t in enumerate(tasks, 1):
        a = bio.solve(t["input"])
        elems = [{"n": i + 1, "key": k, "fields": f, "text": element_text(t, k, a)} for i, (k, f) in enumerate(t["elements"])]
        scale = scale_for(len(elems))
        reveal = {"phrase": t["phrase"], "letters": t["phrase"].replace(" ", ""), "ru": RU_WORDS.get(t["phrase"].replace(" ", ""))}
        if t["input"]["type"] == "mutation":
            reveal["mutant_letters"] = a["mut_letters"]
        public_answers = {k: v for k, v in a.items() if k not in ("letters", "mut_letters", "orig_letters")}
        task = {
            "id": t["id"], "num": n, "title": t["title"], "seq_code": t["seq_code"], "model": MODEL_NOTE,
            "type": t["input"]["type"], "input": t["input"], "condition": t["condition"],
            "fields": t["fields"], "elements": elems,
            "scale": [{"text": x, "score": s, "count": k} for x, s, k in scale],
            "hints": hints_for(t, a), "solution": solution_for(t, a),
            "answers": public_answers, "secret": enc(reveal),
            "_reveal": reveal, "_letters": a["letters"], "_orig_letters": a.get("orig_letters"),
        }
        out.append(task)
    # ---- проверки задач
    phrases = [t["_reveal"]["phrase"] for t in out]
    check(len(out) >= 8, f"задач {len(out)} (не менее 8)")
    check(len(set(phrases)) == len(phrases), "фразы задач не повторяются внутри набора: " + ", ".join(phrases))
    types = {t["type"] for t in out}
    check(len(types) >= 7, f"типов задач {len(types)}: {', '.join(sorted(types))}")
    for t in out:
        tag = f"задача {t['num']} «{t['title']}»"
        exp = t["_reveal"]["letters"]
        got = t["_orig_letters"] if t["type"] == "mutation" else t["_letters"]
        check(got == exp, f"{tag}: однобуквенная запись решения совпадает с поздравлением {exp} (получено {got})")
        if t["type"] == "mutation":
            check(t["_letters"] != exp and sum(x != y for x, y in zip(t["_letters"], exp)) == 1,
                  f"{tag}: мутантный фрагмент {t['_letters']} отличается от {exp} одной буквой")
            check("*" not in t["_letters"], f"{tag}: мутация не создаёт стоп-кодон")
        text = " ".join(b.get("p", "") + " " + " ".join(b.get("seq", [])) for b in t["condition"]) + " " + t["title"]
        up = text.upper()
        words = [w for w in t["_reveal"]["phrase"].split()] + [exp]
        if t["_reveal"]["ru"]:
            words.append(t["_reveal"]["ru"].upper())
        leaked = [w for w in words if w.upper() in up]
        check(not leaked, f"{tag}: слова поздравления не встречаются в условии" + (f" (найдены: {leaked})" if leaked else ""))
        hint_text = " ".join(t["hints"]).upper()
        check(not [w for w in words if w.upper() in hint_text], f"{tag}: слова поздравления не встречаются в подсказках")
        check(MODEL_NOTE == t["model"], f"{tag}: помечена «{MODEL_NOTE}»")
        check(ZACHIN in text, f"{tag}: условие содержит типовой зачин ФИПИ")
        check(ENDING in text, f"{tag}: условие заканчивается концовкой про таблицу кода и направление цепей")
        seqs_in = [x for b in t["condition"] for x in b.get("seq", [])]
        check(all(("5ʹ" in x and "3ʹ" in x) or "," in x for x in seqs_in), f"{tag}: у всех цепей в условии подписаны концы 5ʹ и 3ʹ")
        if t["type"] not in ("anticodons_to_dna", "viral", "template_only"):
            check(any("матричн" in b.get("p", "") for b in t["condition"]) or t["type"] == "which_strand",
                  f"{tag}: в условии указано, какая цепь матричная")
        sc = [r["score"] for r in t["scale"]]
        n = len(t["elements"])
        expected = {3: [3, 2, 1, 0], 4: [3, 2, 1, 0], 5: [3, 2, 1, 0]}[n]
        counts = [r["count"] for r in t["scale"]][:3]
        check(max(sc) == 3 and sc == expected and counts == [n, n - 1, n - 2],
              f"{tag}: шкала {n} элемента(ов) → 3/2/1/0, максимум 3 балла ({list(zip(counts, sc))})")
        for e in t["elements"]:
            for f in e["fields"]:
                check(any(fd["key"] == f for fd in t["fields"]), f"{tag}: элемент {e['n']} связан с полем ответа «{f}»")
        # условие однозначно: для ОРС — старт с первого АУГ, внутренние АУГ упомянуты в решении
        if t["type"] == "orf_dna":
            check("первого (ближайшего к 5ʹ концу иРНК) кодона АУГ" in text, f"{tag}: условие указывает старт с первого АУГ")
    return out


# ---------------------------------------------------------------- 4. HTML для печати
FIPI_ROWS = "UCAG"


def code_table_html():
    th = "".join(f"<th>{c(b)}</th>" for b in FIPI_ROWS)
    rows = []
    for f in FIPI_ROWS:
        cells = []
        for s in FIPI_ROWS:
            items = []
            for t in FIPI_ROWS:
                aa = bio.CODE[f + s + t]
                items.append("—" if aa == "*" else bio.AA[aa][0].capitalize())
            cells.append("<td>" + "<br>".join(items) + "</td>")
        rows.append(f"<tr><th>{c(f)}</th>{''.join(cells)}<td class='third'>{'<br>'.join(c(t) for t in FIPI_ROWS)}</td></tr>")
    return (f"<table class='code'><caption>Генетический код (иРНК от 5ʹ к 3ʹ концу)</caption>"
            f"<tr><th rowspan='2'>Первое основание</th><th colspan='4'>Второе основание</th><th rowspan='2'>Третье основание</th></tr>"
            f"<tr>{th}</tr>{''.join(rows)}</table>"
            "<p class='small'>Правила пользования таблицей. Первый нуклеотид в триплете берётся из левого вертикального "
            "ряда, второй — из верхнего горизонтального ряда и третий — из правого вертикального. Там, где "
            "пересекутся линии, идущие от всех трёх нуклеотидов, и находится искомая аминокислота. «—» — стоп-кодон.</p>")


def condition_html(t):
    parts = []
    for b in t["condition"]:
        if "p" in b:
            parts.append(f"<p>{html.escape(b['p'])}</p>")
        else:
            parts.append("<pre class='seq'>" + "\n".join(html.escape(x) for x in b["seq"]) + "</pre>")
    return "".join(parts)


PRINT_CSS = """
@page { size: A4; margin: 16mm 14mm 18mm 14mm; }
body { font-family: "DejaVu Sans", "Segoe UI", Arial, sans-serif; color:#111; font-size: 11pt; line-height:1.4; margin:0 auto; max-width: 820px; padding: 12px; }
h1 { font-size: 17pt; margin: 0 0 4px; } h2 { font-size: 13pt; margin: 18px 0 6px; border-bottom: 1px solid #999; }
.meta { color:#333; font-size: 10pt; } .badge { display:inline-block; border:1px solid #555; padding:1px 6px; border-radius:4px; font-size:9pt; margin-right:6px;}
pre.seq { font-family: "DejaVu Sans Mono", Consolas, monospace; font-size: 10.5pt; background:#f4f6fa; padding:6px 8px; border-left:3px solid #2a4a80; white-space: pre-wrap; word-break: break-all; }
table.code { border-collapse: collapse; margin: 6px 0; font-size: 9.5pt; } table.code td, table.code th { border:1px solid #444; padding: 2px 6px; text-align:center; vertical-align: middle;}
table.code caption { font-weight: bold; margin-bottom: 3px; }
table.crit { border-collapse: collapse; width:100%; font-size: 10pt; } table.crit td, table.crit th { border:1px solid #444; padding: 4px 6px; vertical-align: top; }
.small { font-size: 9pt; color:#333; } .task { page-break-inside: auto; margin-bottom: 18px; }
.answer-lines { border-bottom: 1px solid #888; height: 22px; } .reveal { font-weight:bold; letter-spacing: 2px; }
.footer { position: fixed; bottom: 0; left: 0; right: 0; text-align: center; font-size: 8.5pt; color:#444; }
.header-run { position: fixed; top: 0; left: 0; right: 0; text-align: right; font-size: 8.5pt; color:#444; }
@media screen { .footer, .header-run { position: static; margin: 8px 0; } }
@media print { .task { page-break-before: always; } .task.first { page-break-before: avoid; } .no-print { display:none; } }
"""


def print_html(tasks, teacher):
    kind = "для учителя: эталоны, решения и критерии" if teacher else "для учащихся (без ответов)"
    out = [f"<!DOCTYPE html><html lang='ru'><head><meta charset='utf-8'><title>Задачи №27 — {kind}</title>"
           f"<style>{PRINT_CSS}</style></head><body>",
           f"<div class='header-run'>{AUTHOR} · {DISCLAIMER}</div>",
           f"<div class='footer'>{AUTHOR} · {DISCLAIMER} · Линия 27 ЕГЭ по биологии, новогодний тренажёр</div>",
           "<h1>Новогодние тренировочные задачи линии 27 ЕГЭ по биологии</h1>",
           f"<p class='meta'><b>{AUTHOR}</b><br>{DISCLAIMER}. Версия {kind}.<br>"
           "Все последовательности — модельные учебные последовательности, составленные для этой работы; "
           "они не являются последовательностями реальных генов или вирусов и не взяты из материалов ФИПИ. "
           "Задание линии 27 — с развёрнутым ответом, максимальный балл — 3.</p>",
           code_table_html()]
    if not teacher:
        out.append("<p class='small'>Подсказка к празднику: после решения переведите трёхбуквенные обозначения аминокислот "
                   "в однобуквенные (таблицу соответствия выдаёт учитель или тренажёр после проверки) — получится "
                   "зашифрованное поздравление.</p>")
    for t in tasks:
        cls = "task first" if t["num"] == 1 else "task"
        out.append(f"<div class='{cls}'><h2>Задача {t['num']}. {html.escape(t['title'])}</h2>"
                   f"<p><span class='badge'>{MODEL_NOTE}</span><span class='badge'>макс. 3 балла</span></p>")
        out.append(condition_html(t))
        if not teacher:
            out.append("<p><i>Ответ:</i></p>" + "<div class='answer-lines'></div>" * 8)
        else:
            out.append("<table class='crit'><tr><th>Содержание верного ответа и указания по оцениванию<br>"
                       "<span class='small'>(правильный ответ должен содержать следующие позиции)</span></th><th>Баллы</th></tr>"
                       "<tr><td>Схема решения задачи включает:<br>"
                       + "<br>".join(f"{e['n']}) {e['text']};" for e in t["elements"]) + "</td><td></td></tr>"
                       + "".join(f"<tr><td>{html.escape(r['text'])}</td><td>{r['score']}</td></tr>" for r in t["scale"])
                       + "<tr><td style='text-align:right'><i>Максимальный балл</i></td><td>3</td></tr></table>")
            out.append("<p><b>Пошаговое решение.</b></p><ol>" + "".join(f"<li>{html.escape(s)}</li>" for s in t["solution"]) + "</ol>")
            r = t["_reveal"]
            line = f"Праздничное раскрытие: {html.escape(r['letters'])} → <span class='reveal'>{html.escape(r['phrase'])}</span>"
            if r.get("ru"):
                line += f" (транслит русского слова «{r['ru']}»)"
            if r.get("mutant_letters"):
                line += f"; мутантный ген даёт {r['mutant_letters']}"
            out.append(f"<p>{line}</p>")
        out.append("</div>")
    out.append("</body></html>")
    return "".join(out)


# ---------------------------------------------------------------- main
def main():
    vd = run_reference()
    seqs, by = build_sequences(vd)
    tasks = finalize_tasks(make_tasks(by), by)
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "tasks", "source"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "qa", "logs"), exist_ok=True)

    def public_seq(s):
        return {k: v for k, v in s.items() if k not in ("phrase", "letters", "ru")}

    def public_task(t):
        return {k: v for k, v in t.items() if not k.startswith("_")}

    data = {
        "meta": {"title": "Новогодний биосинтез белка и задачи №27", "author": AUTHOR, "disclaimer": DISCLAIMER,
                 "model_note": "Все последовательности — модельные учебные последовательности, составленные для этой работы.",
                 "secret_encoding": "base64(UTF-8 JSON, каждый байт XOR 42) — чтобы поздравление не читалось в исходнике"},
        "code_order": bio.CODE_ORDER,
        "sequences": [public_seq(s) for s in seqs],
        "tasks": [public_task(t) for t in tasks],
        "forbidden": vd["catalog"]["forbidden"] + [{"phrase": w, "bad_letters": v["bad"]} for w, v in vd["words"].items() if not v["ok"]],
    }
    with open(os.path.join(ROOT, "data", "sequences.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    with open(os.path.join(ROOT, "data", "data.js"), "w", encoding="utf-8") as f:
        f.write("// Сгенерировано solver/build.py из solver/verify_sequences.py. Не редактировать вручную.\n")
        f.write("window.BIO_DATA = " + json.dumps(data, ensure_ascii=False) + ";\n")
    teacher_src = {"tasks": [{k: v for k, v in t.items()} for t in tasks]}
    for t in teacher_src["tasks"]:
        t["reveal"] = t.pop("_reveal")
        t.pop("_letters"); t.pop("_orig_letters")
    with open(os.path.join(ROOT, "tasks", "source", "tasks.json"), "w", encoding="utf-8") as f:
        json.dump(teacher_src, f, ensure_ascii=False, indent=1)
    with open(os.path.join(ROOT, "tasks", "tasks_student.html"), "w", encoding="utf-8") as f:
        f.write(print_html(tasks, teacher=False))
    with open(os.path.join(ROOT, "tasks", "tasks_teacher.html"), "w", encoding="utf-8") as f:
        f.write(print_html(tasks, teacher=True))
    # ученическая версия не содержит ответов и поздравлений
    stud = open(os.path.join(ROOT, "tasks", "tasks_student.html"), encoding="utf-8").read().upper()
    leaks = [t["_reveal"]["phrase"] for t in tasks if t["_reveal"]["phrase"] in stud]
    check(not leaks, "ученическая печатная версия не содержит поздравлений" + (f" ({leaks})" if leaks else ""))
    check(not any(pep_str(t["answers"]["peptide"]).upper() in stud for t in tasks),
          "ученическая печатная версия не содержит эталонных полипептидов")
    LOG.append("")
    LOG.append(f"ИТОГО build.py: ошибок {len(ERRORS)}, проверок {sum(1 for l in LOG if l.startswith(('OK', 'FAIL')))}")
    txt = "\n".join(LOG)
    with open(os.path.join(ROOT, "qa", "logs", "python_build.log"), "w", encoding="utf-8") as f:
        f.write(txt + "\n")
    print(txt)
    return 1 if ERRORS else 0


if __name__ == "__main__":
    sys.exit(main())
