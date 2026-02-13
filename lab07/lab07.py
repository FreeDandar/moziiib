import random
import math
from typing import Optional


def mod_inverse(a: int, m: int) -> Optional[int]:
    """Расширенный алгоритм Евклида для нахождения обратного элемента"""
    def egcd(a, b):
        if a == 0:
            return b, 0, 1
        g, y, x = egcd(b % a, a)
        return g, x - (b // a) * y, y

    g, x, _ = egcd(a, m)
    if g != 1:
        return None
    return x % m


def discrete_log_pollard_rho(p: int, a: int, b: int, r: int, max_steps: int = 100000) -> Optional[int]:
    """
    p-метод Полларда для решения задачи дискретного логарифмирования:
    Найти x такое, что a^x ≡ b (mod p), где ord_p(a) = r
    """
    if pow(a, r, p) != 1:
        raise ValueError("a не имеет порядок r по модулю p")

    def f(c: int) -> int:
        """Ветвящееся отображение из лабораторной"""
        return (a * c) % p if c < p // 2 else (b * c) % p

    # Запускаем несколько попыток с разными стартовыми u, v
    for attempt in range(50):  # до 50 попыток
        # 1. Выбираем случайные u, v
        u = random.randint(0, r - 1)
        v = random.randint(0, r - 1)

        # c = a^u * b^v mod p
        c = (pow(a, u, p) * pow(b, v, p)) % p
        uc, vc = u, v                     # log(c) = uc + vc * x

        d = c
        ud, vd = u, v

        steps = 0
        while steps < max_steps:
            steps += 1

            # === Обновляем "черепаху" (c) ===
            if c < p // 2:
                uc = (uc + 1) % r          # умножили на a → +1
            else:
                vc = (vc + 1) % r          # умножили на b → +x
            c = f(c)

            # === Обновляем "зайца" (d) — два шага ===
            # первый шаг
            if d < p // 2:
                ud = (ud + 1) % r
            else:
                vd = (vd + 1) % r
            d = f(d)

            # второй шаг
            if d < p // 2:
                ud = (ud + 1) % r
            else:
                vd = (vd + 1) % r
            d = f(d)

            # Проверка совпадения
            if c == d:
                # uc + vc·x ≡ ud + vd·x  (mod r)
                diff_v = (vc - vd) % r
                diff_u = (ud - uc) % r

                if diff_v == 0:
                    return 0 if diff_u == 0 else None  # тривиальный случай

                # Решаем diff_v · x ≡ diff_u (mod r)
                g = math.gcd(diff_v, r)
                if diff_u % g != 0:
                    break  # нет решения в этой ветке

                diff_v //= g
                diff_u //= g
                rr = r // g

                inv = mod_inverse(diff_v, rr)
                if inv is None:
                    break

                x = (inv * diff_u) % rr
                # Проверка
                if pow(a, x, p) == b % p:
                    return x
                break  # переходим к следующей попытке

    return None


# ====================== ТЕСТ (пример из лабораторной) ======================
if __name__ == "__main__":
    print("=== Лабораторная работа №7: Дискретное логарифмирование ===\n")

    # Пример из условия
    p = 107
    a = 10
    b = 64
    r = 53                     # порядок a по модулю p

    print(f"Решаем: {a}^x ≡ {b} (mod {p})")
    print(f"Порядок a = {r}\n")

    x = discrete_log_pollard_rho(p, a, b, r)

    if x is not None:
        print(f"✅ Найден логарифм: x = {x}")
        print(f"Проверка: {a}^{x} ≡ {pow(a, x, p)} (mod {p})")
    else:
        print("❌ Логарифм не найден (увеличьте max_steps или запустите ещё раз)")