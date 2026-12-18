from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def get_main_menu():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Мои питомцы", callback_data="my_pets")],
            [InlineKeyboardButton(text="Добавить питомца", callback_data="add_pet")],
            [InlineKeyboardButton(text="Прививки", callback_data="vaccinations"),
            InlineKeyboardButton(text="Лекарства", callback_data="medications")],
            [InlineKeyboardButton(text="Дневник", callback_data="notes")],
            [InlineKeyboardButton(text="Помощь", callback_data="help")]
        ]
    )
    return keyboard


def get_vaccinations_menu():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Добавить прививку", callback_data="add_vaccination")],
            [InlineKeyboardButton(text="История прививок", callback_data="vaccination_history")],
            [InlineKeyboardButton(text="Ближайшие и просроченные", callback_data="upcoming_vaccinations")],
            [InlineKeyboardButton(text="Назад в меню", callback_data="main_menu")]
        ]
    )
    return keyboard


def get_medications_menu():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Добавить лекарство", callback_data="add_medication")],
            [InlineKeyboardButton(text="История лекарств", callback_data="medication_history")],
            [InlineKeyboardButton(text="Назад в меню", callback_data="main_menu")]
        ]
    )
    return keyboard


def get_notes_menu():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Добавить заметку", callback_data="add_note")],
            [InlineKeyboardButton(text="История заметок", callback_data="note_history")],
            [InlineKeyboardButton(text="Назад в меню", callback_data="main_menu")]
        ]
    )
    return keyboard


def get_cancel_keyboard():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Отмена", callback_data="cancel")]
        ]
    )
    return keyboard


def get_pets_choice_keyboard(pets, prefix="choose_pet"):
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(
                text=f"{pet.name} ({pet.pet_type})",
                callback_data=f"{prefix}_{pet.id}"
            )]
            for pet in pets
        ] + [[InlineKeyboardButton(text="Назад", callback_data="main_menu")]]
    )
    return keyboard


def get_back_to_menu_keyboard():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Назад в меню", callback_data="main_menu")]
        ]
    )
    return keyboard