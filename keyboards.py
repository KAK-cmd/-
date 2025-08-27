# keyboards.py
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

# Клавиатура с одной кнопкой: "Назад"
def get_back_menu():
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="Назад ◀️", callback_data="back_to_menu")
    )
    return builder.as_markup()


# Главное меню
def get_main_menu():
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="Играть с ботом 🤖", callback_data="play_bot")
    )
    builder.row(
        InlineKeyboardButton(text="Играть с другом 👥", callback_data="pvp_menu")  # ✅ только маленькие буквы
    )
    builder.row(
        InlineKeyboardButton(text="Помощь / Справка ❓", callback_data="help")
    )
    return builder.as_markup()

# Меню выбора сложности
def get_difficulty_menu():
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="Легкий 🎯", callback_data="difficulty_easy"),
    )
    builder.row(
        InlineKeyboardButton(text="Сложный 🔥", callback_data="difficulty_hard"),
    )
    builder.row(
        InlineKeyboardButton(text="Назад ◀️", callback_data="back_to_menu")
    )
    return builder.as_markup()

# Меню выбора режима pvp
def get_pvp_menu():
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="🔍 Найти по коду", callback_data="find_by_code")
    )
    builder.row(
        InlineKeyboardButton(text="⚡ Быстрая игра", callback_data="quick_game")
    )
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_menu")
    )
    return builder.as_markup()

# Игровое поле 3x3
def get_game_board(game):
    builder = InlineKeyboardBuilder()
    for i in range(9):
        builder.button(
            text=game.board[i],
            callback_data=f"move_{i}"
        )
    builder.adjust(3, 3, 3)
    return builder.as_markup()

# Кнопка "Сыграть ещё"
def get_retry_menu():
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="Сыграть ещё? ♻️", callback_data="play_bot")
    )
    builder.row(
        InlineKeyboardButton(text="В меню ◀️", callback_data="back_to_menu")
    )
    return builder.as_markup()

