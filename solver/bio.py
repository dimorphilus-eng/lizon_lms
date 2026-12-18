# -*- coding: utf-8 -*-
"""Решатель задач линии 27 (биосинтез белка) — Python-версия.

Независимая от verify_sequences.py реализация: таблица кода, комплементарность,
транскрипция, антикодоны, поиск рамки от первого АУГ, трансляция и решение
типов задач комплекта. Внутреннее представление — латиница A T G C U,
для вывода — кириллица А Т Г Ц У.
"""

LAT2CYR = str.maketrans("ATGCU", "АТГЦУ")
CYR2LAT = str.maketrans("АТГЦУ", "ATGCU")

BASES = "UCAG"
# порядок ФИПИ: первое основание (строка), второе (столбец), третье (позиция в клетке)
CODE_ORDER = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"
CODE = {}
_i = 0
for _a in BASES:
    for _b in BASES:
        for _c in BASES:
            CODE[_a + _b + _c] = CODE_ORDER[_i]
            _i += 1

AA = {
    "A": ("ала", "Ala", "аланин"), "C": ("цис", "Cys", "цистеин"),
    "D": ("асп", "Asp", "аспарагиновая кислота"), "E": ("глу", "Glu", "глутаминовая кислота"),
    "F": ("фен", "Phe", "фенилаланин"), "G": ("гли", "Gly", "глицин"),
    "H": ("гис", "His", "гистидин"), "I": ("иле", "Ile", "изолейцин"),
    "K": ("лиз", "Lys", "лизин"), "L": ("лей", "Leu", "лейцин"),
    "M": ("мет", "Met", "метионин"), "N": ("асн", "Asn", "аспарагин"),
    "P": ("про", "Pro", "пролин"), "Q": ("глн", "Gln", "глутамин"),
    "R": ("арг", "Arg", "аргинин"), "S": ("сер", "Ser", "серин"),
    "T": ("тре", "Thr", "треонин"), "V": ("вал", "Val", "валин"),
    "W": ("трп", "Trp", "триптофан"), "Y": ("тир", "Tyr", "тирозин"),
}
STOPS = ("UAA", "UAG", "UGA")
DNA_PAIR = {"A": "T", "T": "A", "G": "C", "C": "G"}
RNA_PAIR = {"A": "U", "U": "A", "G": "C", "C": "G"}
TEMPLATE_TO_RNA = {"A": "U", "T": "A", "G": "C", "C": "G"}
RNA_TO_DNA = {"A": "T", "U": "A", "G": "C", "C": "G"}


def cyr(s):
    return s.translate(LAT2CYR)


def lat(s):
    return s.translate(CYR2LAT)


def comp_dna(s):
    return "".join(DNA_PAIR[x] for x in s)


def revcomp_dna(s):
    return comp_dna(s)[::-1]


def transcribe_template_5to3(template_5to3):
    """иРНК 5'→3' по матричной цепи, записанной 5'→3' (антипараллельно)."""
    return "".join(TEMPLATE_TO_RNA[x] for x in template_5to3[::-1])


def transcribe_template_3to5(template_3to5):
    return "".join(TEMPLATE_TO_RNA[x] for x in template_3to5)


def anticodon(codon):
    """Антикодон тРНК 5'→3' для кодона иРНК 5'→3'."""
    return "".join(RNA_PAIR[x] for x in codon[::-1])


def codon_from_anticodon(ac):
    return "".join(RNA_PAIR[x] for x in ac[::-1])


def codons(s):
    return [s[i:i + 3] for i in range(0, len(s) - len(s) % 3, 3)]


def translate(s):
    return "".join(CODE[c] for c in codons(s))


def ru3(pep):
    return [AA[a][0] for a in pep]


def first_orf(mrna):
    """Рамка от первого (ближайшего к 5'-концу) АУГ до стоп-кодона в той же рамке."""
    start = mrna.find("AUG")
    if start < 0:
        return None
    j = start
    while j + 3 <= len(mrna):
        if mrna[j:j + 3] in STOPS:
            return {"start": start, "stop_at": j, "coding": mrna[start:j],
                    "stop": mrna[j:j + 3], "utr5": mrna[:start], "utr3": mrna[j + 3:]}
        j += 3
    return None


def strands_from_display(top, bottom):
    """Проверить, что верхняя (5'→3') и нижняя (3'→5') цепи комплементарны."""
    if len(top) != len(bottom) or comp_dna(top) != bottom:
        raise ValueError("цепи ДНК не комплементарны")


# ---------------------------------------------------------------- решение типов задач
def solve(inp):
    t = inp["type"]
    ans = {}
    if t in ("orf_dna", "frag_dna", "which_strand", "mutation"):
        top, bottom = inp["top"], inp["bottom"]
        strands_from_display(top, bottom)
        if t == "which_strand":
            cands = {}
            for side in ("top", "bottom"):
                m = transcribe_template_5to3(top) if side == "top" else transcribe_template_3to5(bottom)
                cands[side] = m
            ok = [s for s, m in cands.items() if AA.get(CODE[m[:3]], ("",))[0] == inp["first_aa"]
                  if CODE[m[:3]] != "*"]
            if len(ok) != 1:
                raise ValueError("условие о первой аминокислоте не определяет матричную цепь однозначно")
            side = ok[0]
            ans["template_side"] = side
            ans["alt_first_aa"] = {s: ("стоп" if CODE[m[:3]] == "*" else AA[CODE[m[:3]]][0]) for s, m in cands.items()}
        else:
            side = inp["template"]
        mrna = transcribe_template_5to3(top) if side == "top" else transcribe_template_3to5(bottom)
        ans["mrna"] = mrna
        if t == "orf_dna":
            orf = first_orf(mrna)
            ans.update({"orf": orf["coding"] + orf["stop"], "orf_nostop": orf["coding"],
                        "utr5": orf["utr5"], "utr3": orf["utr3"], "stop": orf["stop"],
                        "orf_start_1based": orf["start"] + 1})
            pep = translate(orf["coding"])
            ans["anticodons"] = [anticodon(c) for c in codons(orf["coding"])]
        else:
            pep = translate(mrna)
            ans["anticodons"] = [anticodon(c) for c in codons(mrna)]
        if t == "mutation":
            sense_top = side == "bottom"
            pos = inp["pos"] - 1
            sense = top if sense_top else revcomp_dna(top)
            if not sense_top:
                raise ValueError("в задаче на мутацию позиция задаётся в смысловой верхней цепи")
            orig_sense = sense[:pos] + inp["orig_nt"] + sense[pos + 1:]
            orig_mrna = orig_sense.replace("T", "U")
            orig_pep = translate(orig_mrna)
            ans.update({"orig_mrna": orig_mrna, "orig_peptide": ru3(orig_pep), "orig_letters": orig_pep,
                        "mut_codon_index_1based": pos // 3 + 1,
                        "mut_codon": mrna[pos // 3 * 3:pos // 3 * 3 + 3],
                        "orig_codon": orig_mrna[pos // 3 * 3:pos // 3 * 3 + 3]})
    elif t == "anticodons_to_dna":
        mrna = "".join(codon_from_anticodon(a) for a in inp["anticodons"])
        ans["mrna"] = mrna
        ans["dna_sense"] = mrna.replace("U", "T")
        ans["dna_template"] = revcomp_dna(ans["dna_sense"])
        pep = translate(mrna)
    elif t == "viral":
        rna = inp["plus_rna"]
        minus_3to5 = "".join(RNA_TO_DNA[x] for x in rna)
        ans["dna_template"] = minus_3to5[::-1]       # (−)ДНК 5'→3'
        ans["dna_sense"] = comp_dna(minus_3to5)       # (+)ДНК 5'→3'
        ans["mrna"] = transcribe_template_3to5(minus_3to5)
        pep = translate(ans["mrna"])
        ans["anticodons"] = [anticodon(c) for c in codons(ans["mrna"])]
    elif t == "template_only":
        tpl = inp["template"]
        mrna = transcribe_template_3to5(tpl) if inp["written"] == "3to5" else transcribe_template_5to3(tpl)
        ans["mrna"] = mrna
        ans["anticodons"] = [anticodon(c) for c in codons(mrna)]
        pep = translate(mrna)
    else:
        raise ValueError(t)
    if "*" in pep:
        raise ValueError("стоп-кодон внутри кодирующей части")
    ans["letters"] = pep
    ans["peptide"] = ru3(pep)
    if t == "mutation":
        ans["mut_peptide"] = ans["peptide"]
        ans["mut_letters"] = pep
    return ans
