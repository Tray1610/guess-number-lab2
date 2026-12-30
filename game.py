import random

MIN_NUMBER = 1
MAX_NUMBER = 100
MAX_ATTEMPTS = 7


def parse_answer(text):
    text = text.strip()
    if not text or not text.isascii() or not text.isdigit():
        return None
    text = text.lstrip("0") or "0"
    if len(text) > len(str(MAX_NUMBER)):
        return None
    number = int(text)
    if MIN_NUMBER <= number <= MAX_NUMBER:
        return number
    return None


def play(secret):
    attempts_left = MAX_ATTEMPTS
    print(f"Я загадал целое число от {MIN_NUMBER} до {MAX_NUMBER}. У вас {MAX_ATTEMPTS} попыток.")

    while attempts_left > 0:
        print(f"Осталось попыток: {attempts_left}")
        try:
            answer = input("Ваш ответ (или «выход»): ")
        except EOFError:
            print("\nВвод завершён. Игра окончена.")
            return

        if answer.strip().lower() == "выход":
            print("Игра завершена.")
            return

        number = parse_answer(answer)
        if number is None:
            print(f"Ошибка: введите целое число от {MIN_NUMBER} до {MAX_NUMBER} цифрами или «выход».")
            continue

        attempts_left -= 1
        used = MAX_ATTEMPTS - attempts_left

        if number == secret:
            print(f"Победа! Вы угадали число {secret}. Использовано попыток: {used}.")
            return

        if number > secret:
            print("Загаданное число меньше.")
        else:
            print("Загаданное число больше.")

    print(f"Поражение! Загаданное число: {secret}.")


if __name__ == "__main__":
    play(random.randint(MIN_NUMBER, MAX_NUMBER))
