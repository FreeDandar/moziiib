from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple, Optional


# ===== Алфавит (русский с Ё) для сортировки ключа и Виженера =====
RU = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"
RU_UP = RU.upper()

EN = "abcdefghijklmnopqrstuvwxyz"
EN_UP = EN.upper()


def _order_by_keyword(keyword: str, alphabet: str = RU) -> List[int]:
    """
    Возвращает порядок индексов столбцов по алфавитной сортировке букв ключа.
    Требование из методички: буквы пароля не повторяются.
    """
    kw = keyword.lower()
    if len(set(kw)) != len(kw):
        raise ValueError("Ключевое слово (пароль) должно содержать неповторяющиеся буквы.")

    pos = {ch: i for i, ch in enumerate(alphabet)}
    for ch in kw:
        if ch not in pos:
            raise ValueError("Ключ должен состоять из букв русского алфавита (включая Ё).")

    return [i for (i, _) in sorted(enumerate(kw), key=lambda t: pos[t[1]])]


# ================================================================
# 1) Маршрутное шифрование (столбцовая перестановка с паролем)
# ================================================================
def route_encrypt(text: str, n: int, keyword: str, pad: str = "а") -> str:
    """
    Методика:
    - разбить текст на блоки длины n (n = длина пароля/число столбцов),
    - получить m строк,
    - вписать построчно в таблицу m×n,
    - выписать по столбцам в порядке букв пароля (алфавитный порядок).
    """
    if n <= 1:
        raise ValueError("n должно быть > 1")
    if len(keyword) != n:
        raise ValueError("Длина пароля должна быть равна n (числу столбцов).")
    if pad not in RU:
        raise ValueError("pad должен быть русской буквой (например 'а').")

    # Удаляем пробелы, как часто делают в примерах криптограмм (можно отключить при желании)
    src = text.replace(" ", "")

    # добивка до кратности n
    r = len(src) % n
    if r:
        src += pad * (n - r)

    m = len(src) // n
    table = [list(src[i * n: (i + 1) * n]) for i in range(m)]

    order = _order_by_keyword(keyword, RU)

    out = []
    for col in order:
        for row in range(m):
            out.append(table[row][col])

    return "".join(out)


def route_decrypt(cipher: str, n: int, keyword: str) -> str:
    """
    Обратная операция:
    - известно, что шли по столбцам в порядке order,
    - заполняем столбцы в этом порядке,
    - читаем построчно.
    """
    if len(keyword) != n:
        raise ValueError("Длина пароля должна быть равна n.")
    if len(cipher) % n != 0:
        raise ValueError("Длина шифртекста должна делиться на n.")

    m = len(cipher) // n
    table = [[""] * n for _ in range(m)]

    order = _order_by_keyword(keyword, RU)

    idx = 0
    for col in order:
        for row in range(m):
            table[row][col] = cipher[idx]
            idx += 1

    return "".join("".join(row) for row in table)


# ================================================================
# 2) Решётка Флейснера (2k×2k) + выписка по столбцам с паролем
# ================================================================
def _rotate90(pos: Tuple[int, int], size: int) -> Tuple[int, int]:
    """Поворот координаты (r,c) по часовой стрелке на 90° в квадрате size×size."""
    r, c = pos
    return c, size - 1 - r


def _generate_grille_holes(k: int, base_holes: List[Tuple[int, int]]) -> List[List[Tuple[int, int]]]:
    """
    base_holes: список координат отверстий в первом положении на поле 2k×2k.
    Дальше поворачиваем решётку 3 раза.
    """
    size = 2 * k
    if any(not (0 <= r < size and 0 <= c < size) for r, c in base_holes):
        raise ValueError("Некорректные координаты отверстий.")
    if len(set(base_holes)) != len(base_holes):
        raise ValueError("Отверстия не должны повторяться.")

    holes_per_turn = []
    cur = base_holes
    for _ in range(4):
        holes_per_turn.append(cur)
        cur = [_rotate90(p, size) for p in cur]

    # Проверка: 4 набора отверстий должны покрыть все клетки без пересечений
    all_cells = [p for block in holes_per_turn for p in block]
    if len(set(all_cells)) != len(all_cells):
        raise ValueError("Отверстия пересекаются при поворотах — решётка некорректна.")
    if len(all_cells) != size * size:
        raise ValueError("Отверстия не покрывают весь квадрат 2k×2k (нужно ровно size^2 клеток).")

    return holes_per_turn


@dataclass(frozen=True)
class FleissnerKey:
    k: int
    # отверстия для первой ориентации (список size^2/4 координат)
    base_holes: List[Tuple[int, int]]
    # пароль для столбцовой выписки после заполнения квадрата
    column_keyword: str

    def validate(self) -> None:
        size = 2 * self.k
        if len(self.column_keyword) != size:
            raise ValueError("Для столбцовой выписки пароль должен иметь длину 2k (число столбцов).")
        _ = _order_by_keyword(self.column_keyword, RU)  # проверка уникальности/алфавита
        _ = _generate_grille_holes(self.k, self.base_holes)


def fleissner_encrypt(text: str, key: FleissnerKey, pad: str = "а") -> str:
    """
    1) заполняем квадрат 2k×2k по решётке (4 поворота) символами текста (без пробелов),
       при нехватке — дополняем pad.
    2) полученный квадрат выписываем по столбцам в порядке букв column_keyword.
    """
    key.validate()
    size = 2 * key.k

    src = text.replace(" ", "")
    need = size * size
    if len(src) < need:
        src += pad * (need - len(src))
    elif len(src) > need:
        # по методичке допускается убрать лишнее или подобрать k; здесь просто режем
        src = src[:need]

    grid = [[""] * size for _ in range(size)]
    holes_turns = _generate_grille_holes(key.k, key.base_holes)

    idx = 0
    for holes in holes_turns:
        for r, c in holes:
            grid[r][c] = src[idx]
            idx += 1

    order = _order_by_keyword(key.column_keyword, RU)

    out = []
    for col in order:
        for row in range(size):
            out.append(grid[row][col])
    return "".join(out)


def fleissner_decrypt(cipher: str, key: FleissnerKey) -> str:
    """
    Обратное:
    1) восстановить квадрат 2k×2k из шифртекста (он записан по столбцам в порядке ключа)
    2) считать символы через решётку (4 поворота) в порядке заполнения.
    """
    key.validate()
    size = 2 * key.k
    if len(cipher) != size * size:
        raise ValueError("Для решётки длина шифртекста должна быть ровно (2k)^2.")

    grid = [[""] * size for _ in range(size)]
    order = _order_by_keyword(key.column_keyword, RU)

    idx = 0
    for col in order:
        for row in range(size):
            grid[row][col] = cipher[idx]
            idx += 1

    holes_turns = _generate_grille_holes(key.k, key.base_holes)

    out = []
    for holes in holes_turns:
        for r, c in holes:
            out.append(grid[r][c])
    return "".join(out)


# ================================================================
# 3) Виженер (русский алфавит с Ё) — таблица/модульная арифметика
# ================================================================
def _vig_idx(ch: str, alphabet: str) -> int:
    return alphabet.index(ch)


def vigenere_encrypt(text: str, key: str, alphabet: str = RU) -> str:
    """
    Шифрование Виженера для русского алфавита (с Ё).
    Пробелы/знаки препинания сохраняем, ключ двигается только по буквам алфавита.
    """
    if not key:
        raise ValueError("Ключ не должен быть пустым.")
    key = key.lower()
    for ch in key:
        if ch not in alphabet:
            raise ValueError("Ключ должен состоять из букв русского алфавита (включая Ё).")

    m = len(alphabet)
    out = []
    j = 0

    for ch in text:
        low = ch.lower()
        if low in alphabet:
            pi = _vig_idx(low, alphabet)
            ki = _vig_idx(key[j % len(key)], alphabet)
            ci = (pi + ki) % m
            enc = alphabet[ci]
            out.append(enc.upper() if ch.isupper() else enc)
            j += 1
        else:
            out.append(ch)

    return "".join(out)


def vigenere_decrypt(cipher: str, key: str, alphabet: str = RU) -> str:
    if not key:
        raise ValueError("Ключ не должен быть пустым.")
    key = key.lower()
    for ch in key:
        if ch not in alphabet:
            raise ValueError("Ключ должен состоять из букв русского алфавита (включая Ё).")

    m = len(alphabet)
    out = []
    j = 0

    for ch in cipher:
        low = ch.lower()
        if low in alphabet:
            ci = _vig_idx(low, alphabet)
            ki = _vig_idx(key[j % len(key)], alphabet)
            pi = (ci - ki) % m
            dec = alphabet[pi]
            out.append(dec.upper() if ch.isupper() else dec)
            j += 1
        else:
            out.append(ch)

    return "".join(out)


# ================================================================
# Примеры запуска (можно оставить как demo)
# ================================================================
if __name__ == "__main__":
    print("=== 1) Маршрутное шифрование ===")
    text1 = "нельзя недооценивать противника"
    n = 6
    keyword = "пароль"  # 6 букв, без повторов
    c1 = route_encrypt(text1, n=n, keyword=keyword, pad="а")
    p1 = route_decrypt(c1, n=n, keyword=keyword)
    print("plain :", text1.replace(" ", ""))
    print("cipher:", c1)
    print("back :", p1)

    print("\n=== 2) Решётка Флейснера (пример k=2) ===")
    # Для k=2 нужно 4 отверстия в первой ориентации (size^2/4 = 16/4 = 4)
    # Ниже — один корректный вариант базовых отверстий (покрывает все клетки за 4 поворота).
    fleissner_key = FleissnerKey(
        k=2,
        base_holes=[(0, 0), (0, 1), (1, 0), (1, 1)],
        column_keyword="шифр",  # длина 2k=4, без повторов
    )
    text2 = "договор подписали"
    c2 = fleissner_encrypt(text2, fleissner_key, pad="а")
    p2 = fleissner_decrypt(c2, fleissner_key)
    print("plain :", text2.replace(" ", ""))
    print("cipher:", c2)
    print("back :", p2)

    print("\n=== 3) Виженер ===")
    text3 = "криптография серьезная наука"
    key3 = "математика"
    c3 = vigenere_encrypt(text3, key3)
    p3 = vigenere_decrypt(c3, key3)
    print("plain :", text3)
    print("cipher:", c3)
    print("back :", p3)
