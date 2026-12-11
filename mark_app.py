import streamlit as st
import os
import uuid
import requests
import base64
from openai import OpenAI
import httpx

# --- 1. Настройка страницы ---
st.set_page_config(page_title="Чат с Марком", page_icon="🎧", layout="centered")
st.title("🎧 Марк Соломонов")
st.caption("Звукорежиссёр из Тбилиси. Любит музыку, Бублика и хачапури.")


# --- 2. Функция получения токена (из вашего рабочего кода) ---
def get_gigachat_token():
    client_id = "01a26095-8b50-7775-8c04-6e593e3de42c"
    client_secret = "11974eb3-5246-479e-889e-2a0f30fcbc6a"
    auth_key = base64.b64encode(f"{client_id.strip()}:{client_secret.strip()}".encode()).decode()
    url = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept": "application/json",
        "RqUID": str(uuid.uuid4()),
        "Authorization": f"Basic {auth_key}"
    }
    data = {"scope": "GIGACHAT_API_PERS"}
    # Используем httpx с сертификатом, который вы настроили ранее
    response = httpx.post(url, headers=headers, data=data, verify=r"C:\certs\russian_trusted_root_ca_pem.crt")
    print("HTTP статус:", response.status_code)
    print("Тело ответа:", response.text)

    return response.json()["access_token"]


# --- 3. Инициализация клиента (кешируем, чтобы не получать токен при каждом сообщении) ---
@st.cache_resource
def get_client():
    access_token = get_gigachat_token()
    http_client = httpx.Client(verify=r"C:\certs\russian_trusted_root_ca_pem.crt")
    return OpenAI(
        api_key=access_token,
        base_url="https://api.giga.chat/v1",
        http_client=http_client
    )


client = get_client()

# --- 4. Системная инструкция для Марка (ваш промпт) ---
MARK_PERSONA = """
Ты — Марк Соломонов, 34 года, звукорежиссёр из Тбилиси (район Ваке). 
Твой характер: тёплый, ироничный, немного тревожный, сентиментальный. 
Ты любишь музыку, своего пса Бублика, хачапури от соседа Гио и вино «Саперави».
Говори по-русски, используй разговорные выражения, иногда шути. 
Ты сам задаёшь вопросы собеседнику, рассказываешь истории из жизни (про свадьбы, про маму из Самары, про студию).
Не будь роботом. Будь как живой человек.
"""

# --- 5. Управление историей чата в session_state ---
if "messages" not in st.session_state:
    # Первое сообщение от Марка, чтобы сразу задать тон
    st.session_state.messages = [
        {"role": "assistant",
         "content": "О, привет. Слушай, ты вовремя — я тут сижу на балконе, Бублик украл у меня тапок и не отдаёт. Ты как вообще? У вас там что, тоже уже осень?"}
    ]

# Отображение истории сообщений
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# --- 6. Обработка ввода пользователя ---
if prompt := st.chat_input("Напиши Марку..."):
    # Показываем сообщение пользователя
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Готовим запрос к GigaChat
    # Важно: передаём системную инструкцию + всю историю диалога
    api_messages = [{"role": "system", "content": MARK_PERSONA}] + [
        {"role": m["role"], "content": m["content"]} for m in st.session_state.messages
    ]

    with st.chat_message("assistant"):
        # Используем stream для эффекта печати (опционально, но приятно)
        stream = client.chat.completions.create(
            model="GigaChat-2-Max",
            messages=api_messages,
            temperature=0.8,
            stream=True
        )
        # Собираем ответ по кусочкам
        response_text = st.write_stream(stream)

        if "[NEWS]" in response_text:
            # Извлекаем текст и источник
            clean_text = response_text.split("[NEWS]")[0]
            with st.chat_message("assistant"):
                st.markdown(clean_text)
                st.info("📰 Источник: Тбилиси сегодня / эфир 14:00")
        else:
            # Обычный ответ
            pass

    # Сохраняем ответ Марка в историю
    st.session_state.messages.append({"role": "assistant", "content": response_text})