import requests
from aiogram import Router, types, F
from aiogram.filters import Command
from database.db import get_session
from database.models import User
from keyboards.menu import get_main_menu, get_back_to_menu_keyboard

router = Router()

HELP_TEXT = (
    "Что умеет бот:\n\n"
    "1. Добавить питомца - нажми «Добавить питомца» и по шагам введи имя, вид, породу и возраст.\n"
    "2. Мои питомцы - показывает список твоих животных.\n"
    "3. Прививки - можно добавить прививку, посмотреть историю и ближайшие/просроченные.\n"
    "4. Лекарства - раздел для учета лекарств.\n"
    "5. Дневник - заметки о питомце. Добавляй любые записи, история сохраняется.\n\n"
    "Команды:\n"
    "/start - главное меню\n"
    "/help - эта справка\n\n"
    "Используй кнопки меню для навигации."
)


@router.message(Command("start"))
async def start_command(message: types.Message):
    session = get_session()
    try:
        user = session.query(User).filter(User.id == message.from_user.id).first()

        if not user:
            new_user = User(
                id=message.from_user.id,
                name=message.from_user.first_name
            )
            session.add(new_user)
            session.commit()

        await message.answer(
            f"Привет, {message.from_user.first_name}!\n"
            "Я бот Дневник питомца. Выбери действие из меню ниже:",
            reply_markup=get_main_menu()
        )
    finally:
        session.close()

def get_cat_fact():
    try:
        response = requests.get("https://catfact.ninja/fact", timeout=5)
        if response.status_code == 200:
            return response.json().get("fact", "")
    except Exception:
        return None
    return None


@router.message(Command("help"))
async def help_command(message: types.Message):
    fact = get_cat_fact()
    text = HELP_TEXT
    if fact:
        text += f"\n\nИнтересный факт о кошках:\n{fact}"
    await message.answer(text, reply_markup=get_back_to_menu_keyboard())


@router.callback_query(F.data == "help")
async def help_callback(callback: types.CallbackQuery):
    fact = get_cat_fact()
    text = HELP_TEXT
    if fact:
        text += f"\n\nИнтересный факт о кошках:\n{fact}"
    await callback.message.answer(text, reply_markup=get_back_to_menu_keyboard())
    await callback.answer()


@router.callback_query(F.data == "main_menu")
async def main_menu_callback(callback: types.CallbackQuery):
    await callback.message.answer(
        "Вы вернулись в главное меню.",
        reply_markup=get_main_menu()
    )
    await callback.answer()