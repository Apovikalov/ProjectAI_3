import os
import requests
import httpx
import uuid
import base64
from openai import OpenAI


# Получение токена доступа с использованием ключа авторизации
def get_gigachat_token():
    auth_key = os.environ.get("GIGACHAT_CREDENTIALS")  # имя переменной окружения, которую вы настроили
    url = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"

    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept": "application/json",
        "RqUID": str(uuid.uuid4()),  # можно сгенерировать с помощью uuid4
        "Authorization": f"Basic {auth_key}"  # обратите внимание: используется Basic, а не Bearer
    }
    data = {"scope": "GIGACHAT_API_PERS"}  # физическое лицо использует _PERS, корпоративное — _B2B

    response = requests.post(url, headers=headers, data=data, verify=False)
    return response.json()["access_token"]


# 1. Использование токена доступа для инициализации OpenAI-клиента
access_token = get_gigachat_token()
http_client = httpx.Client(verify=r"C:\certs\russian_trusted_root_ca_pem.crt")
client = OpenAI(
    api_key=access_token,  # здесь передаётся токен, а не ключ авторизации
    base_url="https://api.giga.chat/v1",
    http_client=http_client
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
            model="GigaChat-2-Max",  # Или "GigaChat-Pro" если есть доступ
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