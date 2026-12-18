#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Проверка новогодних модельных последовательностей для промпта Codex
«Анимация биосинтеза белка + тренировочные задачи №27 ЕГЭ по биологии».
Все последовательности — МОДЕЛЬНЫЕ УЧЕБНЫЕ, составлены для этой работы.

Запуск: python3 verify_sequences.py
Результат: печать отчёта, файлы verification_report.txt и verified_data.json.
Код выхода 0 — ошибок нет.
"""
import itertools
import json
import sys

ERRORS = []
LOG = []


def check(cond, msg):
    if cond:
        LOG.append("OK   " + msg)
    else:
        ERRORS.append(msg)
        LOG.append("FAIL " + msg)


# ---------------------------------------------------------------- генетический код
B = "UCAG"
# порядок ФИПИ: первое основание — блок из 16, второе — группа из 4, третье — У Ц А Г
AAS_ORDER = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"
CODON = {a + b + c: AAS_ORDER[i] for i, (a, b, c) in enumerate(itertools.product(B, repeat=3))}

ONE = {"F": "Фен", "L": "Лей", "I": "Иле", "M": "Мет", "V": "Вал", "S": "Сер", "P": "Про",
       "T": "Тре", "A": "Ала", "Y": "Тир", "H": "Гис", "Q": "Глн", "N": "Асн", "K": "Лиз",
       "D": "Асп", "E": "Глу", "C": "Цис", "W": "Трп", "R": "Арг", "G": "Гли", "*": "стоп"}
LAT3 = {"F": "Phe", "L": "Leu", "I": "Ile", "M": "Met", "V": "Val", "S": "Ser", "P": "Pro",
        "T": "Thr", "A": "Ala", "Y": "Tyr", "H": "His", "Q": "Gln", "N": "Asn", "K": "Lys",
        "D": "Asp", "E": "Glu", "C": "Cys", "W": "Trp", "R": "Arg", "G": "Gly", "*": "Stop"}
RU_FULL = {"F": "фенилаланин", "L": "лейцин", "I": "изолейцин", "M": "метионин", "V": "валин",
           "S": "серин", "P": "пролин", "T": "треонин", "A": "аланин", "Y": "тирозин",
           "H": "гистидин", "Q": "глутамин", "N": "аспарагин", "K": "лизин",
           "D": "аспарагиновая кислота", "E": "глутаминовая кислота", "C": "цистеин",
           "W": "триптофан", "R": "аргинин", "G": "глицин", "*": "стоп-кодон"}
STOPS = {"UAA", "UAG", "UGA"}
START = "AUG"

# независимая запись кода по семействам кодонов (для перекрёстной проверки)
FAMILIES = {
    "F": ["UUU", "UUC"], "L": ["UUA", "UUG", "CUU", "CUC", "CUA", "CUG"],
    "S": ["UCU", "UCC", "UCA", "UCG", "AGU", "AGC"], "Y": ["UAU", "UAC"],
    "*": ["UAA", "UAG", "UGA"], "C": ["UGU", "UGC"], "W": ["UGG"],
    "P": ["CCU", "CCC", "CCA", "CCG"], "H": ["CAU", "CAC"], "Q": ["CAA", "CAG"],
    "R": ["CGU", "CGC", "CGA", "CGG", "AGA", "AGG"], "I": ["AUU", "AUC", "AUA"],
    "M": ["AUG"], "T": ["ACU", "ACC", "ACA", "ACG"], "N": ["AAU", "AAC"], "K": ["AAA", "AAG"],
    "V": ["GUU", "GUC", "GUA", "GUG"], "A": ["GCU", "GCC", "GCA", "GCG"],
    "D": ["GAU", "GAC"], "E": ["GAA", "GAG"], "G": ["GGU", "GGC", "GGA", "GGG"],
}

# таблица ФИПИ из демоверсии ЕГЭ-2027 по биологии (извлечена из PDF), 3-буквенные обозначения
FIPI_2027 = {
    "У": {"У": ["Фен", "Фен", "Лей", "Лей"], "Ц": ["Сер"] * 4, "А": ["Тир", "Тир", "–", "–"],
          "Г": ["Цис", "Цис", "–", "Трп"]},
    "Ц": {"У": ["Лей"] * 4, "Ц": ["Про"] * 4, "А": ["Гис", "Гис", "Глн", "Глн"], "Г": ["Арг"] * 4},
    "А": {"У": ["Иле", "Иле", "Иле", "Мет"], "Ц": ["Тре"] * 4, "А": ["Асн", "Асн", "Лиз", "Лиз"],
          "Г": ["Сер", "Сер", "Арг", "Арг"]},
    "Г": {"У": ["Вал"] * 4, "Ц": ["Ала"] * 4, "А": ["Асп", "Асп", "Глу", "Глу"], "Г": ["Гли"] * 4},
}


def verify_code_table():
    check(len(CODON) == 64, "таблица кода содержит 64 кодона")
    fam = {}
    for aa, cs in FAMILIES.items():
        for c in cs:
            fam[c] = aa
    check(len(fam) == 64 and fam == CODON, "код совпадает с независимой записью по семействам кодонов")
    mism = []
    for f in B:
        for s in B:
            for k, t in enumerate(B):
                ru = ONE[CODON[f + s + t]]
                ru = "–" if ru == "стоп" else ru
                cy = str.maketrans("UCAG", "УЦАГ")
                if FIPI_2027[f.translate(cy)][s.translate(cy)][k] != ru:
                    mism.append(f + s + t)
    check(not mism, "все 64 клетки совпадают с таблицей «Генетический код (иРНК от 5ʹ к 3ʹ концу)» демоверсии ЕГЭ-2027" + (f" (расхождения: {mism})" if mism else ""))
    aa20 = set(ONE) - {"*"}
    check(len(aa20) == 20, "однобуквенных обозначений аминокислот ровно 20")
    bad = [x for x in "BJOUXZ" if x in aa20]
    check(not bad, "буквы B, J, O, U, X, Z не обозначают стандартных аминокислот")
    counts = {aa: sum(1 for v in CODON.values() if v == aa) for aa in ONE}
    check(counts["M"] == 1 and counts["W"] == 1, "Мет и Три кодируются одним кодоном (АУГ и УГГ)")
    check(counts["*"] == 3, "стоп-кодонов три: УАА, УАГ, УГА")
    return counts


# ---------------------------------------------------------------- операции с цепями
DNA_COMP = {"A": "T", "T": "A", "G": "C", "C": "G"}
RNA2DNA = {"A": "T", "U": "A", "G": "C", "C": "G"}   # нуклеотид РНК -> комплементарный ДНК
DNA2RNA = {"A": "U", "T": "A", "G": "C", "C": "G"}   # нуклеотид матричной ДНК -> нуклеотид РНК
RNA_COMP = {"A": "U", "U": "A", "G": "C", "C": "G"}


def rev(s):
    return s[::-1]


def sense_dna_from_mrna(m):
    """Смысловая (кодирующая) цепь ДНК 5'→3' совпадает с иРНК с заменой У→Т."""
    return m.replace("U", "T")


def template_dna_3to5_from_mrna(m):
    """Матричная (транскрибируемая) цепь, записанная 3'→5' под смысловой 5'→3'."""
    return "".join(RNA2DNA[x] for x in m)


def template_dna_5to3_from_mrna(m):
    return rev(template_dna_3to5_from_mrna(m))


def transcribe(template_3to5):
    """РНК 5'→3' по матрице, записанной 3'→5'."""
    return "".join(DNA2RNA[x] for x in template_3to5)


def anticodon_5to3(codon):
    """Антикодон тРНК в направлении 5'→3': обратно-комплементарен кодону."""
    return "".join(RNA_COMP[x] for x in rev(codon))


def codons_of(s):
    return [s[i:i + 3] for i in range(0, len(s) - len(s) % 3, 3)]


def translate(s):
    return "".join(CODON[c] for c in codons_of(s))


def triplets_any_pos(s, motifs):
    return [i for i in range(len(s) - 2) if s[i:i + 3] in motifs]


def ru3(pep):
    return "-".join(ONE[a].lower() for a in pep)


def spaced(s, n=3):
    return " ".join(s[i:i + n] for i in range(0, len(s), n))


def check_pair_antiparallel(top_5to3, bottom_3to5, comp, label):
    ok = len(top_5to3) == len(bottom_3to5) and all(comp[a] == b for a, b in zip(top_5to3, bottom_3to5))
    check(ok, f"{label}: цепи равной длины и комплементарны позиция к позиции (антипараллельная запись)")


# ---------------------------------------------------------------- регрессия на демоверсии 2027
def regression_demo_2027():
    # Образец 1 демоверсии 2027: нижняя цепь матричная 3'-ГЦТТЦЦАЦТГТТАЦА-5'
    lower_3to5 = "ГЦТТЦЦАЦТГТТАЦА".translate(str.maketrans("АГЦТУ", "AGCTU"))
    upper_5to3 = "ЦГААГГТГАЦААТГТ".translate(str.maketrans("АГЦТУ", "AGCTU"))
    check_pair_antiparallel(upper_5to3, lower_3to5, DNA_COMP, "демо-2027 образец 1: цепи ДНК")
    trna = transcribe(lower_3to5)
    check(trna == "CGAAGGU GACAAUGU".replace(" ", ""), "демо-2027 образец 1: тРНК 5'-ЦГААГГУГАЦААУГУ-3' воспроизведена")
    ac = codons_of(trna)[2]
    check(ac == "UGA", "демо-2027 образец 1: третий триплет тРНК (антикодон) 5'-УГА-3'")
    codon = anticodon_5to3(ac)
    check(codon == "UCA" and ONE[CODON[codon]] == "Сер", "демо-2027 образец 1: кодон 5'-УЦА-3', Сер")
    # Образец 2 демоверсии 2027 (шпилька): рамка с 5'-ГЦА, полипептид ала-про-асп-арг
    lower2 = "ТГЦГГАТГАЦГТАТЦЦГТТЦГТГГАЦТАТЦЦГ".translate(str.maketrans("АГЦТУ", "AGCTU"))
    rna2 = transcribe(lower2)
    check(rna2 == "ACGCCUACUGCAUAGGCAAGCACCUGAUAGGC", "демо-2027 образец 2: РНК воспроизведена")
    i = rna2.find("GCACCUGAUAGG")
    check(i >= 0 and translate(rna2[i:i + 12]) == "APDR", "демо-2027 образец 2: рамка 5'-ГЦАЦЦУГАУАГГ-3', полипептид ала-про-асп-арг")


# ---------------------------------------------------------------- поздравления
GREETINGS = ["MERRYCHRISTMAS", "HAPPYNEWYEAR", "CHRISTMAS"]
BONUS = ["MAGIC", "MIRACLE", "SANTA", "GIFT", "WISH", "TREE", "PEACE", "WINTER", "NEWYEAR", "MERRY"]
NOT_POSSIBLE = ["SNOW", "JOY"]


def verify_words():
    aa20 = set(ONE) - {"*"}
    res = {}
    for w in GREETINGS + BONUS:
        bad = [ch for ch in w if ch not in aa20]
        check(not bad, f"«{w}» ({len(w)} букв): все буквы — однобуквенные обозначения стандартных аминокислот")
        res[w] = {"len": len(w), "ok": not bad, "starts_with_M": w.startswith("M"),
                  "decoded": [ONE[ch] for ch in w]}
    for w in NOT_POSSIBLE:
        bad = [ch for ch in w if ch not in aa20]
        check(bool(bad), f"«{w}» невозможно: буквы {', '.join(bad)} не обозначают аминокислот")
        res[w] = {"len": len(w), "ok": False, "bad": bad}
    check(GREETINGS[0].startswith("M"), "MERRYCHRISTMAS начинается с M (Мет) — годится для открытой рамки считывания")
    check(not GREETINGS[1].startswith("M") and not GREETINGS[2].startswith("M"),
          "HAPPYNEWYEAR (H) и CHRISTMAS (C) не начинаются с M — оформляются как «фрагмент полипептида»")
    return res


# ---------------------------------------------------------------- модельные последовательности
# Модель 1. MERRYCHRISTMAS — полная открытая рамка считывания с 5'- и 3'-нетранслируемыми участками
M1_MRNA = "UCACCGAUGGAGAGGAGAUACUGCCACAGGAUCUCUACGAUGGCCAGUUAAGUCGGA"
# Модель 2. HAPPYNEWYEAR — фрагмент полипептида
M2_MRNA = "CACGCCCCGCCUUACAACGAGUGGUACGAGGCAAGA"
# Модель 3. CHRISTMAS — фрагмент полипептида; вирусная (+)РНК и обратная транскрипция;
#           точечная мутация: в «испорченном» гене 6-й нуклеотид C→A (Гис→Глн), получается CQRISTMAS
M3_RNA = "UGUCACCGAAUUUCAACGAUGGCCUCA"
M3_MUT_POS = 6  # 1-based, в смысловой цепи / (+)РНК
M3_MUT_FROM, M3_MUT_TO = "C", "A"

BONUS_SEQS = {
    "WINTER": "UGGAUCAAUACCGAACGC", "SANTA": "AGUGCAAACACUGCU",
}
# MIRACLE: любой вариант иРНК содержит внерамочный стоп-триплет УГА на стыке AUG|AUH (Мет-Иле).
BONUS_MIRACLE = "AUGAUUCGUGCUUGUUUAGAA"


def find_bonus(word, seed):
    import random
    rng = random.Random(seed)
    by = {}
    for c, a in CODON.items():
        by.setdefault(a, []).append(c)
    for _ in range(100000):
        s = "".join(rng.choice(sorted(by[a])) for a in word)
        if not triplets_any_pos(s, STOPS):
            return s
    return None


def orf_scan(m):
    """Все потенциальные ОРС: от каждого АУГ в любой позиции до первого стоп-кодона в той же рамке
    (рамка задаётся стартом). Возвращает список (старт, конец_стоп, пептид)."""
    out = []
    for i in triplets_any_pos(m, {START}):
        j = i
        pep = ""
        while j + 3 <= len(m):
            c = m[j:j + 3]
            if c in STOPS:
                out.append((i, j, pep))
                break
            pep += CODON[c]
            j += 3
    return out


def model1():
    m = M1_MRNA
    d = {"name": "Модель 1. MERRY CHRISTMAS — полная открытая рамка считывания", "mrna": m}
    starts = triplets_any_pos(m, {START})
    augs = starts
    first_aug = augs[0]
    L = first_aug
    orf = None
    j = first_aug
    while j + 3 <= len(m):
        if m[j:j + 3] in STOPS:
            orf = (first_aug, j)
            break
        j += 3
    check(orf is not None, "модель 1: от первого АУГ в той же рамке находится стоп-кодон")
    coding = m[orf[0]:orf[1]]
    stop = m[orf[1]:orf[1] + 3]
    pep = translate(coding)
    check(pep == "MERRYCHRISTMAS", f"модель 1: трансляция даёт MERRYCHRISTMAS (получено {pep})")
    check(coding.startswith(START), "модель 1: рамка начинается со старт-кодона АУГ (Мет)")
    check(stop in STOPS, f"модель 1: рамка заканчивается стоп-кодоном {stop}")
    check(L >= 3 and len(m) - (orf[1] + 3) >= 3, "модель 1: есть 5'- и 3'-нетранслируемые участки")
    # уникальность: первый АУГ всей молекулы — старт; других стоп-триплетов в любых позициях нет
    check(augs[0] == L, "модель 1: старт — первый АУГ от 5'-конца")
    all_stops = triplets_any_pos(m, STOPS)
    check(all_stops == [orf[1]], f"модель 1: единственный стоп-триплет во всей молекуле (в любых позициях, во всех рамках) — терминатор рамки (найдено {all_stops})")
    scan = orf_scan(m)
    pep_internal_aug = [p for p in augs if L < p < orf[1]]
    check(all(p % 3 == L % 3 for p in pep_internal_aug), "модель 1: внутренние АУГ лежат в той же рамке (кодируют Мет внутри пептида)")
    d.update({
        "five_utr": m[:L], "coding": coding, "stop": stop, "three_utr": m[orf[1] + 3:],
        "peptide": pep, "aug_positions_0based": augs, "orf_scan": scan,
        "internal_met_note": "Внутри MERRYCHRISTMAS есть второй Мет (начало слова CHRISTMAS), он кодируется АУГ; это внутренний кодон, а не второй старт.",
    })
    sense = sense_dna_from_mrna(m)
    templ35 = template_dna_3to5_from_mrna(m)
    check_pair_antiparallel(sense, templ35, DNA_COMP, "модель 1: смысловая 5'→3' и матричная 3'→5' цепи ДНК")
    check(transcribe(templ35) == m, "модель 1: транскрипция матричной цепи (3'→5') даёт исходную иРНК 5'→3'")
    check(sense.replace("T", "U") == m, "модель 1: смысловая цепь совпадает с иРНК (Т↔У)")
    cods = codons_of(coding)
    acs = [anticodon_5to3(c) for c in cods]
    for c, a in zip(cods, acs):
        check(all(RNA_COMP[x] == y for x, y in zip(c, rev(a))), f"модель 1: антикодон {a} антипараллельно комплементарен кодону {c}")
    check(acs[0] == "CAU", "модель 1: антикодон тРНК 5'-ЦАУ-3' к кодону 5'-АУГ-3'")
    d.update({"sense_5to3": sense, "template_3to5": templ35, "template_5to3": rev(templ35),
              "codons": cods, "anticodons_5to3": acs})
    return d


def fragment_common(m, word, label):
    pep = translate(m)
    check(len(m) % 3 == 0, f"{label}: длина кратна 3")
    check(pep == word, f"{label}: трансляция даёт {word} (получено {pep})")
    check("*" not in pep, f"{label}: нет стоп-кодонов в рамке")
    st = triplets_any_pos(m, STOPS)
    check(not st, f"{label}: нет стоп-триплетов ни в одной позиции ({st})")
    sense = sense_dna_from_mrna(m)
    templ35 = template_dna_3to5_from_mrna(m)
    check_pair_antiparallel(sense, templ35, DNA_COMP, f"{label}: смысловая 5'→3' и матричная 3'→5' цепи ДНК")
    check(transcribe(templ35) == m, f"{label}: транскрипция матричной цепи даёт иРНК")
    cods = codons_of(m)
    acs = [anticodon_5to3(c) for c in cods]
    for c, a in zip(cods, acs):
        check(all(RNA_COMP[x] == y for x, y in zip(c, rev(a))), f"{label}: антикодон {a} антипараллельно комплементарен кодону {c}")
    # обратный ход: по антикодонам восстановить иРНК
    check("".join(anticodon_5to3(a) for a in acs) == m, f"{label}: обратный ход от антикодонов восстанавливает иРНК")
    return {"mrna": m, "peptide": pep, "sense_5to3": sense, "template_3to5": templ35,
            "template_5to3": rev(templ35), "codons": cods, "anticodons_5to3": acs}


def model2():
    d = fragment_common(M2_MRNA, "HAPPYNEWYEAR", "модель 2")
    d["name"] = "Модель 2. HAPPY NEW YEAR — фрагмент полипептида"
    check(not M2_MRNA.startswith(START), "модель 2: фрагмент не начинается с АУГ (поэтому «фрагмент полипептида»)")
    return d


def model3():
    d = fragment_common(M3_RNA, "CHRISTMAS", "модель 3")
    d["name"] = "Модель 3. CHRISTMAS — вирусная (+)РНК, обратная транскрипция и точечная мутация"
    rna = M3_RNA
    # обратная транскрипция: (−)ДНК комплементарна (+)РНК и антипараллельна ей
    minus_dna_3to5 = "".join(RNA2DNA[x] for x in rna)       # записана под (+)РНК 5'→3'
    plus_dna_5to3 = "".join(DNA_COMP[x] for x in minus_dna_3to5)
    check(plus_dna_5to3 == d["sense_5to3"], "модель 3: (+)ДНК после обратной транскрипции совпадает со смысловой цепью")
    check(minus_dna_3to5 == d["template_3to5"], "модель 3: (−)ДНК совпадает с матричной цепью")
    check_pair_antiparallel(rna, minus_dna_3to5, RNA2DNA, "модель 3: (+)РНК 5'→3' и (−)ДНК 3'→5'")
    check(transcribe(minus_dna_3to5) == rna, "модель 3: транскрипция (−)ДНК даёт (+)РНК, служащую иРНК")
    d.update({"plus_rna": rna, "minus_dna_3to5": minus_dna_3to5, "plus_dna_5to3": plus_dna_5to3})
    # мутация
    i = M3_MUT_POS - 1
    check(rna[i] == M3_MUT_FROM, f"модель 3: в нормальной (+)РНК нуклеотид №{M3_MUT_POS} = {M3_MUT_FROM}")
    mut = rna[:i] + M3_MUT_TO + rna[i + 1:]
    mut_pep = translate(mut)
    check(mut_pep != "CHRISTMAS" and sum(a != b for a, b in zip(mut_pep, "CHRISTMAS")) == 1,
          f"модель 3: мутация меняет ровно одну аминокислоту ({mut_pep})")
    check("*" not in mut_pep and not triplets_any_pos(mut, STOPS), "модель 3: мутация не создаёт стоп-кодонов")
    ci = i // 3
    d.update({"mut_rna": mut, "mut_peptide": mut_pep, "mut_codon_index_1based": ci + 1,
              "mut_sense_5to3": sense_dna_from_mrna(mut),
              "mut_template_3to5": template_dna_3to5_from_mrna(mut),
              "mut_codons": codons_of(mut),
              "mut_anticodons_5to3": [anticodon_5to3(c) for c in codons_of(mut)],
              "normal_aa": ONE[CODON[rna[ci * 3:ci * 3 + 3]]], "mut_aa": ONE[CODON[mut[ci * 3:ci * 3 + 3]]]})
    return d


def bonus():
    out = {}
    for k, (w, seed) in enumerate([("MAGIC", 101), ("GIFT", 103), ("WISH", 104),
                                   ("TREE", 105), ("PEACE", 106)]):
        BONUS_SEQS[w] = find_bonus(w, seed)
    for w, s in BONUS_SEQS.items():
        check(s is not None and translate(s) == w and not triplets_any_pos(s, STOPS),
              f"бонус «{w}»: модельная иРНК транслируется в {w}, стоп-триплетов нет")
        out[w] = {"mrna": s, "sense_5to3": sense_dna_from_mrna(s),
                  "template_3to5": template_dna_3to5_from_mrna(s),
                  "anticodons_5to3": [anticodon_5to3(c) for c in codons_of(s)],
                  "any_stop_triplet": False}
    import itertools as _it
    by = {}
    for c, a in CODON.items():
        by.setdefault(a, []).append(c)
    unavoidable = all(triplets_any_pos("".join(cb), STOPS) for cb in _it.product(*[by[a] for a in "MIRACLE"]))
    check(unavoidable, "бонус «MIRACLE»: при любом выборе кодонов есть внерамочный стоп-триплет (стык Мет-Иле: AUG|AUH даёт УГА)")
    s = BONUS_MIRACLE
    inframe = [i for i in range(0, len(s), 3) if s[i:i + 3] in STOPS]
    check(translate(s) == "MIRACLE" and not inframe, "бонус «MIRACLE»: в рамке считывания стоп-кодонов нет, трансляция даёт MIRACLE")
    out["MIRACLE"] = {"mrna": s, "sense_5to3": sense_dna_from_mrna(s),
                      "template_3to5": template_dna_3to5_from_mrna(s),
                      "anticodons_5to3": [anticodon_5to3(c) for c in codons_of(s)],
                      "any_stop_triplet": True}
    return out


# ---------------------------------------------------------------- расширенный каталог праздничных фраз
# (фраза, заявленная длина без пробелов, группа)
CATALOG_ORF = [
    ("MAKE A WISH", 9), ("MIRACLE TIME", 11), ("MAGIC WINTER", 11), ("MAGIC NEW YEAR", 12),
    ("MAGIC CHRISTMAS", 14), ("MERRY NEW YEAR", 12), ("MERRY WINTER", 11),
]
CATALOG_FRAG = [
    ("WARM WISHES", 10), ("WINTER WISHES", 12), ("DEAR SANTA", 9), ("SANTA IS HERE", 11),
    ("NEW YEAR EVE", 10), ("NEW YEAR TREE", 11), ("NEW YEAR MAGIC", 12), ("NEW YEAR WISH", 11),
    ("CHRISTMAS EVE", 12), ("CHRISTMAS TREE", 13), ("CHRISTMAS STAR", 13),
    ("WINTER MAGIC", 11), ("WINTER MIRACLE", 13), ("WINTER FAIRYTALE", 15),
    ("SILENT NIGHT", 11), ("STARRY NIGHT", 11), ("SHINING STAR", 11),
    ("SWEET NEW YEAR", 12), ("FESTIVE SPIRIT", 13), ("CHEERS", 6),
]
CATALOG_RU = [("SNEG", 4), ("ELKA", 4), ("SCHASTYA", 8)]
FORBIDDEN_EXAMPLES = ["SNOW", "JOY", "HAPPY HOLIDAYS", "SANTA CLAUS", "S NOVYM GODOM"]


def letters(phrase):
    return phrase.replace(" ", "")


def codons_by_aa():
    by = {}
    for c, a in CODON.items():
        by.setdefault(a, []).append(c)
    return {k: sorted(v) for k, v in by.items()}


def inframe_stops(s):
    return [i for i in range(0, len(s) - 2, 3) if s[i:i + 3] in STOPS]


def find_fragment_mrna(pep, rng):
    """иРНК фрагмента: без стоп-триплетов в любых позициях, если возможно;
    иначе без стоп-кодонов в рамке. Возвращает (иРНК, есть_ли_внерамочный_стоп)."""
    by = codons_by_aa()
    fallback = None
    for _ in range(200000):
        s = "".join(rng.choice(by[a]) for a in pep)
        if not triplets_any_pos(s, STOPS):
            return s, False
        if fallback is None and not inframe_stops(s):
            fallback = s
    if fallback is not None:
        return fallback, True
    return None, None


def find_orf_mrna(pep, rng, strict=True):
    """Полная ОРС: 5'-НТО (3-7 нт) + кодирующая часть + стоп + 3'-НТО (3-7 нт).
    Требования: первый АУГ молекулы — начало рамки; единственный стоп-триплет во всей
    молекуле (в любых позициях) — терминатор рамки."""
    by = codons_by_aa()
    fallback = None
    for _ in range(400000):
        core = "".join(rng.choice(by[a]) for a in pep)
        stop = rng.choice(sorted(STOPS))
        L = "".join(rng.choice(B) for _ in range(rng.randint(3, 7)))
        R = "".join(rng.choice(B) for _ in range(rng.randint(3, 7)))
        m = L + core + stop + R
        augs = triplets_any_pos(m, {START})
        if not augs or augs[0] != len(L):
            continue
        term = len(L) + len(core)
        st_all = triplets_any_pos(m, STOPS)
        if strict:
            if st_all != [term]:
                continue
        else:
            # мягче: нет других стоп-кодонов в рамке считывания; внерамочные стоп-триплеты допустимы
            if [i for i in st_all if (i - len(L)) % 3 == 0] != [term]:
                continue
        cand = {"mrna": m, "five_utr": L, "coding": core, "stop": stop, "three_utr": R,
                "aug_positions_0based": augs,
                "offframe_stop_triplets": [i for i in st_all if i != term]}
        if not [p for p in augs if p > len(L) and (p - len(L)) % 3 != 0]:
            return cand
        if fallback is None:
            fallback = cand
    return fallback


def catalog():
    import random
    import itertools as _it
    rng = random.Random(20261217)
    aa20 = set(ONE) - {"*"}
    out = {"orf": [], "fragment": [], "ru": [], "forbidden": []}
    all_phrases = [p for p, _ in CATALOG_ORF + CATALOG_FRAG + CATALOG_RU]
    check(len(all_phrases) == 30 and len(set(all_phrases)) == 30,
          f"каталог: 30 новых фраз (7 ОРС + 20 фрагментов + 3 русских), без повторов (получено {len(all_phrases)})")
    existing = set(GREETINGS) | set(BONUS)
    check(not ({letters(p) for p in all_phrases} & existing), "каталог: новые фразы не дублируют три основные модели и прежние бонусные слова")

    def common(phrase, n_claim, group):
        pep = letters(phrase)
        bad = sorted({ch for ch in pep if ch not in aa20})
        check(not bad, f"каталог [{group}] «{phrase}»: все буквы — обозначения стандартных аминокислот" + (f" (недопустимые: {bad})" if bad else ""))
        check(len(pep) == n_claim, f"каталог [{group}] «{phrase}»: длина {len(pep)} ак = заявленной {n_claim}")
        internal_m = [i + 1 for i, ch in enumerate(pep) if ch == "M" and i > 0]
        return pep, internal_m

    for phrase, n in CATALOG_ORF:
        pep, internal_m = common(phrase, n, "ОРС")
        check(pep.startswith("M"), f"каталог [ОРС] «{phrase}»: начинается с M (Мет, АУГ)")
        o = find_orf_mrna(pep, rng, strict=True)
        relaxed = False
        if o is None:
            o = find_orf_mrna(pep, rng, strict=False)
            relaxed = o is not None
            if relaxed:
                by = codons_by_aa()
                unavoidable = all([i for i in triplets_any_pos("".join(cb), STOPS) if i % 3 != 0]
                                  for cb in _it.product(*[by[a] for a in pep]))
                check(unavoidable, f"каталог [ОРС] «{phrase}»: при любом выборе кодонов есть внерамочный стоп-триплет (стык Мет-Иле: AUG|AUH даёт УГА); строгая проверка невозможна")
        check(o is not None, f"каталог [ОРС] «{phrase}»: построена модельная иРНК с рамкой от первого АУГ"
              + (" (без стоп-кодонов в рамке до терминатора; вне рамок есть стоп-триплет)" if relaxed else " (единственный стоп-триплет во всей молекуле — терминатор)"))
        if o is None:
            continue
        m = o["mrna"]
        coding, stop = o["coding"], o["stop"]
        check(translate(coding) == pep, f"каталог [ОРС] «{phrase}»: трансляция рамки даёт {pep} (получено {translate(coding)})")
        check(coding.startswith(START) and stop in STOPS, f"каталог [ОРС] «{phrase}»: рамка начинается с АУГ и заканчивается стоп-кодоном {stop}")
        augs = triplets_any_pos(m, {START})
        check(augs[0] == len(o["five_utr"]), f"каталог [ОРС] «{phrase}»: первый АУГ молекулы — старт рамки")
        L0 = len(o["five_utr"])
        inframe_internal = [p for p in augs if L0 < p < L0 + len(coding) and (p - L0) % 3 == 0]
        offframe_aug = [p for p in augs if p > L0 and (p - L0) % 3 != 0]
        check(len(inframe_internal) == len(internal_m),
              f"каталог [ОРС] «{phrase}»: число внутренних АУГ в рамке ({len(inframe_internal)}) = числу внутренних M ({len(internal_m)})"
              + (f"; внутренний M в позиции {', '.join(map(str, internal_m))} — в условии указать старт с первого АУГ от 5ʹ-конца" if internal_m else ""))
        o["offframe_aug_positions_0based"] = offframe_aug
        o["relaxed_stop_rule"] = relaxed
        scan = orf_scan(m)
        sense = sense_dna_from_mrna(m)
        t35 = template_dna_3to5_from_mrna(m)
        check(all(DNA_COMP[a] == b for a, b in zip(sense, t35)) and transcribe(t35) == m,
              f"каталог [ОРС] «{phrase}»: цепи ДНК комплементарны и антипараллельны, транскрипция даёт иРНК")
        acs = [anticodon_5to3(c) for c in codons_of(coding)]
        check(all(anticodon_5to3(a) == c for a, c in zip(acs, codons_of(coding))),
              f"каталог [ОРС] «{phrase}»: антикодоны антипараллельно комплементарны кодонам")
        out["orf"].append({"phrase": phrase, "letters": pep, "len": len(pep), "internal_M_positions_1based": internal_m,
                           "other_orfs_from_internal_AUG": [x[2] for x in scan[1:]], **o,
                           "sense_5to3": sense, "template_3to5": t35, "anticodons_5to3": acs})

    for group, lst, key in (("фрагмент", CATALOG_FRAG, "fragment"), ("транслит", CATALOG_RU, "ru")):
        for phrase, n in lst:
            pep, internal_m = common(phrase, n, group)
            check(not pep.startswith("M"), f"каталог [{group}] «{phrase}»: не начинается с M — оформляется как «фрагмент полипептида»")
            s, off = find_fragment_mrna(pep, rng)
            check(s is not None and translate(s) == pep and not inframe_stops(s),
                  f"каталог [{group}] «{phrase}»: модельная иРНК транслируется в {pep}, стоп-кодонов в рамке нет")
            if s is None:
                continue
            sense = sense_dna_from_mrna(s)
            t35 = template_dna_3to5_from_mrna(s)
            check(all(DNA_COMP[a] == b for a, b in zip(sense, t35)) and transcribe(t35) == s,
                  f"каталог [{group}] «{phrase}»: цепи ДНК комплементарны и антипараллельны, транскрипция даёт иРНК")
            acs = [anticodon_5to3(c) for c in codons_of(s)]
            check("".join(anticodon_5to3(a) for a in acs) == s,
                  f"каталог [{group}] «{phrase}»: антикодоны комплементарны кодонам, обратный ход восстанавливает иРНК")
            out[key].append({"phrase": phrase, "letters": pep, "len": len(pep),
                             "internal_M_positions_1based": internal_m, "mrna": s,
                             "offframe_stop_triplet": bool(off), "sense_5to3": sense, "template_3to5": t35,
                             "anticodons_5to3": acs})

    for phrase in FORBIDDEN_EXAMPLES:
        pep = letters(phrase)
        bad = sorted({ch for ch in pep if ch not in aa20})
        check(bool(bad), f"запрещённый пример «{phrase}» отклонён: буквы {', '.join(bad)} не обозначают аминокислот")
        out["forbidden"].append({"phrase": phrase, "bad_letters": bad})
    return out


def main():
    counts = verify_code_table()
    regression_demo_2027()
    words = verify_words()
    cat = catalog()
    data = {"models": [model1(), model2(), model3()], "bonus": bonus(), "words": words, "catalog": cat,
            "codon_counts": counts}
    # запрет на копирование демоверсионных цепей
    demo = ["CGAAGGTGACAATGT", "ACGCCTACTGCATAGGCAAGCACCTGATAGGC"]
    for mdl in data["models"]:
        s = mdl["sense_5to3"]
        check(not any(x in s or s in x for x in demo), f"{mdl['name']}: не совпадает с цепями демоверсии 2027")
    LOG.append("")
    LOG.append(f"ИТОГО: ошибок {len(ERRORS)}, проверок {sum(1 for l in LOG if l.startswith(('OK', 'FAIL')))}")
    txt = "\n".join(LOG)
    print(txt)
    with open("verification_report.txt", "w", encoding="utf-8") as f:
        f.write(txt + "\n")
    data["errors"] = ERRORS
    with open("verified_data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    return 1 if ERRORS else 0


if __name__ == "__main__":
    sys.exit(main())

