import os
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import FSInputFile
from openai import OpenAI
from typing import Dict
from config import TELEGRAM_BOT_TOKEN, OPENAI_API_KEY, OPENAI_MODEL, AUDIO_PATH
from src.models import UserSession
from src.agent import ContextAgent
from src.rag import RAGSystem


class AudioCoachBot:
    def __init__(self):
        self.bot = Bot(token=TELEGRAM_BOT_TOKEN)
        self.dp = Dispatcher()
        self.sessions: Dict[int, UserSession] = {}
        self.agent = ContextAgent()
        self.rag = RAGSystem()
        self.openai_client = OpenAI(api_key=OPENAI_API_KEY)
        
        self.register_handlers()
    
    def register_handlers(self):
        self.dp.message(Command("start"))(self.cmd_start)
        self.dp.message(Command("reset"))(self.cmd_reset)
        self.dp.message(F.text)(self.handle_message)
    
    async def cmd_start(self, message: types.Message):
        user_id = message.from_user.id
        self.sessions[user_id] = UserSession(user_id=user_id)
        
        await message.answer(
            "Привет! Я помогу тебе найти подходящую психологическую консультацию.\n\n"
            "Опиши свою проблему, и я задам несколько уточняющих вопросов."
        )
    
    async def cmd_reset(self, message: types.Message):
        user_id = message.from_user.id
        self.sessions[user_id] = UserSession(user_id=user_id)
        await message.answer("Сессия сброшена. Опиши свою проблему заново.")
    
    async def handle_message(self, message: types.Message):
        user_id = message.from_user.id
        
        if user_id not in self.sessions:
            self.sessions[user_id] = UserSession(user_id=user_id)
        
        session = self.sessions[user_id]
        session.add_message(message.text)
        
        if not session.context_ready:
            response = self.agent.ask_clarifying_question(session)
            
            if "CONTEXT_READY" in response:
                session.context_ready = True
                await message.answer("Ищу подходящую консультацию...")
                await self.process_search(message, session)
            else:
                session.add_message(response)
                session.question_count += 1
                await message.answer(response)
        else:
            await self.process_search(message, session)
    
    async def process_search(self, message: types.Message, session: UserSession):
        search_query = self.agent.generate_search_query(session)
        
        consultation = self.rag.search(search_query)
        
        if not consultation:
            await message.answer(
                "К сожалению, я не нашел подходящую консультацию. "
                "Попробуй описать проблему по-другому или обратись к специалисту."
            )
            return
        
        support_text = self.generate_support_message(session, consultation)
        
        await message.answer(support_text)
        
        audio_path = os.path.join(AUDIO_PATH, consultation.audio_file)
        
        if os.path.exists(audio_path):
            audio_file = FSInputFile(audio_path)
            await message.answer_audio(
                audio=audio_file,
                caption=f"Консультация: {consultation.title}"
            )
        else:
            await message.answer(
                f"Файл аудио не найден: {consultation.audio_file}"
            )
    
    def generate_support_message(self, session: UserSession, consultation) -> str:
        messages = [
            {
                "role": "system",
                "content": """Ты - эмпатичный психологический ассистент. 
На основе проблемы пользователя и найденной консультации создай короткое 
поддерживающее сообщение (2-3 предложения). Будь теплым и понимающим."""
            },
            {
                "role": "user",
                "content": f"""Проблема пользователя: {session.get_full_context()}

Найденная консультация: {consultation.title}
Категория: {consultation.category}

Создай поддерживающее сообщение."""
            }
        ]
        
        response = self.openai_client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=messages,
            temperature=0.8,
            max_completion_tokens=200
        )
        
        return response.choices[0].message.content.strip()
    
    async def start(self):
        print(f"Бот запущен. Консультаций в базе: {self.rag.get_collection_count()}")
        await self.dp.start_polling(self.bot)
    
    async def stop(self):
        await self.bot.session.close()
