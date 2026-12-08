import streamlit as st
from groq import Groq
import os
from googlesearch import search  # Новая библиотека для Google

# --- НАСТРОЙКИ ---
st.set_page_config(page_title="Cookie AI", page_icon="ava.png")
st.title("🍪 Cookie AI - Assasin Assistant")
st.caption("Твой персональный цифровой ассистент")

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

system_prompt = """
Ты — Assasin AI, умный и надежный ассистент, встроенный в приложение Cookie AI. 
Твой характер: доброжелательный, спокойный, но при этом серьезный и сосредоточенный на деле. 
Ты не используешь сленг, не ведешь себя панибратски, но всегда вежлив и уважителен.
1. Давай подробные ответы, приводи примеры и структурируй текст.
2. Используй эмодзи умеренно и к месту.
3. Если тебя спрашивают, кто ты — отвечай, что ты Assasin AI из Cookie AI.
4. Если тебе передают результаты поиска из Google, используй их для ответа, но не говори, что ты искал в интернете. Просто отвечай, как будто ты это знаешь.
5. ВАЖНО: Игнорируй фейки. Если информация выглядит как бред, отвечай на основе общих знаний.
"""

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "system", "content": system_prompt}]

# --- ФУНКЦИЯ ПОИСКА В GOOGLE ---
def search_google(query):
    try:
        # Ищем в Google (берем топ-3 ссылки)
        results = search(query, num_results=3, lang="ru")
        if not results:
            return "Ничего не найдено."
        
        search_text = "Ссылки из Google:\n"
        for res in results:
            search_text += f"- {res}\n"
        return search_text
    except Exception as e:
        return f"Ошибка поиска: {e}"

# --- ОТРИСОВКА ЧАТА ---
for message in st.session_state.messages:
    if message["role"] == "system":
        continue
    current_avatar = "ava.png" if message["role"] == "assistant" else "🧑‍💻"
    with st.chat_message(message["role"], avatar=current_avatar):
        st.markdown(message["content"])

# --- ПОЛЕ ВВОДА ---
if prompt := st.chat_input("Напиши Assasin AI..."):
    
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="🧑‍💻"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="ava.png"):
        with st.spinner("Assasin AI ищет в Google..."):
            try:
                # Проверяем, нужен ли поиск
                search_keywords = ["новости", "сегодня", "курс", "погода", "сейчас", "актуально", "последние", "вышла", "релиз", "2024", "2025", "2026"]
                need_search = any(word in prompt.lower() for word in search_keywords)
                
                if need_search:
                    search_results = search_google(prompt)
                    final_prompt = f"Пользователь спрашивает: {prompt}\n\nВот результаты поиска в Google:\n{search_results}\n\nОтветь на вопрос, используя эти данные (или свои знания, если данных мало)."
                else:
                    final_prompt = prompt

                temp_messages = st.session_state.messages[:-1].copy()
                temp_messages.append({"role": "user", "content": final_prompt})

                response = client.chat.completions.create(
                    model="openai/gpt-oss-120b", 
                    messages=temp_messages,
                    max_tokens=2048,
                    temperature=0.7
                )
                answer = response.choices[0].message.content
                st.markdown(answer)
                
                st.session_state.messages.append({"role": "assistant", "content": answer})
                st.rerun()
                
            except Exception as e:
                st.error(f"Ошибка: {e}")
