# models.py
from typing import List, Optional

class TicTacToe:
    def __init__(self, difficulty="easy"):
    	self.board: List[str] = ["⚪"] * 9  # 3x3 поле
    	self.current_player = "🔴"  # Игрок всегда ходит первым
    	self.bot_symbol = "🔵"
    	self.player_symbol = "🔴"
    	self.game_over = False
    	self.winner = None  # None, "player", "bot", "draw"
    	self.difficulty = difficulty  # "easy" или "hard"

    def make_move(self, index: int, symbol: str) -> bool:
        if self.board[index] == "⚪" and not self.game_over:
            self.board[index] = symbol
            return True
        return False

    def check_winner(self) -> Optional[str]:
        lines = [
            [0,1,2], [3,4,5], [6,7,8],  # горизонтали
            [0,3,6], [1,4,7], [2,5,8],  # вертикали
            [0,4,8], [2,4,6]           # диагонали
        ]
        for line in lines:
            a, b, c = line
            if self.board[a] == self.board[b] == self.board[c] != "⚪":
                if self.board[a] == self.player_symbol:
                    return "player"
                else:
                    return "bot"
        if "⚪" not in self.board:
            return "draw"
        return None

    def bot_move(self):
        """Делает ход в зависимости от уровня сложности"""
        if self.difficulty == "hard":
            self.bot_move_hard()
        else:
            import random
            available = [i for i, cell in enumerate(self.board) if cell == "⚪"]
            if available:
                move = random.choice(available)
                self.board[move] = self.bot_symbol

    def is_game_over(self) -> bool:
        result = self.check_winner()
        if result:
            self.game_over = True
            self.winner = result
            return True
        return False

    def bot_move_hard(self):
        """Сложный режим: минимакс"""
        move = self.find_best_move()
        if move is not None:
            self.board[move] = self.bot_symbol

    def find_best_move(self):
        """Находит оптимальный ход с помощью минимакса"""
        best_score = -float('inf')
        best_move = None
        for i in range(9):
            if self.board[i] == "⚪":
                self.board[i] = self.bot_symbol
                score = self.minimax(0, False)
                self.board[i] = "⚪"
                if score > best_score:
                    best_score = score
                    best_move = i
        return best_move if best_move is not None else self.random_move()

    def minimax(self, depth, is_maximizing):
        """Рекурсивный алгоритм минимакса"""
        winner = self.check_winner()
        if winner == "bot":
            return 10 - depth
        elif winner == "player":
            return depth - 10
        elif "⚪" not in self.board:
            return 0

        if is_maximizing:
            best_score = -float('inf')
            for i in range(9):
                if self.board[i] == "⚪":
                    self.board[i] = self.bot_symbol
                    score = self.minimax(depth + 1, False)
                    self.board[i] = "⚪"
                    best_score = max(score, best_score)
            return best_score
        else:
            best_score = float('inf')
            for i in range(9):
                if self.board[i] == "⚪":
                    self.board[i] = self.player_symbol
                    score = self.minimax(depth + 1, True)
                    self.board[i] = "⚪"
                    best_score = min(score, best_score)
            return best_score

    def random_move(self):
        """Резервный случайный ход"""
        import random
        available = [i for i, cell in enumerate(self.board) if cell == "⚪"]
        return random.choice(available) if available else None
