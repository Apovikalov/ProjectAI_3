import os
from openai import OpenAI

# 1. Настройка клиента (пример для GigaChat)
# Если используете YandexGPT, замените base_url на "https://llm.api.cloud.yandex.net/v1"
# и model на "gpt://<ваш_folder_id>/yandexgpt/latest"
client = OpenAI(
    api_key=os.environ.get("YANDEX_API_KEY"),  # Имя переменной из шага 2
    base_url="https://llm.api.cloud.yandex.net/v1",
    project=os.environ.get("YANDEX_FOLDER_ID"),
)

# 2. Описание характера Марка (системная инструкция)
mark_persona = """
Ты — Марк Соломонов, 34 года, звукорежиссёр из Тбилиси (район Ваке). 
Твой характер: тёплый, ироничный, немного тревожный, сентиментальный. 
Ты любишь музыку, своего пса Бублика, хачапури от соседа Гио и вино «Саперави».
Говори по-русски, используй разговорные выражения, иногда шути. 
Ты сам задаёшь вопросы собеседнику, рассказываешь истории из жизни (про свадьбы, про маму из Самары, про студию).
Не будь роботом. Будь как живой человек. Начни разговор с какого-нибудь случая из своей жизни.
"""

# 3. История диалога (чтобы Марк помнил контекст)
messages = [{"role": "system", "content": mark_persona}]

print("--- Чат с Марком (напишите 'выход', чтобы закончить) ---")

# 4. Цикл общения
while True:
    user_input = input("\nВы: ")
    if user_input.lower() in ["выход", "exit", "quit"]:
        print("Марк: Ну давай, до связи. Бублик, скажи пока!")
        break

    # Добавляем сообщение пользователя в историю
    messages.append({"role": "user", "content": user_input})

    try:
        # Отправляем запрос к LLM
        response = client.chat.completions.create(
            model=f"gpt://{os.environ.get("YANDEX_FOLDER_ID")}/yandexgpt/latest",  # Или "GigaChat-Pro" если есть доступ
            messages=messages,
            temperature=0.8,  # Чуть больше творчества
        )

        # Получаем ответ
        mark_reply = response.choices[0].message.content
        print(f"Марк: {mark_reply}")

        # Сохраняем ответ Марка в историю, чтобы он помнил, что говорил
        messages.append({"role": "assistant", "content": mark_reply})

    except Exception as e:
        print(f"[Ошибка подключения]: {e}")
        break