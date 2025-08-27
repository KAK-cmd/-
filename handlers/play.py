# handlers/play.py
from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.exceptions import TelegramBadRequest

from keyboards import get_difficulty_menu, get_game_board, get_retry_menu
from models import TicTacToe

router = Router()

# FSM для хранения состояния игры
class GameStates(StatesGroup):
    waiting_for_move = State()

# Хранение активных игр (в памяти)
active_games = {}  # user_id -> TicTacToe()

@router.callback_query(F.data == "play_bot")
async def play_bot(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "Выберите уровень сложности:",
        reply_markup=get_difficulty_menu()
    )

@router.callback_query(F.data.startswith("difficulty_"))
async def start_game(callback: types.CallbackQuery, state: FSMContext):
    user = callback.from_user

    # Определяем уровень сложности
    if callback.data == "difficulty_hard":
        game = TicTacToe(difficulty="hard")
    else:
        game = TicTacToe(difficulty="easy")

    active_games[callback.from_user.id] = game

    await state.set_state(GameStates.waiting_for_move)
    await send_game_state(callback.message, user.first_name, game)
    await callback.answer()

async def send_game_state(message: types.Message, player_name: str, game: TicTacToe):
    current_turn = "🔴" if not game.game_over and game.current_player == "🔴" else "🔵"
    header = f"Ходит игрок: {player_name}\nХод: {current_turn}"

    if game.game_over:
        if game.winner == "player":
            result = "🎉 Поздравляю! Вы выиграли! (🔴)"
        elif game.winner == "bot":
            result = "😢 Бот выиграл! (🔵)"
        else:
            result = "🤝 Ничья!"

        text = f"Игра окончена!\n{result}"
        try:
            await message.edit_text(
                text,
                reply_markup=get_retry_menu()
            )
        except TelegramBadRequest as e:
            if "message is not modified" not in str(e):
                raise
        return

    try:
        if message.text != header:
            await message.edit_text(
                header,
                reply_markup=get_game_board(game)
            )
        else:
            await message.edit_reply_markup(
                reply_markup=get_game_board(game)
            )
    except TelegramBadRequest as e:
        if "message is not modified" not in str(e):
            raise

@router.callback_query(F.data.startswith("move_"))
async def handle_move(callback: types.CallbackQuery, state: FSMContext):
    if callback.from_user.id not in active_games:
        await callback.answer("Игра не начата. Начните сначала.", show_alert=True)
        return

    game = active_games[callback.from_user.id]
    if game.game_over:
        await callback.answer()
        return

    index = int(callback.data.split("_")[1])

    # Ход игрока
    if game.make_move(index, game.player_symbol):
        await callback.answer()

        # Проверка после хода игрока
        winner = game.check_winner()
        if winner:
            game.game_over = True
            game.winner = winner
            await send_game_state(callback.message, callback.from_user.first_name, game)
            return

        # Ход бота (легкий)
        game.bot_move()

        # Проверка после хода бота
        winner = game.check_winner()
        if winner:
            game.game_over = True
            game.winner = winner

        await send_game_state(callback.message, callback.from_user.first_name, game)
    else:
        await callback.answer("Недопустимый ход!", show_alert=True)