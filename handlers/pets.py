from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from database.db import get_session
from database.models import Pet
from keyboards.menu import get_cancel_keyboard, get_main_menu

router = Router()


class AddPetStates(StatesGroup):
    name = State()
    pet_type = State()
    breed = State()
    age = State()


@router.callback_query(F.data == "add_pet")
async def add_pet_start(callback: types.CallbackQuery, state: FSMContext):
    await state.set_state(AddPetStates.name)
    await callback.message.answer(
        "Введите имя питомца:",
        reply_markup=get_cancel_keyboard()
    )
    await callback.answer()


@router.message(AddPetStates.name)
async def add_pet_name(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(AddPetStates.pet_type)
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Собака", callback_data="type_Собака")],
            [InlineKeyboardButton(text="Кошка", callback_data="type_Кошка")],
            [InlineKeyboardButton(text="Кролик", callback_data="type_Кролик")],
            [InlineKeyboardButton(text="Попугай", callback_data="type_Попугай")],
            [InlineKeyboardButton(text="Отмена", callback_data="cancel")]
        ]
    )
    await message.answer("Выберите вид питомца:", reply_markup=keyboard)


@router.callback_query(F.data.startswith("type_"))
async def add_pet_type(callback: types.CallbackQuery, state: FSMContext):
    pet_type = callback.data.split("_")[1]
    await state.update_data(pet_type=pet_type)
    await state.set_state(AddPetStates.breed)
    await callback.message.answer(
        "Введите породу питомца (например, Лабрадор):",
        reply_markup=get_cancel_keyboard()
    )
    await callback.answer()


@router.message(AddPetStates.breed)
async def add_pet_breed(message: types.Message, state: FSMContext):
    await state.update_data(breed=message.text)
    await state.set_state(AddPetStates.age)
    await message.answer(
        "Введите возраст питомца (целое число лет):",
        reply_markup=get_cancel_keyboard()
    )


@router.message(AddPetStates.age)
async def add_pet_age(message: types.Message, state: FSMContext):
    try:
        age = int(message.text)
        if age < 0 or age > 30:
            await message.answer(
                "Возраст должен быть в пределах от 0 до 30 лет. Попробуйте снова:",
                reply_markup=get_cancel_keyboard()
            )
            return
    except ValueError:
        await message.answer(
            "Возраст должен быть целым числом. Попробуйте снова:",
            reply_markup=get_cancel_keyboard()
        )
        return

    data = await state.get_data()
    session = get_session()
    try:
        pet = Pet(
            name=data["name"],
            pet_type=data["pet_type"],
            breed=data["breed"],
            age=age,
            owner_id=message.from_user.id
        )
        session.add(pet)
        session.commit()
    finally:
        session.close()

    await state.clear()
    await message.answer(
        f"Питомец {data['name']} успешно добавлен!",
        reply_markup=get_main_menu()
    )


@router.callback_query(F.data == "cancel")
async def cancel_callback(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.answer(
        "Действие отменено.",
        reply_markup=get_main_menu()
    )
    await callback.answer()


@router.callback_query(F.data == "my_pets")
async def my_pets(callback: types.CallbackQuery):
    session = get_session()
    try:
        pets = session.query(Pet).filter(Pet.owner_id == callback.from_user.id).all()
        if not pets:
            await callback.message.answer(
                "У вас еще нет питомцев. Добавьте первого через меню.",
                reply_markup=get_main_menu()
            )
        else:
            text = "Ваши питомцы:\n\n"
            for pet in pets:
                text += f"- {pet.name} ({pet.pet_type}), порода: {pet.breed}, возраст: {pet.age}\n\n"
            await callback.message.answer(text, reply_markup=get_main_menu())
    finally:
        session.close()
    await callback.answer()