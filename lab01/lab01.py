RU_LOWER = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"
RU_UPPER = RU_LOWER.upper()

EN_LOWER = "abcdefghijklmnopqrstuvwxyz"
EN_UPPER = EN_LOWER.upper()



def caesar_encrypt(text: str, k: int) -> str:
    result = []

    for ch in text:
        if ch in RU_LOWER:
            i = RU_LOWER.index(ch)
            result.append(RU_LOWER[(i + k) % len(RU_LOWER)])

        elif ch in RU_UPPER:
            i = RU_UPPER.index(ch)
            result.append(RU_UPPER[(i + k) % len(RU_UPPER)])

        elif ch in EN_LOWER:
            i = EN_LOWER.index(ch)
            result.append(EN_LOWER[(i + k) % 26])

        elif ch in EN_UPPER:
            i = EN_UPPER.index(ch)
            result.append(EN_UPPER[(i + k) % 26])

        else:
            result.append(ch)

    return "".join(result)


def caesar_decrypt(text: str, k: int) -> str:
    return caesar_encrypt(text, -k)


msg = "Привет, мир! Ёжик"
enc = caesar_encrypt(msg, 3)
dec = caesar_decrypt(enc, 3)

print(enc)
print(dec)



def atbash(text: str) -> str:
    result = []

    for ch in text:
        if ch in RU_LOWER:
            result.append(RU_LOWER[::-1][RU_LOWER.index(ch)])

        elif ch in RU_UPPER:
            result.append(RU_UPPER[::-1][RU_UPPER.index(ch)])

        elif ch in EN_LOWER:
            result.append(EN_LOWER[::-1][EN_LOWER.index(ch)])

        elif ch in EN_UPPER:
            result.append(EN_UPPER[::-1][EN_UPPER.index(ch)])

        else:
            result.append(ch)

    return "".join(result)



msg = "Привет, мир!"
cipher = atbash(msg)

print(cipher)
print(atbash(cipher))  # исходный текст
