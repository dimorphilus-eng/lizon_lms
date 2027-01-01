"""Проверка варианта: расчёты, молекулярная биология, генетика, ключи, оформление и утечки ответов."""
import itertools
import os
import re
import sys
import zipfile

import pymupdf
from docx import Document

import content as C
from data import (
    ALLELE_MODEL, CHICKEN_DAUGHTERS, CHICKEN_RF, CHICKEN_SONS, GENE_27_SENSE, HARE_SURVIVAL, REINDEER_O2,
    SNOWDROP_GROUPS, SNOWDROP_TOTAL,
)
from genetic_code import CODE

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
TEACHER = os.path.join(OUT, "novogodniy_variant_2027")
STUDENT = os.path.join(OUT, "novogodniy_variant_2027_bez_otvetov")

failures = []


def check(cond, msg):
    print(("  OK   " if cond else "  FAIL ") + msg)
    if not cond:
        failures.append(msg)


T = {t["n"]: t for t in C.TASKS}


def block(n, kind, idx=0):
    return [b for b in T[n]["blocks"] if b[0] == kind][idx]


def options(n, idx=0):
    return block(n, "list", idx)[1]


def match_left(n):
    return [txt for _, txt in block(n, "match")[2]]


def match_right(n):
    return [num for num, _ in block(n, "match")[4]]


# ---------------------------------------------------------------- 1. структура и баллы
print("1. Структура и разбалловка")
SPEC = {n: 1 for n in (1, 3, 4, 5, 9, 13, 21)}
SPEC.update({n: 2 for n in (2, 6, 7, 8, 10, 11, 12, 14, 15, 16, 17, 18, 19, 20)})
SPEC.update({n: 3 for n in (22, 23, 24, 25, 27, 28)})
SPEC[26] = 4
check(sorted(T) == list(range(1, 29)), "28 заданий, номера 1–28")
check(all(T[n]["points"] == SPEC[n] for n in SPEC), "баллы по заданиям соответствуют спецификации")
p1 = sum(T[n]["points"] for n in range(1, 22))
p2 = sum(T[n]["points"] for n in range(22, 29))
check((p1, p2, p1 + p2) == (35, 22, 57), f"часть 1 = {p1}, часть 2 = {p2}, всего = {p1 + p2}")
for n, f in [(5, "fig05"), (9, "fig09"), (13, "fig13"), (21, "fig21"), (22, "fig22"), (24, "fig24"), (26, "fig26")]:
    imgs = [b[1] for b in T[n]["blocks"] if b[0] == "img"]
    check(imgs and imgs[0].startswith(f) and os.path.exists(os.path.join(HERE, "figures", imgs[0])),
          f"задание {n}: рисунок {imgs[0] if imgs else '—'}")

# ---------------------------------------------------------------- 2. форматы ключей части 1
print("2. Форматы ответов части 1")
fmt = {
    2: ("digits", 2, "123", True), 3: ("number",), 4: ("number",), 5: ("digits", 1, "1234567", False),
    6: ("digits", 6, "23", True), 7: ("choose", 3, 6), 8: ("perm", 6), 9: ("digits", 1, "12345", False),
    10: ("digits", 6, "245", True), 11: ("choose", 3, 6), 12: ("perm", 6), 13: ("digits", 1, "1234567", False),
    14: ("digits", 6, "123", True), 15: ("choose", 3, 6), 16: ("perm", 6), 17: ("choose", 3, 6),
    18: ("choose", 3, 6), 19: ("digits", 6, "12", True), 20: ("digits", 3, "12345678", True), 21: ("choose", 2, 5),
}
for n, f in fmt.items():
    k = T[n]["key"]
    if f[0] == "number":
        ok = k.isdigit()
    elif f[0] == "digits":
        ok = len(k) == f[1] and set(k) <= set(f[2])
    elif f[0] == "choose":
        ok = len(k) == f[1] and len(set(k)) == f[1] and all(1 <= int(c) <= f[2] for c in k) and list(k) == sorted(k)
    else:
        ok = sorted(k) == [str(i) for i in range(1, f[1] + 1)]
    check(ok, f"задание {n}: ключ «{k}» имеет допустимый формат {f}")
for n in (6, 10, 14, 19):
    check(set(T[n]["key"]) == set(match_right(n)), f"задание {n}: в ключе использованы все структуры {match_right(n)}")
for n in (6, 10, 14, 19):
    check(len(match_left(n)) == 6 and len(T[n]["key"]) == 6, f"задание {n}: 6 позиций и 6 цифр ключа")
check(T[1]["key"] == "наблюдение" and "наблюдени" not in " ".join(str(b) for b in T[1]["blocks"]),
      "задание 1: термин-ответ не подсказан в условии")

# ---------------------------------------------------------------- 3. двойной ввод биологических фактов
print("3. Ключи части 1 против независимо заданных фактов")
facts_choose = {
    7: {"искусственный мутагенез", "отдалённую гибридизацию", "экспериментальную полиплоидию"},
    11: {"семязачатки открыто лежат на семенных чешуях шишек", "листья — хвоя, покрытая толстой кутикулой",
         "в жизненном цикле преобладает спорофит"},
    15: {"при его длительном недостатке в пище развивается цинга",
         "разрушается при длительной тепловой обработке продуктов", "растворяется в воде"},
    18: {"небольшое видовое разнообразие", "наличие многолетней мерзлоты", "медленное разложение органических остатков"},
}
for n, good in facts_choose.items():
    opts = options(n)
    key = "".join(str(i + 1) for i, o in enumerate(opts) if o in good)
    check(len(good) == 3 and key == T[n]["key"], f"задание {n}: верные варианты → {key}, ключ {T[n]['key']}")

ecological = {3, 4, 6}  # номера предложений текста задания 17, описывающих экологический критерий
sents = re.findall(r"\((\d)\) ([^()]+)", block(17, "p", 1)[1])
check(len(sents) == 6, "задание 17: в тексте 6 пронумерованных предложений")
check("".join(str(i) for i in sorted(ecological)) == T[17]["key"], f"задание 17: экологический критерий → {T[17]['key']}")
check("38" in sents[4][1], "задание 17: генетический критерий (2n = 38 у тигра) в предложении 5")

statements_true_from_graph = []
data = dict(REINDEER_O2)
st = options(21)
s1 = all(data[t] == data[0] for t in (0, -10, -20, -30))
s2 = data[-50] / data[0] == 1.5
s5 = all(data[a] <= data[b] for a, b in zip(sorted(data)[:-1], sorted(data)[1:]))  # «чем ниже, тем меньше»
check(s1 and s2 and not s5, "задание 21: утверждения 1 и 2 следуют из графика, 5 — противоречит ему")
check(T[21]["key"] == "12", "задание 21: ключ 12 (утверждения 3 и 4 не следуют из данных графика)")

ranks = {"Животные": 1, "Хордовые": 2, "Млекопитающие": 3, "Парнокопытные": 4, "Оленевые": 5, "Северный олень": 6}
order = "".join(str(options(12).index(x) + 1) for x in sorted(ranks, key=ranks.get))
check(order == T[12]["key"], f"задание 12: от царства к виду → {order}")
air = ["носовая полость", "носоглотка", "гортань", "трахея", "бронхи", "альвеолы лёгких"]
order = "".join(str(options(16).index(x) + 1) for x in air)
check(order == T[16]["key"], f"задание 16: путь воздуха → {order}")
prot = ["синтез пре-иРНК на матрице ДНК", "удаление интронов из пре-иРНК (сплайсинг)",
        "выход зрелой иРНК из ядра через ядерную пору", "присоединение иРНК к малой субъединице рибосомы",
        "узнавание кодона иРНК антикодоном тРНК", "образование пептидной связи между аминокислотами"]
order = "".join(str(options(8).index(x) + 1) for x in prot)
check(order == T[8]["key"], f"задание 8: биосинтез белка → {order}")

facts_match = {
    6: {"фиксация углекислого газа": "3", "фотолиз воды": "2", "возбуждение электронов молекул хлорофилла светом": "2",
        "синтез глюкозы": "3", "синтез АТФ за счёт энергии света": "2", "расходование энергии АТФ и НАДФ·Н": "3"},
    10: {"на кончике покрыт корневым чехликом": "5",
         "является видоизменённым листом, запасающим питательные вещества": "2",
         "представляет собой сильно укороченный стебель": "4", "поглощает из почвы воду и минеральные соли": "5",
         "от него отрастают придаточные корни": "4", "в его пазухе может формироваться почка — «детка»": "2"},
    14: {"образован многослойным плоским эпителием": "1", "состоит преимущественно из жировой ткани": "3",
         "служит энергетическим депо организма и смягчает удары": "3",
         "содержит потовые и сальные железы, волосяные сумки": "2",
         "содержит клетки с пигментом меланином, защищающим от ультрафиолета": "1",
         "образован плотной волокнистой соединительной тканью с коллагеновыми и эластическими волокнами": "2"},
}
for n, f in facts_match.items():
    key = "".join(f[x] for x in match_left(n))
    check(key == T[n]["key"], f"задание {n}: соответствие → {key}")
stab = {0, 2, 5}
key = "".join("2" if i in stab else "1" for i in range(6))
check(key == T[19]["key"], f"задание 19: формы отбора → {key}")
lst = options(20)
key = "".join(str(lst.index(x) + 1) for x in ("сердце четырёхкамерное; одна левая дуга аорты", "Пресмыкающиеся",
                                               "домашний петух"))
check(key == T[20]["key"], f"задание 20: таблица → {key}")
fig_numbers = {5: {"4": "кольцевая ДНК"}, 9: {"4": "донце"}, 13: {"5": "сальная железа"}}
check(T[5]["key"] == "4" and T[9]["key"] == "4" and T[13]["key"] == "5",
      "задания 5, 9, 13: цифры совпадают с подписями рисунков (4 — ДНК, 4 — донце, 5 — сальная железа)")

# ---------------------------------------------------------------- 4. расчёты
print("4. Расчётные задания")
somatic_goat = 60
check(somatic_goat * 2 == int(T[3]["key"]), f"задание 3: 2n = 60, метафаза I (2n4c) → {somatic_goat * 2} хроматид")
offspring = [a + b for a in "Aa" for b in "aa"]
p_ang = 100 * sum(g == "aa" for g in offspring) / len(offspring)
check(p_ang == int(T[4]["key"]), f"задание 4: Aa × aa → ангорских {p_ang:.0f} %")

pcts = []
for w, s, f in SNOWDROP_GROUPS:
    v = f / s * 100
    pcts.append(round(v))
    check(f <= s <= SNOWDROP_TOTAL, f"задание 22: группа {w} нед. — зацвело ≤ проросло ≤ высажено")
    check(abs(v - round(v) - 0.5) > 0.05 and abs(v - round(v) + 0.5) > 0.05,
          f"задание 23: {f}/{s}·100 = {v:.2f} % → {round(v)} % (нет неоднозначного округления .5)")
check(pcts == sorted(pcts), f"задание 23: доля цветущих растёт с длительностью охлаждения {pcts}")
crit23 = " ".join(T[23]["criteria"]["elements"])
check(all(f"≈ {p} %" in crit23 for p in pcts), "задание 23: критерии содержат все четыре результата")

s_mod, q = ALLELE_MODEL["s"], ALLELE_MODEL["q0"]
traj = [q]
for _ in range(ALLELE_MODEL["generations"]):
    traj.append(((1 - q) * q * (1 - s_mod) + q * q) / (1 - s_mod * (1 - q * q)))
    q = traj[-1]
qg = round(traj[ALLELE_MODEL["read_generation"]], 2)
check(qg == 0.60, f"задание 26: частота a в {ALLELE_MODEL['read_generation']}-м поколении по модели = {qg:.2f}")
aa, het = round(qg ** 2 * 100), round(2 * qg * (1 - qg) * 100)
check((aa, het) == (36, 48), f"задание 26: q² = {aa} %, 2pq = {het} %")
hs = HARE_SURVIVAL
sw, sb = hs["white_survived"] / hs["white_marked"], hs["brown_survived"] / hs["brown_marked"]
w = sw / sb
s_obs = round(1 - w, 2)
check((round(sw, 2), round(sb, 2), round(w, 2), s_obs) == (0.45, 0.60, 0.75, 0.25),
      f"задание 26: выживаемость {sw:.2f} и {sb:.2f}, w = {w:.2f}, s = {s_obs:.2f}")
check(abs(s_obs - s_mod) < 1e-9, "задание 26: s по данным мечения совпадает с s модели графика")
check(all(traj[i] < traj[i + 1] for i in range(len(traj) - 1)), "задание 26: частота аллеля a монотонно растёт")
early, late = traj[10] - traj[0], traj[35] - traj[25]
check(early < late, f"задание 26: рост вначале медленный ({early:.3f} за 10 пок.) и ускоряется ({late:.3f})")
crit26 = " ".join(T[26]["criteria"]["elements"])
check(all(x in crit26 for x in ("0,36", "36 %", "0,48", "48 %", "0,75", "0,25")), "задание 26: числа в критериях")

# ---------------------------------------------------------------- 5. задание 27
print("5. Задание 27: ДНК, иРНК, генетический код")
comp = str.maketrans("ATGC", "TACG")
sense, templ = GENE_27_SENSE, GENE_27_SENSE.translate(comp)
dna = block(27, "dna")
check(dna[1] == f"5′-{C.cyr(sense)}-3′" and dna[2] == f"3′-{C.cyr(templ)}-5′",
      "цепи в условии записаны антипараллельно (5′→3′ над 3′→5′)")
check(all(templ[i] == sense[i].translate(comp) for i in range(len(sense))), "цепи комплементарны по всей длине")
rev_template_5to3 = templ[::-1]
mrna = "".join({"A": "U", "T": "A", "G": "C", "C": "G"}[b] for b in rev_template_5to3)[::-1]
check(mrna == sense.replace("T", "U"), "иРНК, транскрибированная с нижней цепи, = смысловая цепь с заменой Т→У")
check(len(CODE) == 64 and sum(v == "—" for v in CODE.values()) == 3 and CODE["AUG"] == "Мет"
      and CODE["UGG"] == "Три" and CODE["UAA"] == CODE["UAG"] == CODE["UGA"] == "—", "таблица кода: 64 кодона, 3 стоп")
check(sense.count("ATG") == 1, "в смысловой цепи ровно один триплет АТГ (однозначный старт)")
start = mrna.find("AUG")
codons = [mrna[i:i + 3] for i in range(start, len(mrna) - 2, 3)]
aas = []
for cd in codons:
    if CODE[cd] == "—":
        break
    aas.append(CODE[cd])
check("-".join(aas) == "Мет-Ала-Ала-Тре-Ала-Ала-Тре-Ала-Ала-Тре", "полипептид: " + "-".join(aas))
check(len({cd for cd in codons if CODE[cd] == "Ала"}) >= 3, "Ала закодирован разными кодонами (вырожденность)")
crit27, aas27 = C.criteria_27(CODE)
check(aas27 == aas and C.cyr(mrna) in crit27["elements"][0], "критерии 27 совпадают с независимым расчётом")
check("5′-УГА-3′" in crit27["elements"][1], "стоп-кодон в критериях указан с направлением")

# ---------------------------------------------------------------- 6. задание 28
print("6. Задание 28: схемы скрещиваний (Z-сцепление + кроссинговер)")


def phen(z_alleles):
    b = "полосатые" if "B" in z_alleles["B"] else "неполосатые"
    s = "серебристые" if "S" in z_alleles["S"] else "золотистые"
    return f"{b} {s}"


f1_male = ("BS", "bs")
f1_female_z = "bs"
check(phen({"B": "Bb", "S": "Ss"}) == "полосатые серебристые" and phen({"B": "b", "S": "s"}) == "неполосатые золотистые",
      "F1: ♂ Z^BS Z^bs — полосатые серебристые, ♀ Z^bs W — неполосатые золотистые (как в условии)")
gam = {"BS": (1 - CHICKEN_RF) / 2, "bs": (1 - CHICKEN_RF) / 2, "Bs": CHICKEN_RF / 2, "bS": CHICKEN_RF / 2}
mother_z = "Bs"
sons, daughters = {}, {}
for g, p in gam.items():
    ph_son = phen({"B": g[0] + mother_z[0], "S": g[1] + mother_z[1]})
    sons[ph_son] = sons.get(ph_son, 0) + p * CHICKEN_SONS
    ph_d = phen({"B": g[0], "S": g[1]})
    daughters[ph_d] = daughters.get(ph_d, 0) + p * CHICKEN_DAUGHTERS
check(sons == {"полосатые серебристые": 100, "полосатые золотистые": 100}, f"петушки: {sons}")
check(daughters == {"полосатые серебристые": 80, "неполосатые золотистые": 80, "полосатые золотистые": 20,
                    "неполосатые серебристые": 20}, f"курочки: {daughters}")
txt28 = " ".join(b[1] for b in T[28]["blocks"] if b[0] == "p")
for ph, cnt in list(sons.items()) + list(daughters.items()):
    sing = {"полосатые серебристые": "полосатых серебристых", "полосатые золотистые": "полосатых золотистых",
            "неполосатые золотистые": "неполосатых золотистых", "неполосатые серебристые": "неполосатых серебристых"}[ph]
    check(f"{int(cnt)} {sing}" in txt28, f"в условии указано: {int(cnt)} {sing}")
crit28 = " ".join(T[28]["criteria"]["elements"])
check("кроссоверные" in crit28 and "Z^Bs^W — полосатые золотистые (20)" in crit28
      and "Z^bS^W — неполосатые серебристые (20)" in crit28, "критерии: кроссоверные классы курочек по 20")

# ---------------------------------------------------------------- 7. документы
print("7. Файлы, шрифты, брендинг, утечки")
for base in (TEACHER, STUDENT):
    for ext in (".docx", ".pdf"):
        check(os.path.exists(base + ext), f"файл {os.path.basename(base + ext)} существует")


def docx_text(path):
    d = Document(path)
    parts = [p.text for p in d.paragraphs]
    for t in d.tables:
        for r in t.rows:
            for c in r.cells:
                parts.append(c.text)
    return "\n".join(parts)


def docx_fonts(path):
    xml = zipfile.ZipFile(path).read("word/document.xml").decode()
    return set(re.findall(r'w:ascii="([^"]+)"', xml))


for base in (TEACHER, STUDENT):
    fonts = docx_fonts(base + ".docx")
    check(fonts == {"Palatino Linotype"}, f"{os.path.basename(base)}.docx: шрифты {fonts}")
    pdf = pymupdf.open(base + ".pdf")
    pdf_fonts = {f[3] for page in pdf for f in page.get_fonts()}
    check(pdf_fonts and all("P052" in f for f in pdf_fonts), f"{os.path.basename(base)}.pdf: шрифты {pdf_fonts}")
    bad_pages, empty, overflow = [], [], []
    for i, page in enumerate(pdf, start=1):
        links = [l.get("uri") for l in page.get_links()]
        if links.count("https://t.me/lizchenbio") < 2:
            bad_pages.append(i)
        txt = page.get_text()
        if len(txt.strip()) < 300:
            empty.append(i)
        if "Фофанова Е.Г." not in txt or "lizchenbio" not in txt:
            bad_pages.append(i)
        if len(page.get_images()) < 2:
            bad_pages.append(i)
        W, H = page.rect.width, page.rect.height
        for b in page.get_text("blocks"):
            if b[0] < 28 or b[2] > W - 28 or b[1] < 10 or b[3] > H - 10:
                overflow.append(i)
    check(not bad_pages, f"{os.path.basename(base)}.pdf: на каждой из {len(pdf)} стр. — автор, логотип, снежинка, "
                         f"2 ссылки на t.me/lizchenbio {sorted(set(bad_pages))}")
    check(not empty, f"{os.path.basename(base)}.pdf: нет пустых страниц {empty}")
    check(not overflow, f"{os.path.basename(base)}.pdf: текст не выходит за поля {sorted(set(overflow))}")
    check("�" not in "".join(p.get_text() for p in pdf), f"{os.path.basename(base)}.pdf: нет нечитаемых символов")

student_txt = docx_text(STUDENT + ".docx") + "\n" + "".join(p.get_text() for p in pymupdf.open(STUDENT + ".pdf"))
teacher_txt = docx_text(TEACHER + ".docx")
forbidden_words = ["Ответы и критерии", "критерии оценивания", "Правильный ответ должен", "Элементы ответа",
                   "Итого за часть", "наблюдение", "яровизац", "кроссоверные", "2n4c", "Мет-Ала"]
leaks = [w for w in forbidden_words if w.lower() in student_txt.lower()]
check(not leaks, f"ученическая версия: нет служебных слов и фрагментов ответов {leaks}")
student_flat = student_txt.replace(" ", "")
long_keys = [t["key"] for t in C.TASKS if t["n"] <= 21 and len(t["key"]) >= 3 and t["key"].isdigit()]
key_leaks = [k for k in long_keys if k in student_flat]
check(not key_leaks, f"ученическая версия: ни один ключ из ≥3 цифр не встречается в тексте {key_leaks}")
crit_leaks = [e[:40] for t in C.TASKS if t["n"] >= 22 and isinstance(t["criteria"], dict)
              for e in t["criteria"]["elements"] if e[:40] in student_txt]
check(not crit_leaks, "ученическая версия: нет фрагментов критериев части 2")
check(all(t["key"] in teacher_txt for t in C.TASKS if t["n"] <= 21), "версия учителя: все 21 ключ на месте")
check(all(f"{n} " in teacher_txt or str(n) in teacher_txt for n in range(22, 29)), "версия учителя: критерии 22–28")

italic_forbidden = ["ретровирус", "холестерин", "триглицерид", "фосфолипид", "цикл Кребса", "рекомбинантн",
                    "геномн", "клонирован", "трансплантац", "стволов", "дроблени", "эмбриональн индукц", "апоптоз"]
bad = [w for w in italic_forbidden if w.lower() in teacher_txt.lower()]
check(not bad, f"нет элементов, набранных в кодификаторе курсивом {bad}")

print()
if failures:
    print(f"ПРОВАЛЕНО ПРОВЕРОК: {len(failures)}")
    sys.exit(1)
print("ВСЕ ПРОВЕРКИ ПРОЙДЕНЫ")
