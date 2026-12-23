"""Стандартный генетический код (иРНК, 5'->3') с русскими сокращениями аминокислот."""

BASES = "UCAG"
_AA = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"
RUS = {
    "F": "Фен", "L": "Лей", "S": "Сер", "Y": "Тир", "C": "Цис", "W": "Три", "P": "Про", "H": "Гис",
    "Q": "Глн", "R": "Арг", "I": "Иле", "M": "Мет", "T": "Тре", "N": "Асн", "K": "Лиз", "V": "Вал",
    "A": "Ала", "D": "Асп", "E": "Глу", "G": "Гли", "*": "—",
}

CODE = {
    a + b + c: RUS[_AA[16 * i + 4 * j + k]]
    for i, a in enumerate(BASES) for j, b in enumerate(BASES) for k, c in enumerate(BASES)
}
