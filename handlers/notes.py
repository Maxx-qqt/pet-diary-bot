from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database.db import get_session
from database.models import Pet, Note
from keyboards.menu import get_notes_menu, get_cancel_keyboard, get_main_menu, get_pets_choice_keyboard

router = Router()


class AddNoteStates(StatesGroup):
    pet = State()
    text = State()


@router.callback_query(F.data == "notes")
async def notes_menu(callback: types.CallbackQuery):
    await callback.message.answer(
        "Раздел Дневник. Выбери действие:",
        reply_markup=get_notes_menu()
    )
    await callback.answer()


@router.callback_query(F.data == "add_note")
async def add_note_start(callback: types.CallbackQuery, state: FSMContext):
    session = get_session()
    try:
        pets = session.query(Pet).filter(Pet.owner_id == callback.from_user.id).all()
        if not pets:
            await callback.message.answer(
                "Сначала добавь питомца, потом можно будет вести заметки.",
                reply_markup=get_main_menu()
            )
            await callback.answer()
            return
        await state.set_state(AddNoteStates.pet)
        await callback.message.answer(
            "Выбери питомца:",
            reply_markup=get_pets_choice_keyboard(pets, prefix="choose_pet_note")
        )
    finally:
        session.close()
    await callback.answer()


@router.callback_query(F.data.startswith("choose_pet_note_"))
async def add_note_pet(callback: types.CallbackQuery, state: FSMContext):
    pet_id = int(callback.data.split("_")[-1])
    await state.update_data(pet_id=pet_id)
    await state.set_state(AddNoteStates.text)
    await callback.message.answer(
        "Напиши текст заметки:",
        reply_markup=get_cancel_keyboard()
    )
    await callback.answer()


@router.message(AddNoteStates.text)
async def add_note_text(message: types.Message, state: FSMContext):
    data = await state.get_data()
    session = get_session()
    try:
        note = Note(
            text=message.text,
            pet_id=data["pet_id"]
        )
        session.add(note)
        session.commit()
    finally:
        session.close()

    await state.clear()
    await message.answer(
        "Заметка сохранена.",
        reply_markup=get_notes_menu()
    )


@router.callback_query(F.data == "note_history")
async def note_history(callback: types.CallbackQuery):
    session = get_session()
    try:
        notes = (
            session.query(Note)
            .join(Pet)
            .filter(Pet.owner_id == callback.from_user.id)
            .order_by(Note.creation_date.desc())
            .all()
        )
        if not notes:
            await callback.message.answer(
                "История заметок пуста.",
                reply_markup=get_notes_menu()
            )
        else:
            text = "История заметок:\n\n"
            for n in notes:
                text += f"{n.creation_date.strftime('%d.%m.%Y')} — {n.pet.name}: {n.text}\n\n"
            await callback.message.answer(text, reply_markup=get_notes_menu())
    finally:
        session.close()
    await callback.answer()