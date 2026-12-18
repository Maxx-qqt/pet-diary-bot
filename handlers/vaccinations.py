from datetime import date, timedelta, datetime
from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from database.db import get_session
from database.models import Pet, Vaccination
from keyboards.menu import get_vaccinations_menu, get_cancel_keyboard, get_main_menu, get_pets_choice_keyboard

router = Router()


class AddVaccinationStates(StatesGroup):
    pet = State()
    vaccine_type = State()
    date = State()


@router.callback_query(F.data == "vaccinations")
async def vaccinations_menu(callback: types.CallbackQuery):
    await callback.message.answer(
        "Раздел Прививки. Выбери действие:",
        reply_markup=get_vaccinations_menu()
    )
    await callback.answer()


@router.callback_query(F.data == "add_vaccination")
async def add_vaccination_start(callback: types.CallbackQuery, state: FSMContext):
    session = get_session()
    try:
        pets = session.query(Pet).filter(Pet.owner_id == callback.from_user.id).all()
        if not pets:
            await callback.message.answer(
                "Сначала добавь питомца, потом можно будет добавить прививку.",
                reply_markup=get_main_menu()
            )
            await callback.answer()
            return
        await state.set_state(AddVaccinationStates.pet)
        await callback.message.answer(
            "Выбери питомца:",
            reply_markup=get_pets_choice_keyboard(pets, prefix="choose_pet_vacc")
        )
    finally:
        session.close()
    await callback.answer()


@router.callback_query(F.data.startswith("choose_pet_vacc_"))
async def add_vaccination_pet(callback: types.CallbackQuery, state: FSMContext):
    pet_id = int(callback.data.split("_")[-1])
    await state.update_data(pet_id=pet_id)
    await state.set_state(AddVaccinationStates.vaccine_type)
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Комплексная", callback_data="vtype_Комплексная")],
            [InlineKeyboardButton(text="Бешенство", callback_data="vtype_Бешенство")],
            [InlineKeyboardButton(text="От паразитов", callback_data="vtype_От паразитов")],
            [InlineKeyboardButton(text="Отмена", callback_data="cancel")]
        ]
    )
    await callback.message.answer("Выбери тип вакцины:", reply_markup=keyboard)
    await callback.answer()


@router.callback_query(F.data.startswith("vtype_"))
async def add_vaccination_type(callback: types.CallbackQuery, state: FSMContext):
    vaccine_type = callback.data.split("_", 1)[1]
    await state.update_data(vaccine_type=vaccine_type)
    await state.set_state(AddVaccinationStates.date)
    await callback.message.answer(
        "Введи дату прививки в формате ДД.ММ.ГГГГ (например, 01.05.2026):",
        reply_markup=get_cancel_keyboard()
    )
    await callback.answer()


@router.message(AddVaccinationStates.date)
async def add_vaccination_date(message: types.Message, state: FSMContext):
    try:
        parsed_date = datetime.strptime(message.text.strip(), "%d.%m.%Y").date()
    except ValueError:
        await message.answer(
            "Неверный формат даты. Введи в формате ДД.ММ.ГГГГ, например 01.05.2026:",
            reply_markup=get_cancel_keyboard()
        )
        return

    data = await state.get_data()
    session = get_session()
    try:
        vaccination = Vaccination(
            vaccine_type=data["vaccine_type"],
            date=parsed_date,
            pet_id=data["pet_id"]
        )
        session.add(vaccination)
        session.commit()
    finally:
        session.close()

    await state.clear()
    await message.answer(
        "Прививка сохранена.",
        reply_markup=get_vaccinations_menu()
    )


@router.callback_query(F.data == "vaccination_history")
async def vaccination_history(callback: types.CallbackQuery):
    session = get_session()
    try:
        vaccinations = (
            session.query(Vaccination)
            .join(Pet)
            .filter(Pet.owner_id == callback.from_user.id)
            .order_by(Vaccination.date.desc())
            .all()
        )
        if not vaccinations:
            await callback.message.answer(
                "История прививок пуста.",
                reply_markup=get_vaccinations_menu()
            )
        else:
            text = "История прививок:\n\n"
            for v in vaccinations:
                text += f"{v.date.strftime('%d.%m.%Y')} — {v.pet.name} — {v.vaccine_type}\n\n"
            await callback.message.answer(text, reply_markup=get_vaccinations_menu())
    finally:
        session.close()
    await callback.answer()


@router.callback_query(F.data == "upcoming_vaccinations")
async def upcoming_vaccinations(callback: types.CallbackQuery):
    today = date.today()
    session = get_session()
    try:
        vaccinations = (
            session.query(Vaccination)
            .join(Pet)
            .filter(Pet.owner_id == callback.from_user.id)
            .all()
        )
        if not vaccinations:
            await callback.message.answer(
                "Прививок пока нет.",
                reply_markup=get_vaccinations_menu()
            )
        else:
            latest_vaccinations = {}
            for v in vaccinations:
                key = (v.pet_id, v.vaccine_type)
                if key not in latest_vaccinations or v.date > latest_vaccinations[key].date:
                    latest_vaccinations[key] = v

            text = "Ближайшие и просроченные:\n\n"
            found = False
            for v in latest_vaccinations.values():
                next_date = v.date + timedelta(days=365)
                days_left = (next_date - today).days
                if days_left <= 30:
                    found = True
                    if days_left < 0:
                        status = f"просрочено на {abs(days_left)} дн."
                    else:
                        status = f"осталось {days_left} дн."
                    text += f"{v.pet.name} — {v.vaccine_type} — следующая дата {next_date.strftime('%d.%m.%Y')} ({status})\n\n"
            if not found:
                text = "Ближайших и просроченных прививок нет. Все в порядке."
            await callback.message.answer(text, reply_markup=get_vaccinations_menu())
    finally:
        session.close()
    await callback.answer()