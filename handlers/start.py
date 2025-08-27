# handlers/start.py
from aiogram import Router, types
from aiogram.filters import Command
from keyboards import get_main_menu, get_back_menu  # ✅ Добавлен импорт!

router = Router()

@router.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        f"Добро пожаловать в игру Крестики-Нолики! 🎮\n"
        f"Выберите режим игры:",
        reply_markup=get_main_menu()
    )

@router.callback_query(lambda c: c.data == "back_to_menu")
async def back_to_menu(callback: types.CallbackQuery):
    await callback.message.edit_text(
        "Выберите режим игры:",
        reply_markup=get_main_menu()
    )

@router.callback_query(lambda c: c.data == "help")
async def show_help(callback: types.CallbackQuery):
    help_text = (
        "ℹ️ <b>Помощь и справка</b>\n\n"
        "🎮 <b>Как играть:</b>\n"
        "• Вы играете за 🔴 (крестики)\n"
        "• Бот или второй игрок — за 🔵 (нолики)\n"
        "• Ходите по очереди, нажимая на пустые клетки (⚪)\n"
        "• Побеждает тот, кто первым собрал 3 в ряд: по горизонтали, вертикали или диагонали\n"
        "• Если все клетки заняты — ничья\n\n"
        "🔧 <b>Управление:</b>\n"
        "• /start — главное меню\n"
        "• Кнопки под сообщениями — для выбора режима и ходов\n\n"
        "📬 <b>Поддержка:</b>\n"
        "Если есть вопросы или предложения — пишите: @KoptelovKirill"
    )
    await callback.message.edit_text(
        help_text,
        reply_markup=get_back_menu(),  # ✅ Теперь работает
        parse_mode="HTML"
    )
    await callback.answer()