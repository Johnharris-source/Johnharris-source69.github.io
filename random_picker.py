import random

def pick_random(numbers, count=1, allow_repeat=False):
    if not numbers:
        print("Список чисел пустой!")
        return []
    if not allow_repeat and count > len(numbers):
        print(f"Нельзя выбрать {count} уникальных числа из {len(numbers)}.")
        return []
    if allow_repeat:
        return random.choices(numbers, k=count)
    else:
        return random.sample(numbers, k=count)

def main():
    print("=== Рандомный выбор чисел ===\n")

    raw = input("Введи числа через пробел или запятую: ")
    numbers = []
    for s in raw.replace(",", " ").split():
        try:
            numbers.append(float(s) if "." in s else int(s))
        except ValueError:
            print(f"  Пропускаю '{s}' — не число")

    if not numbers:
        print("Нет чисел для выбора.")
        return

    print(f"\nТвои числа: {numbers}")

    try:
        count = int(input("Сколько чисел выбрать? [1]: ") or 1)
    except ValueError:
        count = 1

    rep = input("Разрешить повторения? (д/н) [н]: ").strip().lower()
    allow_repeat = rep in ("д", "y", "yes", "да")

    print()
    history = []
    while True:
        result = pick_random(numbers, count, allow_repeat)
        if result:
            history.append(result)
            print(f"  🎲 Результат: {result}")

        again = input("\nЕщё раз? (д/н) [д]: ").strip().lower()
        if again in ("н", "n", "no", "нет"):
            break

    if history:
        print("\n=== История розыгрышей ===")
        for i, h in enumerate(history, 1):
            print(f"  #{i}: {h}")

if __name__ == "__main__":
    main()