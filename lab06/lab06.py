import math
import random
from typing import Optional, Tuple


def pollard_rho(n: int, max_attempts: int = 20) -> Optional[int]:
    """
    p-метод Полларда (Pollard’s rho algorithm)
    Возвращает нетривиальный делитель n или None, если не удалось найти
    """
    if n % 2 == 0:
        return 2
    if n < 4:
        return None

    def f(x: int, c: int) -> int:
        return (x * x + c) % n

    for attempt in range(max_attempts):
        c = random.randint(1, 20)          # случайный параметр c
        x = random.randint(0, n - 1)       # или фиксированно 2
        y = x
        d = 1

        while d == 1:
            x = f(x, c)
            y = f(f(y, c), c)              # "заяц" идёт в два раза быстрее
            d = math.gcd(abs(x - y), n)

        if 1 < d < n:
            return d

    return None  # не удалось за max_attempts


def fermat_factorization(n: int) -> Optional[Tuple[int, int]]:
    """
    Метод квадратов (Ферма)
    Возвращает пару (p, q) где n = p * q, p ≤ q
    """
    if n % 2 == 0:
        return 2, n // 2

    a = math.isqrt(n) + 1
    while True:
        b2 = a * a - n
        if b2 < 0:
            break
        b = math.isqrt(b2)
        if b * b == b2:
            return a - b, a + b
        a += 1
        # Защита от слишком больших n
        if a > n:
            break
    return None


def factorize(n: int) -> dict[int, int]:
    """
    Полное разложение числа n на простые множители
    Использует p-метод Полларда + перебор малых делителей
    """
    if n < 2:
        return {}

    factors = {}
    # Убираем двойки
    while n % 2 == 0:
        factors[2] = factors.get(2, 0) + 1
        n //= 2

    # Пробуем Полларда
    while n > 1:
        if n < 1000000:                     # для маленьких — обычный перебор
            for i in range(3, math.isqrt(n) + 1, 2):
                while n % i == 0:
                    factors[i] = factors.get(i, 0) + 1
                    n //= i
            if n > 1:
                factors[n] = 1
            break

        d = pollard_rho(n)
        if d is None:
            # Если Поллард не справился — пробуем Ферма
            res = fermat_factorization(n)
            if res:
                p, q = res
                d = p
            else:
                d = n  # не смогли разложить

        while n % d == 0:
            factors[d] = factors.get(d, 0) + 1
            n //= d

    return factors


# ====================== ТЕСТ ======================
if __name__ == "__main__":
    print("=== Лабораторная работа №6: Разложение чисел на множители ===\n")

    # Пример из лабораторной работы
    n = 1359331
    print(f"Число из примера: {n}")

    # p-метод Полларда
    d = pollard_rho(n)
    if d:
        print(f"1. p-метод Полларда → {d} × {n // d}  (проверка: {d * (n // d) == n})")

    # Метод Ферма
    res = fermat_factorization(n)
    if res:
        p, q = res
        print(f"2. Метод квадратов (Ферма) → {p} × {q}")

    print("\n" + "="*60)

    # Дополнительные тесты
    test_numbers = [91, 561, 1105, 1729, 1000000007 * 1000000009]
    for num in test_numbers:
        factors = factorize(num)
        print(f"{num:>15} = " + " × ".join([f"{p}^{e}" if e > 1 else f"{p}" for p, e in factors.items()]))