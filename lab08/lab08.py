from typing import List, Tuple


class BigInt:
    """
    Простая реализация многозначной арифметики (big integer)
    Цифры хранятся в little-endian (индекс 0 — младший разряд)
    """

    def __init__(self, digits: List[int] = None, base: int = 10):
        self.digits = digits or [0]
        self.base = base
        self._normalize()

    def _normalize(self):
        """Удаляем ведущие нули и обрабатываем перенос"""
        while len(self.digits) > 1 and self.digits[-1] == 0:
            self.digits.pop()
        # если отрицательное — пока не реализовано (только >=0)

    def __str__(self):
        if not self.digits:
            return "0"
        return ''.join(str(d) for d in reversed(self.digits))


# ====================== АЛГОРИТМ 1 ======================
def add(u: List[int], v: List[int], b: int = 10) -> List[int]:
    """Алгоритм 1: Сложение неотрицательных чисел"""
    n = max(len(u), len(v))
    u = u + [0] * (n - len(u))
    v = v + [0] * (n - len(v))
    w = [0] * (n + 1)
    k = 0
    for j in range(n):
        t = u[j] + v[j] + k
        w[j] = t % b
        k = t // b
    w[n] = k
    return w


# ====================== АЛГОРИТМ 2 ======================
def subtract(u: List[int], v: List[int], b: int = 10) -> List[int]:
    """Алгоритм 2: Вычитание (u ≥ v)"""
    n = len(u)
    v = v + [0] * (n - len(v))
    w = [0] * n
    k = 0
    for j in range(n):
        t = u[j] - v[j] - k
        if t < 0:
            t += b
            k = 1
        else:
            k = 0
        w[j] = t
    return w


# ====================== АЛГОРИТМ 3 ======================
def multiply_classic(u: List[int], v: List[int], b: int = 10) -> List[int]:
    """Алгоритм 3: Умножение столбиком"""
    m, n = len(v), len(u)
    w = [0] * (m + n)
    for j in range(m):
        if v[j] == 0:
            continue
        k = 0
        for i in range(n):
            t = u[i] * v[j] + w[i + j] + k
            w[i + j] = t % b
            k = t // b
        w[j + n] = k
    return w


# ====================== АЛГОРИТМ 4 ======================
def multiply_fast(u: List[int], v: List[int], b: int = 10) -> List[int]:
    """Алгоритм 4: Быстрый столбик"""
    m, n = len(v), len(u)
    w = [0] * (m + n)
    for s in range(m + n - 1):
        t = 0
        for i in range(max(0, s - m + 1), min(s + 1, n)):
            t += u[i] * v[s - i]
        w[s] = t % b
        # перенос в следующий разряд будет обработан в следующем s
        if s + 1 < len(w):
            w[s + 1] += t // b
    return w


def divide(u: List[int], v: List[int], b: int = 10) -> Tuple[List[int], List[int]]:
    """
    Алгоритм 5 — деление многозначных чисел (Knuth D-алгоритм, упрощённый)
    u — делимое, v — делитель, little-endian
    Возвращает (частное q, остаток r), q и r тоже little-endian
    """
    if not v or (len(v) == 1 and v[0] == 0):
        raise ValueError("Деление на ноль")

    # Копируем входные массивы
    u = u[:]
    v = v[:]

    n = len(u) - 1
    t = len(v) - 1

    if n < t:
        return [0], u  # q = 0, r = u

    # Нормализация (сдвигаем, чтобы старшая цифра v ≥ b//2)
    d = b // (v[-1] + 1)
    if d > 1:
        u = multiply_classic(u, [d], b)
        v = multiply_classic(v, [d], b)
        # добавляем ведущий нуль, если нужно
        while len(u) <= n + 1:
            u.append(0)

    # Частное
    q_len = n - t + 1
    q = [0] * q_len

    # Основной цикл деления
    for i in range(n, t - 1, -1):
        # Оценка q_hat
        if u[i] == v[t]:
            q_hat = b - 1
        else:
            q_hat = (u[i] * b + u[i-1]) // v[t]

        # Коррекция q_hat (проверка переоценки)
        while True:
            # левая часть: q_hat * (v_t * b + v_{t-1})
            left = q_hat * (v[t] * b + (v[t-1] if t > 0 else 0))
            # правая часть: u_i * b² + u_{i-1}*b + u_{i-2}
            right = u[i] * b * b + u[i-1] * b + (u[i-2] if i >= 2 else 0)
            if left <= right:
                break
            q_hat -= 1

        # Вычитание q_hat * v * b^{i-t} из u
        borrow = 0
        for j in range(t + 1):
            pos = i - t + j
            sub = q_hat * v[j] + borrow
            if pos < len(u):
                u[pos] -= sub % b
                borrow = sub // b
                if u[pos] < 0:
                    u[pos] += b
                    borrow += 1
            else:
                borrow += sub // b

        # Если borrow остался — значит переоценили на 1
        if borrow:
            q_hat -= 1
            # Добавляем v * b^{i-t} обратно
            carry = 0
            for j in range(t + 1):
                pos = i - t + j
                if pos < len(u):
                    temp = u[pos] + v[j] + carry
                    u[pos] = temp % b
                    carry = temp // b

        q[i - t] = q_hat

    # Остаток — первые t+1 цифр u (после нормализации)
    r = u[:t + 1]

    # # Денормализация остатка (r // d)
    # if d > 1:
    #     r, _ = divide(r, [d], b)

    # Убираем ведущие нули
    while len(q) > 1 and q[-1] == 0:
        q.pop()
    while len(r) > 1 and r[-1] == 0:
        r.pop()

    return q, r

# ====================== ТЕСТЫ ======================
if __name__ == "__main__":
    print("=== Лабораторная работа №8: Многократная целочисленная арифметика ===\n")

    b = 10
    # Примеры в виде списков (little-endian)
    u = [3, 2, 1]      # 123
    v = [4, 5]         # 54

    print(f"Числа: u = 123, v = 54 (база {b})")

    print("1. Сложение          →", BigInt(add(u, v, b)).__str__())
    print("2. Вычитание         →", BigInt(subtract(u, v, b)).__str__())
    print("3. Умножение (столбик) →", BigInt(multiply_classic(u, v, b)).__str__())
    print("4. Быстрый столбик   →", BigInt(multiply_fast(u, v, b)).__str__())

    q, r = divide([9, 9, 9, 9], [3, 2], b)   # 9999 / 32
    print("5. Деление 9999 / 23 → частное =", BigInt(q).__str__(), "остаток =", BigInt(r).__str__())