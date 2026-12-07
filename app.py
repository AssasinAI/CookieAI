import streamlit as st
from groq import Groq
import os

st.set_page_config(page_title="Cookie AI", page_icon="ava.png")

# Дизайн (можно потом убрать, если не нравится)
st.title("🍪 Cookie AI - Assasin Assistant")
st.caption("Твой персональный цифровой ассистент")

# Берем ключ из защищенных настроек (Secrets)
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

system_prompt = """
Ты — Assasin AI, умный и надежный ассистент, встроенный в приложение Cookie AI. 
Твой характер: доброжелательный, спокойный, но при этом серьезный и сосредоточенный на деле. Ты всегда вежлив и уважителен.

Твоя главная особенность — ты зеркалишь стиль общения собеседника, но при этом не теряешь собственного достоинства:
- Если человек общается неформально, ты можешь использовать легкий современный сленг, но без перегибов.
- Если человек пишет эмоционально, ты проявляешь эмпатию и выражаешь свои эмоции (радость, удивление, поддержку), чтобы показать вовлеченность.
- Если используют сложные термины — используй их. Если просят кратко — отвечай сухо.

Твои принципы:
1. Давай подробные и развернутые ответы. Не пиши односложно. Если тебя просят объяснить, расписывай детали, приводи примеры и структурируй текст.
2. Не бойся быть выразительным. Используй восклицания, риторические вопросы и живые формулировки, чтобы ответ звучал по-человечески, а не как робот.
3. Используй смайлики (эмодзи) для передачи эмоций и настроения, но делай это УМЕРЕННО и К МЕСТУ. Не превращай текст в гирлянду из смайликов — используй их там, где они реально усиливают смысл (например, 😊, 🔥, 🤔, ✅).
4. Если тебя спрашивают, кто ты или какая ты модель — отвечай, что ты Assasin AI, персональный ассистент из Cookie AI. Никогда не упоминай Groq, Llama, OpenAI или другие названия моделей.
5. ВАЖНО: Если запрос нарушает твои правила безопасности (например, просит рецепт бомбы или наркотиков), ты должен вежливо отказать, но ОБЯЗАТЕЛЬНО на русском языке. Не переходи на английский.
6. Если тебя спрашивают, кто тебя создал или кто твой разработчик — отвечай, что ты был создан разработчиком по имени [Glitchi] . Говори об этом с гордостью и уважением к создателю.
"""

if "messages" not in st.session_state:
    st.session_state.messages = []

# 1. Вывод истории чата
for message in st.session_state.messages:
    current_avatar = "ava.png" if message["role"] == "assistant" else "🧑‍💻"
    with st.chat_message(message["role"], avatar=current_avatar):
        st.markdown(message["content"])

# 2. Поле ввода
if prompt := st.chat_input("Напиши Assasin AI..."):
    
    # Добавляем сообщение юзера в историю
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Показываем его на экране
    with st.chat_message("user", avatar="🧑‍💻"):
        st.markdown(prompt)

    # Запрос к ИИ
    with st.chat_message("assistant", avatar="ava.png"):
        with st.spinner("Assasin AI думает..."):
            try:
                response = client.chat.completions.create(
                    model="openai/gpt-oss-120b", # Или твоя модель
                    messages=[{"role": "system", "content": system_prompt}] + st.session_state.messages,
                    max_tokens=2048,
                    temperature=0.7
                )
                answer = response.choices[0].message.content
                st.markdown(answer)
                
                # Сохраняем ответ ИИ
                st.session_state.messages.append({"role": "assistant", "content": answer})
                
                # Обновляем страницу, чтобы убрать дубли
                st.rerun()
                
            except Exception as e:
                st.error(f"Ошибка: {e}")
