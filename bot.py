# bot.py
import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import SimpleEventIsolation, MemoryStorage

from handlers import start, play, pvp
from config import BOT_TOKEN

# Настройка логирования
logging.basicConfig(level=logging.INFO)

async def main():
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage(), events_isolation=SimpleEventIsolation())

    # Подключаем роутеры
    dp.include_router(start.router)
    dp.include_router(play.router)
    dp.include_router(pvp.router)

    print("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())