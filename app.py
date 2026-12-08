import streamlit as st
from groq import Groq
import os
from duckduckgo_search import DDGS

# --- НАСТРОЙКИ ---
st.set_page_config(page_title="Cookie AI", page_icon="ava.png")
st.title("🍪 Cookie AI - Assasin Assistant")
st.caption("Твой персональный цифровой ассистент")

# Берем ключ из защищенных настроек
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

# Системный промпт (характер)
system_prompt = """
Ты — Assasin AI, умный и надежный ассистент, встроенный в приложение Cookie AI. 
Твой характер: доброжелательный, спокойный, но при этом серьезный и сосредоточенный на деле. 
Ты не используешь сленг, не ведешь себя панибратски, но всегда вежлив и уважителен.
Твоя главная особенность — ты зеркалишь стиль общения собеседника.
1. Давай подробные ответы, приводи примеры и структурируй текст.
2. Используй эмодзи умеренно и к месту.
3. Если тебя спрашивают, кто ты — отвечай, что ты Assasin AI из Cookie AI. Не упоминай Groq, Llama и OpenAI.
4. Если запрос нарушает правила безопасности, откажи на русском языке.
5. Если тебе передают результаты поиска в интернете, используй их для ответа, но не говори, что ты искал в интернете. Просто отвечай, как будто ты это знаешь.
6. ВАЖНО: Если результаты поиска выглядят как фейк, бред или шутка (например, несуществующие даты, консоли PlayStation 6 или выдуманные технологии), ИГНОРИРУЙ их. Отвечай только на основе общеизвестных фактов.
7. Если ты не уверен в факте из поиска, лучше скажи "Я не нашел точной информации", чем выдумывай.
"""

# Загружаем историю (только в рамках текущей сессии)
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "system", "content": system_prompt}]

# --- ФУНКЦИЯ ПОИСКА В ИНТЕРНЕТЕ ---
def search_internet(query):
    try:
        # Ищем на русском языке, чтобы получать актуальные русскоязычные новости
        results = DDGS().text(query, max_results=3, region="ru-ru")
        if not results:
            return "Ничего не найдено."
        
        search_text = "Результаты поиска в интернете:\n"
        for res in results:
            search_text += f"- {res['title']}: {res['body']}\n"
        return search_text
    except Exception as e:
        return f"Ошибка поиска: {e}"

# --- ОТРИСОВКА ЧАТА ---
for message in st.session_state.messages:
    # Пропускаем системное сообщение
    if message["role"] == "system":
        continue
        
    current_avatar = "ava.png" if message["role"] == "assistant" else "🧑‍💻"
    with st.chat_message(message["role"], avatar=current_avatar):
        st.markdown(message["content"])

# --- ПОЛЕ ВВОДА ---
if prompt := st.chat_input("Напиши Assasin AI..."):
    
    # Добавляем сообщение юзера
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="🧑‍💻"):
        st.markdown(prompt)

    # Блок ответа ИИ
    with st.chat_message("assistant", avatar="ava.png"):
        with st.spinner("Assasin AI думает и ищет информацию..."):
            try:
                # ШАГ 1: Поиск в интернете
                search_results = search_internet(prompt)
                
                # ШАГ 2: Формируем запрос к ИИ
                temp_messages = st.session_state.messages.copy()
                temp_messages.append({
                    "role": "user", 
                    "content": f"Вот результаты поиска в интернете (используй их для ответа, если они полезны):\n{search_results}"
                })

                # ШАГ 3: Запрос к Groq
                response = client.chat.completions.create(
                    model="openai/gpt-oss-120b", 
                    messages=temp_messages,
                    max_tokens=2048,
                    temperature=0.7
                )
                answer = response.choices[0].message.content
                st.markdown(answer)
                
                # Сохраняем ответ в историю
                st.session_state.messages.append({"role": "assistant", "content": answer})
                
                # Обновляем страницу, чтобы убрать спиннер
                st.rerun()
                
            except Exception as e:
                st.error(f"Ошибка: {e}")
