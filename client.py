import asyncio
import httpx

base_url = "http://127.0.0.1:8000"


async def main():
    # Создаем один клиент на всю сессию, это быстрее и правильнее
    async with httpx.AsyncClient() as client:
        print("--- Электронный дневник запущен ---")
        print("Команды: 1 - добавить, 2 - статистика, exit - выход")

        while True:
            choice = input("\nВыберите действие: ").strip()

            if choice == "exit":
                break

            if choice == "1":
                subject = input("Введите предмет: ")
                try:
                    grade = int(input("Введите оценку (1-5): "))

                    # ПУШИМ ДАННЫЕ НА СЕРВЕР
                    # Передаем именно в json=, чтобы FastAPI распарсил это через Pydantic
                    response = await client.post(
                        f"{base_url}/grades",
                        json={"subject": subject, "grade": grade}
                    )

                    if response.status_code == 200:
                        print(f"✅ Успешно! Ответ сервера: {response.json()}")
                    else:
                        print(f"❌ Ошибка {response.status_code}: {response.text}")

                except ValueError:
                    print("Оценка должна быть числом!")

            elif choice == "2":
                # ПОЛУЧАЕМ ДАННЫЕ С СЕРВЕРА
                response = await client.get(f"{base_url}/grades")

                if response.status_code == 200:
                    grades = response.json()
                    print("\n--- Твои оценки ---")
                    for g in grades:
                        # Если в схеме есть id, выведи и его
                        print(f"ID: {g.get('id')} | {g['subject']}: {g['grade']}")
                else:
                    print("Не удалось получить данные.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nВыход из программы...")