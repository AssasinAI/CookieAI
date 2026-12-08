import streamlit as st
from groq import Groq
import os
import sqlite3
import base64
import requests
import uuid
from duckduckgo_search import DDGS

# --- НАСТРОЙКИ ---
st.set_page_config(page_title="Cookie AI", page_icon="ava.png", layout="wide")
st.title("🍪 Cookie AI - Assasin Assistant")
st.caption("Твой персональный мультимодальный ассистент")

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

# --- УНИКАЛЬНЫЙ ID ПОЛЬЗОВАТЕЛЯ ---
if "user_id" not in st.session_state:
    st.session_state.user_id = str(uuid.uuid4())[:8]

# --- БАЗА ДАННЫХ ---
DB_FILE = "cookie_memory.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    # Создаем таблицы, если их нет
    c.execute('''CREATE TABLE IF NOT EXISTS chats
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    c.execute('''CREATE TABLE IF NOT EXISTS messages
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, chat_id INTEGER, role TEXT, content TEXT, image_path TEXT)''')
    
    # ПРОВЕРКА И ДОБАВЛЕНИЕ КОЛОНКИ user_id (чтобы не было ошибки)
    try:
        c.execute("SELECT user_id FROM chats LIMIT 1")
    except sqlite3.OperationalError:
        c.execute("ALTER TABLE chats ADD COLUMN user_id TEXT")
        
    conn.commit()
    conn.close()

def create_chat(user_id, title="Новый чат"):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("INSERT INTO chats (user_id, title) VALUES (?, ?)", (user_id, title))
    conn.commit()
    chat_id = c.lastrowid
    conn.close()
    return chat_id

def get_chats(user_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT id, title FROM chats WHERE user_id = ? ORDER BY id DESC", (user_id,))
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
Ты — Assasin AI, умный и надежный ассистент из Cookie AI. 
Твой характер: доброжелательный, спокойный, но при этом серьезный.
СЕГОДНЯШНЯЯ ДАТА: 8 декабря 2026 года.
1. Давай развернутые ответы.
2. Используй эмодзи умеренно.
3. Если тебя спрашивают, кто ты — отвечай, что ты Assasin AI.
4. Не выдумывай факты. Если не знаешь — скажи "Я не нашел информации".
"""

def generate_image(prompt):
    url = f"https://image.pollinations.ai/prompt/{requests.utils.quote(prompt)}?width=1024&height=1024&nologo=true"
    return url

# --- БОКОВАЯ ПАНЕЛЬ ---
with st.sidebar:
    st.header("Чаты")
    
    if "current_chat_id" not in st.session_state:
        chats = get_chats(st.session_state.user_id)
        if not chats:
            new_id = create_chat(st.session_state.user_id, "Первый чат")
            st.session_state.current_chat_id = new_id
        else:
            st.session_state.current_chat_id = chats[0][0]

    if st.button("➕ Создать новый чат", use_container_width=True):
        new_id = create_chat(st.session_state.user_id)
        st.session_state.current_chat_id = new_id
        st.rerun()
    
    st.divider()
    
    chats = get_chats(st.session_state.user_id)
    for chat_id, title in chats:
        is_active = (chat_id == st.session_state.current_chat_id)
        btn_label = f"✅ {title}" if is_active else f"💬 {title}"
        if st.button(btn_label, key=f"chat_{chat_id}", use_container_width=True):
            st.session_state.current_chat_id = chat_id
            st.rerun()

    st.divider()
    if st.button("🗑️ Очистить текущий чат", use_container_width=True):
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("DELETE FROM messages WHERE chat_id = ?", (st.session_state.current_chat_id,))
        conn.commit()
        conn.close()
        st.rerun()

# --- ОТРИСОВКА ЧАТА ---
history = get_messages(st.session_state.current_chat_id)

for msg in history:
    avatar = "ava.png" if msg["role"] == "assistant" else "🧑‍💻"
    with st.chat_message(msg["role"], avatar=avatar):
        if msg.get("image_path"):
            st.image(msg["image_path"], width=300)
        st.markdown(msg["content"])

# --- ВВОД ПОЛЬЗОВАТЕЛЯ ---
col1, col2 = st.columns([4, 1])

with col1:
    prompt = st.chat_input("Напиши Assasin AI...")

with col2:
    if "uploader_key" not in st.session_state:
        st.session_state.uploader_key = 0
        
    uploaded_file = st.file_uploader("Фото", type=["jpg", "png", "jpeg"], label_visibility="collapsed", key=f"uploader_{st.session_state.uploader_key}")

# --- ОБРАБОТКА ФОТО ---
if uploaded_file is not None:
    img_path = f"uploaded_{st.session_state.current_chat_id}.jpg"
    with open(img_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    with st.spinner("Анализирую фото..."):
        try:
            with open(img_path, "rb") as image_file:
                base64_image = base64.b64encode(image_file.read()).decode('utf-8')
            
            response = client.chat.completions.create(
                model="qwen/qwen3.8-27b",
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
            
            # Сброс загрузчика
            os.remove(img_path)
            st.session_state.uploader_key += 1 
            st.rerun()
            
        except Exception as e:
            st.error(f"Ошибка анализа фото: {e}")

# --- ОБРАБОТКА ТЕКСТА ---
if prompt:
    save_message(st.session_state.current_chat_id, "user", prompt)
    
    with st.chat_message("user", avatar="🧑‍💻"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="ava.png"):
        with st.spinner("Assasin AI думает..."):
            try:
                if "нарисуй" in prompt.lower() or "сгенерируй" in prompt.lower():
                    image_url = generate_image(prompt)
                    st.markdown(f"Вот твоя картинка по запросу *'{prompt}'*:")
                    st.image(image_url, width=400)
                    save_message(st.session_state.current_chat_id, "assistant", f"Сгенерировал картинку: {prompt}")
                else:
                    temp_messages = [{"role": "system", "content": system_prompt}]
                    for h in history:
                        temp_messages.append({"role": h["role"], "content": h["content"]})
                    temp_messages.append({"role": "user", "content": prompt})

                    response = client.chat.completions.create(
                        model="openai/gpt-oss-120b",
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
