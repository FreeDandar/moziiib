import random
from typing import Tuple


def jacobi_symbol(a: int, n: int) -> int:
    """2. Алгоритм вычисления символа Якоби (a/n)"""
    if n < 3 or n % 2 == 0:
        raise ValueError("n должно быть нечётным и >= 3")

    a = a % n
    result = 1

    while a != 0:
        # Убираем все множители 2
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5):
                result = -result

        # Меняем местами
        a, n = n, a

        # Правило квадратичной взаимности
        if a % 4 == 3 and n % 4 == 3:
            result = -result

        a = a % n

    return result if n == 1 else 0


def fermat_test(n: int, trials: int = 5) -> Tuple[bool, str]:
    """1. Тест Ферма"""
    if n < 2:
        return False, "Число составное"
    if n in (2, 3):
        return True, "Число простое"
    if n % 2 == 0:
        return False, "Число составное"

    for _ in range(trials):
        a = random.randint(2, n - 2)
        if pow(a, n - 1, n) != 1:
            return False, "Число n составное"

    return True, f"Число n, вероятно, простое (после {trials} испытаний)"


def solovay_strassen_test(n: int, trials: int = 5) -> Tuple[bool, str]:
    """3. Тест Соловея-Штрассена"""
    if n < 2:
        return False, "Число составное"
    if n in (2, 3):
        return True, "Число простое"
    if n % 2 == 0:
        return False, "Число составное"

    for _ in range(trials):
        a = random.randint(2, n - 2)
        r = pow(a, (n - 1) // 2, n)

        # Если не ±1 — точно составное
        if r not in (1, n - 1):
            return False, "Число n составное"

        s = jacobi_symbol(a, n)
        if r != (s % n):  # ← исправлено на стандартное условие
            return False, "Число n составное"

    return True, f"Число n, вероятно, простое (после {trials} испытаний)"


def miller_rabin_test(n: int, trials: int = 5) -> Tuple[bool, str]:
    """4. Тест Миллера-Рабина (самый сильный)"""
    if n < 2:
        return False, "Число составное"
    if n in (2, 3):
        return True, "Число простое"
    if n % 2 == 0:
        return False, "Число составное"

    # n-1 = 2^s * r
    r, s = n - 1, 0
    while r % 2 == 0:
        r //= 2
        s += 1

    for _ in range(trials):
        a = random.randint(2, n - 2)
        y = pow(a, r, n)

        if y == 1 or y == n - 1:
            continue

        for j in range(1, s):
            y = pow(y, 2, n)
            if y == 1:
                return False, "Число n составное"
            if y == n - 1:
                break
        else:
            return False, "Число n составное"

    return True, f"Число n, вероятно, простое (после {trials} испытаний)"


# ====================== ТЕСТЫ ======================
if __name__ == "__main__":
    print("=== Лабораторная работа №5: Вероятностные тесты простоты ===\n")

    numbers = [17, 19, 23, 91, 221, 561, 1105, 1729, 1000000007, 10000000019]

    for num in numbers:
        print(f"Число {num:>12}:")
        print(f"   Ферма              → {fermat_test(num, 10)[1]}")
        print(f"   Соловей-Штрассен   → {solovay_strassen_test(num, 10)[1]}")
        print(f"   Миллер-Рабин       → {miller_rabin_test(num, 10)[1]}")
        print("-" * 60)
