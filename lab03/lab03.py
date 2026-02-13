RU = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"
M = len(RU)  # 33


def char_to_num(ch: str) -> int:
    """
    Буква -> число (1..33)
    """
    return RU.index(ch) + 1


def num_to_char(n: int) -> str:
    """
    Число -> буква (1..33)
    """
    return RU[n - 1]



def gamma_encrypt(text: str, gamma: str) -> str:
    """
    Шифрование гаммированием конечной гаммой
    """
    text = text.lower().replace(" ", "")
    gamma = gamma.lower()

    if len(gamma) < len(text):
        raise ValueError("Длина гаммы должна быть не меньше длины текста")

    result = []

    for p_ch, g_ch in zip(text, gamma):
        p = char_to_num(p_ch)
        g = char_to_num(g_ch)

        c = (p + g) % M
        if c == 0:
            c = M

        result.append(num_to_char(c))

    return "".join(result)



def gamma_decrypt(cipher: str, gamma: str) -> str:
    """
    Расшифрование гаммированием
    """
    cipher = cipher.lower()
    gamma = gamma.lower()

    result = []

    for c_ch, g_ch in zip(cipher, gamma):
        c = char_to_num(c_ch)
        g = char_to_num(g_ch)

        p = (c - g) % M
        if p == 0:
            p = M

        result.append(num_to_char(p))

    return "".join(result)



if __name__ == "__main__":
    text = "приказ"
    gamma = "моягамма"

    cipher = gamma_encrypt(text, gamma)
    plain = gamma_decrypt(cipher, gamma)

    print("Исходный текст :", text)
    print("Гамма          :", gamma)
    print("Шифртекст      :", cipher)
    print("Расшифрование  :", plain)
