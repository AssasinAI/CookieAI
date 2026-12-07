import streamlit as st
from groq import Groq

st.set_page_config(page_title="Cookie AI", page_icon="ava.png")
st.title("🐾🐈‍ Cookie AI - Assasin Assistant")

# Вставь свой ключ от Groq сюда (тот, что начинается на gsk_)
client = Groq(api_key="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")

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
"""

if "messages" not in st.session_state:
    st.session_state.messages = []

# 1. Вывод истории чата
for message in st.session_state.messages:
    # Если это ассистент, ставим картинку кота. Если юзер — ставим смайлик.
    current_avatar = "ava.png" if message["role"] == "assistant" else "🧑‍💻"
    
    with st.chat_message(message["role"], avatar=current_avatar):
        st.markdown(message["content"])

# 2. Поле ввода
if prompt := st.chat_input("Напиши Assasin AI..."):
    
    # 1. Добавляем сообщение юзера в историю
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # 2. Выводим сообщение юзера на экран (только для визуала, в память оно уже добавлено)
    with st.chat_message("user", avatar="🧑‍💻"):
        st.markdown(prompt)

    # 3. Блок ответа ИИ
    with st.chat_message("assistant", avatar="ava.png"):
        with st.spinner("Assasin AI думает..."):
            try:
                response = client.chat.completions.create(
                    model="openai/gpt-oss-120b",
                    messages=[{"role": "system", "content": system_prompt}] + st.session_state.messages,
                    max_tokens=2048,
                    temperature=0.7
                )
                answer = response.choices[0].message.content
                st.markdown(answer)
                
                # 4. Сохраняем ответ ИИ в историю
                st.session_state.messages.append({"role": "assistant", "content": answer})
                
                # 5. САМОЕ ВАЖНОЕ: принудительно перезапускаем страницу, чтобы убрать дубли
                st.rerun()
                
            except Exception as e:
                st.error(f"Ошибка: {e}")    
                with st.chat_message("assistant", avatar=r"C:\Users\yatox\Desktop\CookieAI\ava.png"):
        try:
            # Обращаемся к серверам Groq (мгновенно, без скачиваний)
            response = client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=[{"role": "system", "content": system_prompt}] + st.session_state.messages
            )
            answer = response.choices[0].message.content
            st.markdown(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})
        except Exception as e:
            st.error(f"Ошибка: {e}. Проверь ключ или VPN.")