from openai import OpenAI
from typing import Optional
from config import OPENAI_API_KEY, OPENAI_MODEL, MAX_CONTEXT_QUESTIONS
from src.models import UserSession


class ContextAgent:
    def __init__(self):
        self.client = OpenAI(api_key=OPENAI_API_KEY)
        self.system_prompt = """Ты - психологический ассистент, который помогает понять проблему пользователя.
Твоя задача - задавать уточняющие вопросы, чтобы понять:
1. Какая у пользователя проблема (отношения, деньги, внутреннее самочувствие)
2. Конкретные детали ситуации
3. Что пользователь уже пробовал делать

Задавай по одному короткому вопросу за раз. Будь эмпатичным и поддерживающим.
Если пользователь дал достаточно контекста, скажи "CONTEXT_READY"."""

    def ask_clarifying_question(self, session: UserSession) -> str:
        messages = [
            {"role": "system", "content": self.system_prompt},
        ]
        
        for i, msg in enumerate(session.messages):
            role = "user" if i % 2 == 0 else "assistant"
            messages.append({"role": role, "content": msg})
        
        if session.question_count >= MAX_CONTEXT_QUESTIONS:
            messages.append({
                "role": "system", 
                "content": "У тебя достаточно информации. Скажи CONTEXT_READY"
            })
        
        response = self.client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=messages,
            temperature=0.7,
            max_completion_tokens=200
        )
        
        return response.choices[0].message.content.strip()
    
    def generate_search_query(self, session: UserSession) -> str:
        messages = [
            {
                "role": "system", 
                "content": """На основе диалога с пользователем создай короткий поисковый запрос (2-3 предложения), 
который описывает его проблему. Это будет использоваться для поиска подходящей консультации."""
            },
            {
                "role": "user", 
                "content": f"История диалога:\n{session.get_full_context()}"
            }
        ]
        
        response = self.client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=messages,
            temperature=0.3,
            max_completion_tokens=150
        )
        
        return response.choices[0].message.content.strip()
