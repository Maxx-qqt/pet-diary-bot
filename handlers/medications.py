from datetime import datetime
from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database.db import get_session
from database.models import Pet, Medication
from keyboards.menu import get_medications_menu, get_cancel_keyboard, get_main_menu, get_pets_choice_keyboard

router = Router()


class AddMedicationStates(StatesGroup):
    pet = State()
    name = State()
    start_date = State()
    end_date = State()
    frequency = State()
    note = State()


@router.callback_query(F.data == "medications")
async def medications_menu(callback: types.CallbackQuery):
    await callback.message.answer(
        "Раздел Лекарства. Выбери действие:",
        reply_markup=get_medications_menu()
    )
    await callback.answer()


@router.callback_query(F.data == "add_medication")
async def add_medication_start(callback: types.CallbackQuery, state: FSMContext):
    session = get_session()
    try:
        pets = session.query(Pet).filter(Pet.owner_id == callback.from_user.id).all()
        if not pets:
            await callback.message.answer(
                "Сначала добавь питомца, потом можно будет добавить лекарство.",
                reply_markup=get_main_menu()
            )
            await callback.answer()
            return
        await state.set_state(AddMedicationStates.pet)
        await callback.message.answer(
            "Выбери питомца:",
            reply_markup=get_pets_choice_keyboard(pets, prefix="choose_pet_med")
        )
    finally:
        session.close()
    await callback.answer()


@router.callback_query(F.data.startswith("choose_pet_med_"))
async def add_medication_pet(callback: types.CallbackQuery, state: FSMContext):
    pet_id = int(callback.data.split("_")[-1])
    await state.update_data(pet_id=pet_id)
    await state.set_state(AddMedicationStates.name)
    await callback.message.answer(
        "Введи название лекарства:",
        reply_markup=get_cancel_keyboard()
    )
    await callback.answer()


@router.message(AddMedicationStates.name)
async def add_medication_name(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text.strip())
    await state.set_state(AddMedicationStates.start_date)
    await message.answer(
        "Введи дату начала курса в формате ДД.ММ.ГГГГ (например, 01.12.2026):",
        reply_markup=get_cancel_keyboard()
    )


@router.message(AddMedicationStates.start_date)
async def add_medication_start_date(message: types.Message, state: FSMContext):
    try:
        start_date = datetime.strptime(message.text.strip(), "%d.%m.%Y").date()
    except ValueError:
        await message.answer(
            "Неверный формат даты. Введи в формате ДД.ММ.ГГГГ:",
            reply_markup=get_cancel_keyboard()
        )
        return

    await state.update_data(start_date=start_date)
    await state.set_state(AddMedicationStates.end_date)
    await message.answer(
        "Введи дату окончания курса в формате ДД.ММ.ГГГГ:",
        reply_markup=get_cancel_keyboard()
    )


@router.message(AddMedicationStates.end_date)
async def add_medication_end_date(message: types.Message, state: FSMContext):
    try:
        end_date = datetime.strptime(message.text.strip(), "%d.%m.%Y").date()
    except ValueError:
        await message.answer(
            "Неверный формат даты. Введи в формате ДД.ММ.ГГГГ:",
            reply_markup=get_cancel_keyboard()
        )
        return

    data = await state.get_data()
    if end_date < data["start_date"]:
        await message.answer(
            "Дата окончания не может быть раньше даты начала. Введи снова:",
            reply_markup=get_cancel_keyboard()
        )
        return

    await state.update_data(end_date=end_date)
    await state.set_state(AddMedicationStates.frequency)
    await message.answer(
        "Введи дозировку и частоту приема (например, 1 таблетка 2 раза в день):",
        reply_markup=get_cancel_keyboard()
    )


@router.message(AddMedicationStates.frequency)
async def add_medication_frequency(message: types.Message, state: FSMContext):
    await state.update_data(frequency=message.text.strip())
    await state.set_state(AddMedicationStates.note)
    await message.answer(
        "Введи примечание (особенности). Если не нужно — отправь дефис (-):",
        reply_markup=get_cancel_keyboard()
    )


@router.message(AddMedicationStates.note)
async def add_medication_note(message: types.Message, state: FSMContext):
    note_text = message.text.strip()
    if note_text == "-":
        note_text = None

    data = await state.get_data()
    session = get_session()
    try:
        medication = Medication(
            name=data["name"],
            start_date=data["start_date"],
            end_date=data["end_date"],
            frequency=data["frequency"],
            note=note_text,
            pet_id=data["pet_id"]
        )
        session.add(medication)
        session.commit()
    finally:
        session.close()

    await state.clear()
    await message.answer(
        "Лекарство сохранено.",
        reply_markup=get_medications_menu()
    )


@router.callback_query(F.data == "medication_history")
async def medication_history(callback: types.CallbackQuery):
    session = get_session()
    try:
        medications = (
            session.query(Medication)
            .join(Pet)
            .filter(Pet.owner_id == callback.from_user.id)
            .order_by(Medication.start_date.desc())
            .all()
        )
        if not medications:
            await callback.message.answer(
                "История лекарств пуста.",
                reply_markup=get_medications_menu()
            )
        else:
            text = "История лекарств:\n\n"
            for m in medications:
                note = f"\n{m.note}" if m.note else ""
                text += (
                    f"{m.pet.name} — {m.name}\n"
                    f"{m.start_date.strftime('%d.%m.%Y')} - {m.end_date.strftime('%d.%m.%Y')}\n"
                    f"{m.frequency}{note}\n\n"
                )
            await callback.message.answer(text, reply_markup=get_medications_menu())
    finally:
        session.close()
    await callback.answer()