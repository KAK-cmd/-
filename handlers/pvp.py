# handlers/pvp.py
from aiogram import Router, types
from keyboards import get_back_menu
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton
import random

router = Router()

# Храним активные игры
games = {}

# Очередь для быстрой игры
waiting_players = []
search_messages = {}  # user_id -> message_id (для очистки сообщений)


def format_board(board: list) -> str:
    return f"{board[0]} {board[1]} {board[2]}\n{board[3]} {board[4]} {board[5]}\n{board[6]} {board[7]} {board[8]}"


def get_game_board(game, current_turn):
    builder = InlineKeyboardBuilder()
    for i in range(9):
        text = game["board"][i]
        if text != "⚪":
            builder.button(text=text, callback_data="ignore")
        else:
            builder.button(text=text, callback_data=f"pvp_move_{i}")
    builder.adjust(3, 3, 3)
    return builder.as_markup()


def get_game_over_menu():
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="Сыграть ещё ♻️", callback_data="quick_game")
    )
    builder.row(
        InlineKeyboardButton(text="В меню ◀️", callback_data="back_to_menu")
    )
    return builder.as_markup()


def get_pvp_menu():
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="⚡ Быстрая игра", callback_data="quick_game")
    )
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_menu")
    )
    return builder.as_markup()


@router.callback_query(lambda c: c.data == "pvp_menu")
async def show_pvp_menu(callback: types.CallbackQuery):
    await callback.message.edit_text(
        "👥 Выберите режим игры с другом:",
        reply_markup=get_pvp_menu()
    )
    await callback.answer()


@router.callback_query(lambda c: c.data == "quick_game")
async def quick_game(callback: types.CallbackQuery):
    user = callback.from_user
    user_id = user.id

    # Проверяем, не в активной ли игре пользователь
    in_active_game = False
    for game in games.values():
        # Игнорируем завершенные игры
        if game["winner"] is not None:
            continue
            
        if user_id in [game["player1"]["id"], game["player2"]["id"] if game["player2"] else None]:
            in_active_game = True
            break
    
    if in_active_game:
        await callback.answer("Вы уже в активной игре", show_alert=True)
        return

    # Если пользователь уже в очереди
    if user_id in waiting_players:
        await callback.answer("Вы уже в очереди", show_alert=True)
        return

    waiting_players.append(user_id)
    search_messages[user_id] = callback.message.message_id

    count = len(waiting_players)
    text = f"⚡ Быстрая игра\n\nСейчас в очереди: {count} игрок"
    if count == 1:
        pass
    elif 2 <= count <= 4:
        text += "а"
    else:
        text += "ов"

    await callback.message.edit_text(
        text,
        reply_markup=get_back_menu()
    )
    await callback.answer()

    await try_match_players(callback.bot, user_id)


async def try_match_players(bot, user_id):
    if len(waiting_players) >= 2:
        player1_id = waiting_players.pop(0)
        player2_id = waiting_players.pop(0)
        
        # Очищаем сообщения поиска
        for uid in [player1_id, player2_id]:
            if uid in search_messages:
                try:
                    await bot.edit_message_text(
                        chat_id=uid,
                        message_id=search_messages[uid],
                        text="⚡ Соперник найден! Начинаем игру...",
                        reply_markup=None
                    )
                except:
                    pass
                del search_messages[uid]

        # Генерация кода
        code = f"{random.randint(0, 999):03d}"
        while code in games:
            code = f"{random.randint(0, 999):03d}"

        games[code] = {
            "player1": {"id": player1_id, "name": "Игрок 1"},
            "player2": {"id": player2_id, "name": "Игрок 2"},
            "board": ["⚪"] * 9,
            "current_turn": player1_id,
            "winner": None
        }

        # Получаем имена
        try:
            chat1 = await bot.get_chat(player1_id)
            games[code]["player1"]["name"] = chat1.first_name
        except:
            pass

        try:
            chat2 = await bot.get_chat(player2_id)
            games[code]["player2"]["name"] = chat2.first_name
        except:
            pass

        # Формируем поле
        turn_text = f"Ходит: {games[code]['player1']['name']}"

        # Отправляем игрокам
        try:
            msg1 = await bot.send_message(
                player1_id,
                turn_text,
                reply_markup=get_game_board(games[code], games[code]["current_turn"])
            )
            games[code]["msg_id_p1"] = msg1.message_id
        except Exception as e:
            print(f"❌ Ошибка отправки игроку 1: {e}")

        try:
            msg2 = await bot.send_message(
                player2_id,
                turn_text,
                reply_markup=get_game_board(games[code], games[code]["current_turn"])
            )
            games[code]["msg_id_p2"] = msg2.message_id
        except Exception as e:
            print(f"❌ Ошибка отправки игроку 2: {e}")


@router.callback_query(lambda c: c.data.startswith("pvp_move_"))
async def make_pvp_move(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    cell = int(callback.data.split("_")[2])

    # Найдём игру
    game = None
    code = None
    for c, g in games.items():
        # Игнорируем завершенные игры
        if g["winner"] is not None:
            continue
            
        if user_id in [g["player1"]["id"], g["player2"]["id"] if g["player2"] else None]:
            game = g
            code = c
            break

    if not game:
        await callback.answer("Игра не найдена", show_alert=True)
        return

    if game["board"][cell] != "⚪":
        await callback.answer("Клетка занята", show_alert=True)
        return

    if game["current_turn"] != user_id:
        current_name = game["player1"]["name"] if game["current_turn"] == game["player1"]["id"] else game["player2"]["name"]
        await callback.answer(f"Сейчас ходит: {current_name}", show_alert=True)
        return

    # Делаем ход
    symbol = "🔴" if user_id == game["player1"]["id"] else "🔵"
    game["board"][cell] = symbol

    # Проверка победы
    winner = check_winner(game["board"])
    if winner:
        game["winner"] = winner
        winner_name = game["player1"]["name"] if winner == "🔴" else game["player2"]["name"]
        text = f"🎉 Победил {winner_name}! ({winner})"
        reply_markup = get_game_over_menu()
    elif "⚪" not in game["board"]:
        game["winner"] = "draw"
        text = "🤝 Ничья!"
        reply_markup = get_game_over_menu()
    else:
        game["current_turn"] = game["player2"]["id"] if game["current_turn"] == game["player1"]["id"] else game["player1"]["id"]
        current_name = game["player1"]["name"] if game["current_turn"] == game["player1"]["id"] else game["player2"]["name"]
        text = f"Ходит: {current_name}"
        reply_markup = get_game_board(game, game["current_turn"])

    # Обновляем поле у обоих
    try:
        await callback.bot.edit_message_text(
            chat_id=game["player1"]["id"],
            message_id=game["msg_id_p1"],
            text=text,
            reply_markup=reply_markup
        )
    except Exception as e:
        print(f"Ошибка обновления для P1: {e}")

    try:
        await callback.bot.edit_message_text(
            chat_id=game["player2"]["id"],
            message_id=game["msg_id_p2"],
            text=text,
            reply_markup=reply_markup
        )
    except Exception as e:
        print(f"Ошибка обновления для P2: {e}")

    await callback.answer()


def check_winner(board):
    lines = [
        [0,1,2], [3,4,5], [6,7,8],
        [0,3,6], [1,4,7], [2,5,8],
        [0,4,8], [2,4,6]
    ]
    for line in lines:
        a, b, c = line
        if board[a] == board[b] == board[c] != "⚪":
            return board[a]
    return None