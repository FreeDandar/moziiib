def euclid_gcd(a: int, b: int) -> int:
    """1. Классический алгоритм Евклида"""
    a, b = abs(a), abs(b)
    while b != 0:
        a, b = b, a % b
    return a


def binary_gcd(a: int, b: int) -> int:
    """2. Бинарный алгоритм Евклида"""
    a, b = abs(a), abs(b)
    if a == 0 or b == 0:
        return a or b

    g = 1
    # Убираем общие степени двойки
    while (a % 2 == 0) and (b % 2 == 0):
        a //= 2
        b //= 2
        g *= 2

    u, v = a, b
    while u != 0:
        while u % 2 == 0:
            u //= 2
        while v % 2 == 0:
            v //= 2
        if u >= v:
            u -= v
        else:
            v -= u
    return g * v


def extended_euclid(a: int, b: int) -> tuple[int, int, int]:
    """3. Расширенный алгоритм Евклида (возвращает d, x, y: ax + by = d)"""
    a_orig, b_orig = a, b
    a, b = abs(a), abs(b)
    if b == 0:
        return a, 1 if a_orig >= 0 else -1, 0

    x0, x1 = 1, 0
    y0, y1 = 0, 1
    r0, r1 = a, b

    while r1 != 0:
        q = r0 // r1
        r0, r1 = r1, r0 - q * r1
        x0, x1 = x1, x0 - q * x1
        y0, y1 = y1, y0 - q * y1

    # Корректируем знаки
    sign_a = 1 if a_orig >= 0 else -1
    sign_b = 1 if b_orig >= 0 else -1
    return r0, x0 * sign_a, y0 * sign_b


def extended_binary_gcd(a: int, b: int) -> tuple[int, int, int]:
    """4. Расширенный бинарный алгоритм Евклида"""
    a_orig, b_orig = a, b
    a, b = abs(a), abs(b)
    if b == 0:
        return a, 1 if a_orig >= 0 else -1, 0
    if a < b:
        a, b = b, a  # алгоритм работает лучше, когда a ≥ b

    g = 1
    while (a % 2 == 0) and (b % 2 == 0):
        a //= 2
        b //= 2
        g *= 2

    u, v = a, b
    A, B = 1, 0
    C, D = 0, 1

    while u != 0:
        # 4.1 Пока u чётное
        while u % 2 == 0:
            u //= 2
            if (A % 2 == 0) and (B % 2 == 0):
                A //= 2
                B //= 2
            else:
                A = (A + b) // 2
                B = (B - a) // 2

        # 4.2 Пока v чётное
        while v % 2 == 0:
            v //= 2
            if (C % 2 == 0) and (D % 2 == 0):
                C //= 2
                D //= 2
            else:
                C = (C + b) // 2
                D = (D - a) // 2

        # 4.3 Вычитание
        if u >= v:
            u -= v
            A -= C
            B -= D
        else:
            v -= u
            C -= A
            D -= B

    d = g * v
    sign_a = 1 if a_orig >= 0 else -1
    sign_b = 1 if b_orig >= 0 else -1
    return d, C * sign_a, D * sign_b


# ====================== ТЕСТ ======================
if __name__ == "__main__":
    print("=== Лабораторная работа №4 ===\n")
    a = int(input("Введите a: "))
    b = int(input("Введите b: "))

    print("\nРезультаты:")

    print(f"1. Классический Евклид          → НОД = {euclid_gcd(a, b)}")

    print(f"2. Бинарный Евклид              → НОД = {binary_gcd(a, b)}")

    d, x, y = extended_euclid(a, b)
    print(f"3. Расширенный Евклид           → {d} = {x}·{a} + {y}·{b}   (проверка: {a*x + b*y})")

    d, x, y = extended_binary_gcd(a, b)
    print(f"4. Расширенный бинарный Евклид  → {d} = {x}·{a} + {y}·{b}   (проверка: {a*x + b*y})")