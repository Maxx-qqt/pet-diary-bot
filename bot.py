import asyncio
from aiogram import Bot, Dispatcher
from PERSONAL_DATA import BOT_TOKEN
from database.db import init_db
from handlers import start, pets, vaccinations, medications, notes
from handlers.reminders import send_daily_reminders

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

dp.include_router(start.router)
dp.include_router(pets.router)
dp.include_router(vaccinations.router)
dp.include_router(medications.router)
dp.include_router(notes.router)

async def main():
    init_db()
    asyncio.create_task(send_daily_reminders(bot))
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())