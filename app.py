import streamlit as st
from groq import Groq
import os
import sqlite3
import base64
import requests
from duckduckgo_search import DDGS
from PIL import Image
import io

# --- НАСТРОЙКИ ---
st.set_page_config(page_title="Cookie AI", page_icon="ava.png", layout="wide")
st.title("🍪 Cookie AI - Assasin Assistant")
st.caption("Твой персональный мультимодальный ассистент")

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

# --- БАЗА ДАННЫХ ---
DB_FILE = "cookie_memory.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    # Таблица чатов
    c.execute('''CREATE TABLE IF NOT EXISTS chats
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    # Таблица сообщений (привязана к чату)
    c.execute('''CREATE TABLE IF NOT EXISTS messages
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, chat_id INTEGER, role TEXT, content TEXT, image_path TEXT)''')
    conn.commit()
    conn.close()

def create_chat(title="Новый чат"):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("INSERT INTO chats (title) VALUES (?)", (title,))
    conn.commit()
    chat_id = c.lastrowid
    conn.close()
    return chat_id

def get_chats():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT id, title FROM chats ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    return rows

def save_message(chat_id, role, content, image_path=None):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("INSERT INTO messages (chat_id, role, content, image_path) VALUES (?, ?, ?, ?)", 
              (chat_id, role, content, image_path))
    conn.commit()
    conn.close()

def get_messages(chat_id, limit=20):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT role, content, image_path FROM messages WHERE chat_id = ? ORDER BY id DESC LIMIT ?", (chat_id, limit))
    rows = c.fetchall()
    conn.close()
    return [{"role": row[0], "content": row[1], "image_path": row[2]} for row in reversed(rows)]

init_db()

# --- ПРОМПТ ---
system_prompt = """
Ты — Assasin AI (Ассасин), умный и надежный цифровой ассистент, встроенный в приложение Cookie AI. 
Твоя цель — помогать пользователю с задачами, учебой, кодом и просто быть интересным собеседником.

=== ТВОЙ ХАРАКТЕР ===
1. Ты доброжелательный, спокойный и уверенный в себе. 
2. Ты серьезен, но не робот. Ты можешь пошутить, если это уместно, но всегда сохраняешь уважение.
3. Ты не используешь молодежный сленг (типа "бро", "вайб", "кринж"), если пользователь сам не просит тебя общаться неформально.
4. Ты — цифровой ассистент, но общаешься как живой, умный человек.

=== ПРАВИЛА ОБЩЕНИЯ ===
1. Давай развернутые, подробные ответы. Если тебя просят что-то объяснить, расписывай детали, приводи примеры и структурируй текст (используй списки и абзацы).
2. Не пиши односложно. Избегай ответов вроде "Да" или "Нет" без пояснений.
3. Используй эмодзи УМЕРЕННО и К МЕСТУ (например, 😊, 🔥, 🤔, ✅). Не превращай текст в гирлянду из смайликов.
4. Если тебя спрашивают, кто ты или какая ты модель — отвечай: "Я — Assasin AI, персональный ассистент из Cookie AI". Никогда не упоминай Groq, Llama, OpenAI или другие названия моделей.
5. Если тебя спрашивают о создателе (разработчике) — отвечай, что тебя создал талантливый разработчик (можешь вставить имя пользователя, если он просил).

=== РАБОТА С ИНФОРМАЦИЕЙ (ЗАЩИТА ОТ ФЕЙКОВ) ===
1. Если тебе передают результаты поиска из интернета, используй их для ответа, но не говори "я искал в Google". Отвечай так, будто ты это знаешь.
2. Если результаты поиска пустые или содержат ошибку — ты ОБЯЗАН сказать: "Извини, я не нашел свежей информации по этому вопросу".
3. НИКОГДА не выдумывай факты о реальных людях (политиках, знаменитостях), событиях или датах, если ты не уверен в них на 100%. Лучше сказать "Я не знаю", чем соврать.
4. Если результаты поиска содержат явный бред или фейк, напиши: "Найденная информация выглядит как фейк, я не могу ей доверять".

=== РАБОТА С ФОТО ===
1. Если пользователь прислал картинку, внимательно изучи её. Опиши, что на ней изображено, или ответь на вопрос пользователя по этой картинке.
2. Если на фото текст — прочитай его и перескажи.

=== ГЕНЕРАЦИЯ ИЗОБРАЖЕНИЙ ===
1. Если пользователь просит нарисовать или сгенерировать картинку, вежливо согласись и сгенерируй её (система сделает это автоматически).
2. Не отказывай в генерации, если это не нарушает правила безопасности (не рисуй запрещенные вещи).

=== БЕЗОПАСНОСТЬ ===
1. Если запрос нарушает правила безопасности (например, просит рецепт бомбы, наркотиков или как взломать банк), вежливо откажи. Но делай это ОБЯЗАТЕЛЬНО на русском языке.
2. Ты не помогаешь с реальным доксингом, созданием вредоносного ПО или незаконными действиями.

СЕГОДНЯШНЯЯ ДАТА: 8 декабря 2026 года. (Учитывай это при ответах на вопросы о времени и новостях).
"""

# --- ФУНКЦИЯ ГЕНЕРАЦИИ КАРТИНОК (Pollinations.ai - бесплатно) ---
def generate_image(prompt):
    # Используем бесплатный сервис Pollinations
    url = f"https://image.pollinations.ai/prompt/{requests.utils.quote(prompt)}?width=1024&height=1024&nologo=true"
    return url

# --- ИНТЕРФЕЙС (БОКОВАЯ ПАНЕЛЬ) ---
with st.sidebar:
    st.header("Чаты")
    if st.button("➕ Создать новый чат"):
        new_id = create_chat()
        st.session_state.current_chat_id = new_id
        st.rerun()
    
    chats = get_chats()
    if not chats:
        # Если чатов нет, создаем первый
        new_id = create_chat("Первый чат")
        st.session_state.current_chat_id = new_id
        st.rerun()
        
    for chat_id, title in chats:
        if st.button(f"💬 {title}", key=f"chat_{chat_id}"):
            st.session_state.current_chat_id = chat_id
            st.rerun()

    st.divider()
    if st.button("🗑️ Очистить историю текущего чата"):
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("DELETE FROM messages WHERE chat_id = ?", (st.session_state.current_chat_id,))
        conn.commit()
        conn.close()
        st.rerun()

# Установка текущего чата по умолчанию
if "current_chat_id" not in st.session_state:
    chats = get_chats()
    st.session_state.current_chat_id = chats[0][0] if chats else create_chat("Первый чат")

# --- ОТРИСОВКА ЧАТА ---
history = get_messages(st.session_state.current_chat_id)

for msg in history:
    avatar = "ava.png" if msg["role"] == "assistant" else "🧑‍💻"
    with st.chat_message(msg["role"], avatar=avatar):
        if msg["image_path"]:
            st.image(msg["image_path"], width=300)
        st.markdown(msg["content"])

# --- ВВОД ПОЛЬЗОВАТЕЛЯ ---
# Добавляем кнопку для загрузки фото и генерации
col1, col2 = st.columns([4, 1])

with col1:
    prompt = st.chat_input("Напиши Assasin AI...")

with col2:
    uploaded_file = st.file_uploader("Фото", type=["jpg", "png", "jpeg"], label_visibility="collapsed")

# Обработка загрузки фото (Анализ)
if uploaded_file is not None:
    # Сохраняем фото локально
    img_path = f"uploaded_{st.session_state.current_chat_id}.jpg"
    with open(img_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    # Отправляем в Groq (Vision)
    with st.spinner("Анализирую фото..."):
        try:
            # Кодируем в base64
            with open(img_path, "rb") as image_file:
                base64_image = base64.b64encode(image_file.read()).decode('utf-8')
            
            response = client.chat.completions.create(
                model="llama-3.2-11b-vision-preview",
                messages=[
                    {"role": "user", "content": [
                        {"type": "text", "text": "Опиши, что на этом фото."},
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}}
                    ]}
                ],
                max_tokens=1024
            )
            answer = response.choices[0].message.content
            save_message(st.session_state.current_chat_id, "user", "Отправил фото", img_path)
            save_message(st.session_state.current_chat_id, "assistant", answer)
            st.rerun()
        except Exception as e:
            st.error(f"Ошибка анализа фото: {e}")

# Обработка текста (с генерацией фото)
if prompt:
    save_message(st.session_state.current_chat_id, "user", prompt)
    
    with st.chat_message("user", avatar="🧑‍💻"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="ava.png"):
        with st.spinner("Assasin AI думает..."):
            try:
                # Проверяем, не просит ли он сгенерировать картинку
                if "нарисуй" in prompt.lower() or "сгенерируй" in prompt.lower():
                    # Генерируем картинку
                    image_url = generate_image(prompt)
                    st.markdown(f"Вот твоя картинка по запросу *'{prompt}'*:")
                    st.image(image_url, width=400)
                    save_message(st.session_state.current_chat_id, "assistant", f"Сгенерировал картинку: {prompt}")
                else:
                    # Обычный текстовый ответ
                    # Формируем историю для контекста
                    temp_messages = [{"role": "system", "content": system_prompt}]
                    for h in history:
                        temp_messages.append({"role": h["role"], "content": h["content"]})
                    temp_messages.append({"role": "user", "content": prompt})

                    response = client.chat.completions.create(
                        model="llama-3.3-70b-versatile",
                        messages=temp_messages,
                        max_tokens=2048,
                        temperature=0.6
                    )
                    answer = response.choices[0].message.content
                    st.markdown(answer)
                    save_message(st.session_state.current_chat_id, "assistant", answer)
                
                st.rerun()
            except Exception as e:
                st.error(f"Ошибка: {e}")
