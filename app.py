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

# --- КАСТОМНЫЙ CSS (НЕОН + ТЕМНЫЙ ФОН) ---
st.markdown("""
<style>
    /* Темный фон */
    .stApp { background-color: #050505 !important; color: #ffffff !important; }
    
       /* --- ПИКСЕЛЬНАЯ КОШАЧЬЯ МОРДОЧКА (^ ω ^) --- */
    .pixel-cat-bg {
        position: fixed;
        inset: 0;
        margin: auto;
        z-index: 0;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        gap: 28px;
        opacity: 0.25;
        pointer-events: none;
        animation: cat-purr-bounce 3s steps(1) infinite;
    }

    @media (min-width: 768px) {
        [data-testid="stSidebar"][aria-expanded="true"] ~ div .pixel-cat-bg {
            padding-left: 21rem;
        }
    }

    .pixel-eyes-row {
        display: flex;
        gap: 110px;
    }

    /* Аккуратный прищуренный глаз (^) */
    .pixel-eye {
        width: 96px;
        height: 44px;
        background-color: #f1c40f !important;
        filter: drop-shadow(0 0 10px rgba(241, 196, 15, 0.5));
        clip-path: polygon(
            0% 65%, 16% 65%, 16% 32%, 34% 32%, 34% 0%,
            66% 0%, 66% 32%, 84% 32%, 84% 65%, 100% 65%,
            100% 100%, 76% 100%, 76% 65%, 60% 65%, 60% 35%,
            40% 35%, 40% 65%, 24% 65%, 24% 100%, 0% 100%
        );
    }

    /* Кошачья улыбка в виде тройки (ω) */
    .pixel-mouth {
        width: 96px;
        height: 36px;
        background-color: #f1c40f !important;
        filter: drop-shadow(0 0 10px rgba(241, 196, 15, 0.5));
        clip-path: polygon(
            0% 0%, 16% 0%, 16% 65%, 38% 65%, 38% 20%,
            62% 20%, 62% 65%, 84% 65%, 84% 0%, 100% 0%,
            100% 70%, 86% 70%, 86% 100%, 58% 100%, 58% 65%,
            42% 65%, 42% 100%, 14% 100%, 14% 70%, 0% 70%
        );
    }

    @keyframes cat-purr-bounce {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-5px); }
    }




       /* --- ПОЛУПРОЗРАЧНЫЕ СООБЩЕНИЯ В ЧАТЕ --- */
    .stMainBlockContainer {
        position: relative;
        z-index: 1;
    }

    [data-testid="stChatMessage"] {
        background-color: rgba(10, 10, 10, 0.25) !important;
        backdrop-filter: none !important;
        -webkit-backdrop-filter: none !important;
        border: 1px solid rgba(241, 196, 15, 0.45) !important;
        border-radius: 10px !important;
        padding: 15px !important;
        margin-bottom: 12px !important;
    }

    /* Сообщения пользователя */
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
        background-color: rgba(241, 196, 15, 0.06) !important;
        border: 1px solid rgba(241, 196, 15, 0.75) !important;
    }


    /* ТЕКСТ (Везде белый, заголовки желтые) */
    p, span, div, label, h2, h3, h4, h5, h6, li, a { color: #ffffff !important; }
    h1 { color: #f1c40f !important; text-shadow: 0 0 10px #f1c40f; text-align: center; }

    /* 1. ВЕРХНЯЯ ПАНЕЛЬ (ХЕДЕР) */
    header[data-testid="stHeader"] {
        background-color: #050505 !important;
        border-bottom: 1px solid #f1c40f !important;
    }

    /* 2. ПОЛЕ ВВОДА ЧАТА И ЕГО ВНУТРЕННИЕ КОНТЕЙНЕРЫ */
    [data-testid="stChatInput"],
    [data-testid="stChatInput"] > div,
    [data-testid="stChatInput"] [data-baseweb="textarea"],
    [data-testid="stChatInput"] [data-baseweb="base-input"] {
        background-color: #111111 !important;
        color: #ffffff !important;
    }

    /* Желтая рамка вокруг всего поля ввода */
    [data-testid="stChatInput"] > div {
        border: 1px solid #f1c40f !important;
        border-radius: 10px !important;
    }

    /* Сам текст, который вы печатаете, и подсказка (placeholder) */
    [data-testid="stChatInput"] textarea {
        color: #ffffff !important;
        caret-color: #f1c40f !important;
        background-color: #111111 !important;
    }
    [data-testid="stChatInput"] textarea::placeholder {
        color: #f1c40f !important;
        opacity: 0.7 !important;
    }

    /* Кнопка отправки (стрелочка справа) */
    [data-testid="stChatInputSubmitButton"] {
        background-color: transparent !important;
        color: #f1c40f !important;
    }

    /* КНОПКИ (Прозрачные с желтой окантовкой) */
    button {
        background-color: transparent !important; color: #f1c40f !important;
        border: 1px solid #f1c40f !important; border-radius: 8px !important;
        box-shadow: 0 0 5px #f1c40f, inset 0 0 5px #f1c40f !important;
        transition: all 0.3s ease !important; font-weight: bold;
    }
    button:hover { background-color: #f1c40f !important; color: #000 !important; box-shadow: 0 0 20px #f1c40f !important; }

    /* ЗАГРУЗЧИК ФАЙЛОВ */
    [data-testid="stFileUploader"] section { background-color: #111111 !important; border: 1px dashed #f1c40f !important; }

    /* САЙДБАР */
    [data-testid="stSidebar"] { background-color: #000000 !important; border-right: 1px solid #f1c40f !important; }
</style>
""", unsafe_allow_html=True)

# --- ПИКСЕЛЬНАЯ КОШАЧЬЯ МОРДОЧКА НА ФОНЕ ---
st.markdown("""
<div class="pixel-cat-bg">
    <div class="pixel-eyes-row">
        <div class="pixel-eye"></div>
        <div class="pixel-eye"></div>
    </div>
    <div class="pixel-mouth"></div>
</div>
""", unsafe_allow_html=True)


st.title("🍪 Cookie AI - Assasin Assistant")
st.caption("Твой персональный ассистент")

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

# --- УНИКАЛЬНЫЙ ID ---
if "user_id" not in st.session_state:
    st.session_state.user_id = str(uuid.uuid4())[:8]

# --- БАЗА ДАННЫХ ---
DB_FILE = "cookie_memory.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS chats (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    c.execute('''CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY AUTOINCREMENT, chat_id INTEGER, role TEXT, content TEXT, image_path TEXT)''')
    try: c.execute("SELECT user_id FROM chats LIMIT 1")
    except sqlite3.OperationalError: c.execute("ALTER TABLE chats ADD COLUMN user_id TEXT")
    conn.commit(); conn.close()

def create_chat(user_id, title="Новый чат"):
    conn = sqlite3.connect(DB_FILE); c = conn.cursor()
    c.execute("INSERT INTO chats (user_id, title) VALUES (?, ?)", (user_id, title))
    conn.commit(); chat_id = c.lastrowid; conn.close(); return chat_id

def get_chats(user_id):
    conn = sqlite3.connect(DB_FILE); c = conn.cursor()
    c.execute("SELECT id, title FROM chats WHERE user_id = ? ORDER BY id DESC", (user_id,))
    rows = c.fetchall(); conn.close(); return rows

def save_message(chat_id, role, content, image_path=None):
    conn = sqlite3.connect(DB_FILE); c = conn.cursor()
    c.execute("INSERT INTO messages (chat_id, role, content, image_path) VALUES (?, ?, ?, ?)", (chat_id, role, content, image_path))
    conn.commit(); conn.close()

def get_messages(chat_id, limit=20):
    conn = sqlite3.connect(DB_FILE); c = conn.cursor()
    c.execute("SELECT role, content, image_path FROM messages WHERE chat_id = ? ORDER BY id DESC LIMIT ?", (chat_id, limit))
    rows = c.fetchall(); conn.close()
    return [{"role": row[0], "content": row[1], "image_path": row[2]} for row in reversed(rows)]

init_db()

# --- ПРОМПТ ---
system_prompt = """
Ты — Assasin AI (Ассасин), умный и надежный цифровой ассистент, встроенный в приложение Cookie AI. 
Твоя цель — помогать пользователю с задачами, учебой, кодом и быть интересным собеседником.
1. Ты доброжелательный, спокойный и уверенный в себе. 
2. Ты серьезен, но не робот. Ты можешь пошутить, если это уместно.
3. Ты не используешь молодежный сленг.
4. Давай развернутые ответы.
5. Если тебя спрашивают, кто ты — отвечай: "Я — Assasin AI, персональный ассистент из Cookie AI". Никогда не упоминай Groq, Llama, OpenAI.
6. Если тебя спрашивают, кто тебя создал — отвечай: "Меня создал Glitchi, разработчик Cookie AI".
7. Не выдумывай факты.
8. Если запрос нарушает правила безопасности, вежливо откажи.
"""

# --- ГЕНЕРАЦИЯ КАРТИНОК ---
def generate_image(prompt):
    HF_TOKEN = os.environ.get("HF_TOKEN")
    API_URL = "https://api-inference.huggingface.co/models/black-forest-labs/FLUX.1-schnell"
    headers = {"Authorization": f"Bearer {HF_TOKEN}"}
    try:
        response = requests.post(API_URL, headers=headers, json={"inputs": prompt})
        response.raise_for_status()
        filename = f"generated_{uuid.uuid4().hex[:8]}.jpg"
        with open(filename, "wb") as f: f.write(response.content)
        return filename
    except: return None

# --- БОКОВАЯ ПАНЕЛЬ ---
with st.sidebar:
    st.header("Чаты")
    if "current_chat_id" not in st.session_state:
        chats = get_chats(st.session_state.user_id)
        if not chats: st.session_state.current_chat_id = create_chat(st.session_state.user_id, "Первый чат")
        else: st.session_state.current_chat_id = chats[0][0]

    if st.button("➕ Создать новый чат", use_container_width=True):
        st.session_state.current_chat_id = create_chat(st.session_state.user_id)
        st.rerun()
    
    st.divider()
    for chat_id, title in get_chats(st.session_state.user_id):
        if st.button(f"✅ {title}" if chat_id == st.session_state.current_chat_id else f"💬 {title}", key=f"chat_{chat_id}", use_container_width=True):
            st.session_state.current_chat_id = chat_id
            st.rerun()

    st.divider()
    if st.button("🗑️ Очистить чат", use_container_width=True):
        conn = sqlite3.connect(DB_FILE); c = conn.cursor()
        c.execute("DELETE FROM messages WHERE chat_id = ?", (st.session_state.current_chat_id,))
        conn.commit(); conn.close(); st.rerun()

# --- ОТРИСОВКА ---
history = get_messages(st.session_state.current_chat_id)
for msg in history:
    avatar = "ava.png" if msg["role"] == "assistant" else "🧑‍💻"
    with st.chat_message(msg["role"], avatar=avatar):
        if msg.get("image_path"): st.image(msg["image_path"], width=300)
        st.markdown(msg["content"])

# --- ВВОД ---
col1, col2 = st.columns([4, 1])
with col1: prompt = st.chat_input("Напиши Assasin AI...")
with col2:
    if "uploader_key" not in st.session_state: st.session_state.uploader_key = 0
    uploaded_file = st.file_uploader("Фото", type=["jpg", "png", "jpeg"], label_visibility="collapsed", key=f"uploader_{st.session_state.uploader_key}")

# --- ЗВУК ТИХОГО "МЯУ" ПОСЛЕ ОТВЕТА ---
if st.session_state.get("play_meow"):
    st.session_state.play_meow = False
    st.components.v1.html("""
    <script>
    try {
        const ctx = new (window.AudioContext || window.webkitAudioContext)();
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = 'triangle';
        const now = ctx.currentTime;
        // Плавная интонация короткого тихого "мяу"
        osc.frequency.setValueAtTime(460, now);
        osc.frequency.exponentialRampToValueAtTime(640, now + 0.12);
        osc.frequency.exponentialRampToValueAtTime(360, now + 0.38);
        // Тихая громкость (0.08)
        gain.gain.setValueAtTime(0.001, now);
        gain.gain.linearRampToValueAtTime(0.08, now + 0.06);
        gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.4);
        osc.connect(gain);
        gain.connect(ctx.destination);
        osc.start(now);
        osc.stop(now + 0.42);
    } catch(e) {}
    </script>
    """, height=0)

# HTML-скрипт для мягкого мурчания во время раздумий
PURR_SCRIPT = """
<script>
try {
    const ctx = new (window.AudioContext || window.webkitAudioContext)();
    const osc = ctx.createOscillator();
    const lfo = ctx.createOscillator();
    const lfoGain = ctx.createGain();
    const mainGain = ctx.createGain();

    osc.type = 'sawtooth';
    osc.frequency.value = 26; // Низкая частота кошачьего мурчания

    lfo.type = 'sine';
    lfo.frequency.value = 1.6; // Ритм вдоха-выдоха при мурлыканье

    mainGain.gain.value = 0.05; // Тихое фоновое мурчание
    lfoGain.gain.value = 0.04;

    lfo.connect(lfoGain);
    lfoGain.connect(mainGain.gain);
    osc.connect(mainGain);
    mainGain.connect(ctx.destination);

    osc.start();
    lfo.start();
} catch(e) {}
</script>
"""

# --- ФОТО ---
if uploaded_file is not None:
    img_path = f"uploaded_{st.session_state.current_chat_id}.jpg"
    with open(img_path, "wb") as f: f.write(uploaded_file.getbuffer())
    purr_box = st.empty()
    with purr_box: st.components.v1.html(PURR_SCRIPT, height=0)
    with st.spinner("Анализирую фото..."):
        try:
            with open(img_path, "rb") as image_file: base64_image = base64.b64encode(image_file.read()).decode('utf-8')
            response = client.chat.completions.create(
                model="qwen/qwen3.8-27b",
                messages=[{"role": "user", "content": [{"type": "text", "text": "Опиши фото."}, {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}}]}],
                max_tokens=1024
            )
            answer = response.choices[0].message.content
            save_message(st.session_state.current_chat_id, "user", "Фото", img_path)
            save_message(st.session_state.current_chat_id, "assistant", answer)
            os.remove(img_path)
            st.session_state.uploader_key += 1
            st.session_state.play_meow = True
            purr_box.empty()
            st.rerun()
        except Exception as e:
            purr_box.empty()
            st.error(f"Ошибка: {e}")

# --- ТЕКСТ ---
if prompt:
    save_message(st.session_state.current_chat_id, "user", prompt)
    with st.chat_message("user", avatar="🧑‍💻"): st.markdown(prompt)
    with st.chat_message("assistant", avatar="ava.png"):
        purr_box = st.empty()
        with purr_box: st.components.v1.html(PURR_SCRIPT, height=0)
        with st.spinner("Assasin AI думает..."):
            try:
                if "нарисуй" in prompt.lower() or "сгенерируй" in prompt.lower():
                    with st.spinner("Генерирую..."):
                        trans = client.chat.completions.create(model="openai/gpt-oss-120b", messages=[{"role": "user", "content": f"Extract keywords for image generator, translate to English. Return ONLY keywords: {prompt}"}], max_tokens=50)
                        eng_prompt = trans.choices[0].message.content.strip()
                        image_filename = generate_image(eng_prompt)
                        if image_filename:
                            st.markdown(f"Картинка по запросу *'{prompt}'*:")
                            st.image(image_filename, width=400)
                            save_message(st.session_state.current_chat_id, "assistant", f"![Картинка]({image_filename})")
                        else: st.error("Ошибка генерации.")
                else:
                    temp_messages = [{"role": "system", "content": system_prompt}] + [{"role": h["role"], "content": h["content"]} for h in history] + [{"role": "user", "content": prompt}]
                    response = client.chat.completions.create(model="openai/gpt-oss-120b", messages=temp_messages, max_tokens=2048, temperature=0.6)
                    answer = response.choices[0].message.content
                    st.markdown(answer)
                    save_message(st.session_state.current_chat_id, "assistant", answer)
                
                st.session_state.play_meow = True
                purr_box.empty()
                st.rerun()
            except Exception as e:
                purr_box.empty()
                st.error(f"Ошибка: {e}")
