import random

from board import PAWN, KNIGHT, BISHOP, ROOK, QUEEN, KING

VALUES = {
    PAWN: 1,
    KNIGHT: 3,
    BISHOP: 3,
    ROOK: 5,
    QUEEN: 9,
    KING: 0
}

class ChessAI:
    def get_move(self, board, algorithm):
        if algorithm == "IA Aleatoria":
            return self.random_move(board)
        if algorithm == "IA Greedy":
            return self.greedy_move(board)
        if algorithm == "IA 2ply":
            return self.get_move_2ply(board)
        if algorithm == "IA Minimax":
            return self.get_move_minimax(board, depth=3)

        return None

    def evaluate(self, board):
        score = 0

        for r in range(8):
            for c in range(8):
                piece = board.board[r][c]
                if piece == 0:
                    continue

                value = VALUES[abs(piece)]

                if piece < 0:  # black
                    score += value
                else:  # white
                    score -= value

        return score

    def random_move(self, board):
        negras = board.get_pieces(-1)

        all_moves = []

        for piece, pos in negras:
            valid_moves = board.get_valid_moves(piece, pos)

            for move in valid_moves:
                all_moves.append((piece, pos, move))

        if not all_moves:
            return None

        return random.choice(all_moves)

    def greedy_move(self, board):
        negras = board.get_pieces(-1)

        best_score = float("-inf")
        best_move = None

        for piece, pos in negras:
            valid_moves = board.get_valid_moves(piece, pos)

            for move in valid_moves:
                board.move_piece(valid_moves, piece, pos, move)

                score = self.evaluate(board)

                board.undo_move()

                if score > best_score:
                    best_score = score
                    best_move = (piece, pos, move)

        return best_move

    def get_move_2ply(self, board):
        color = -1
        best_score = float("-inf")
        best_move = None

        my_pieces = board.get_pieces(color)

        for piece, start in my_pieces:
            moves = board.get_valid_moves(piece, start)

            for end in moves:
                board.move_piece(moves, piece, start, end)
                worst_score = self.evaluate(board)
                enemy_pieces = board.get_pieces(-color)

                for e_piece, e_start in enemy_pieces:
                    e_moves = board.get_valid_moves(e_piece, e_start)

                    for e_end in e_moves:
                        board.move_piece(e_moves, e_piece, e_start, e_end)

                        score = self.evaluate(board)

                        worst_score = min(worst_score, score)

                        board.undo_move()

                board.undo_move()

                if worst_score > best_score:
                    best_score = worst_score
                    best_move = (piece, start, end)

        return best_move

    def get_move_minimax(self, board, depth=3):
        best_score = float("-inf")
        best_move = None
        alpha = float("-inf")
        beta = float("inf")

        my_pieces = board.get_pieces(-1)  # black pieces

        for piece, start in my_pieces:
            moves = board.get_valid_moves(piece, start)

            for end in moves:
                board.move_piece(moves, piece, start, end)
                score = self._minimax(board, depth - 1, alpha, beta, maximizing=False)

                board.undo_move()

                if score > best_score:
                    best_score = score
                    best_move = (piece, start, end)

                alpha = max(alpha, best_score)

        return best_move

    def _minimax(self, board, depth, alpha, beta, maximizing):
        if depth == 0:
            return self.evaluate(board)

        color = -1 if maximizing else 1
        pieces = board.get_pieces(color)

        has_moves = any(
            board.get_valid_moves(piece, start)
            for piece, start in pieces
        )

        if not has_moves:
            if board.is_in_check(color):
                return float("-inf") + depth if maximizing else float("inf") - depth
            else:
                return 0

        if maximizing:
            best = float("-inf")
            for piece, start in pieces:
                moves = board.get_valid_moves(piece, start)
                for end in moves:
                    board.move_piece(moves, piece, start, end)
                    score = self._minimax(board, depth - 1, alpha, beta, maximizing=False)
                    board.undo_move()

                    best = max(best, score)
                    alpha = max(alpha, best)
                    if beta <= alpha:
                        break
                if beta <= alpha:
                    break
            return best

        else:
            best = float("inf")
            for piece, start in pieces:
                moves = board.get_valid_moves(piece, start)
                for end in moves:
                    board.move_piece(moves, piece, start, end)
                    score = self._minimax(board, depth - 1, alpha, beta, maximizing=True)
                    board.undo_move()

                    best = min(best, score)
                    beta = min(beta, best)
                    if beta <= alpha:
                        break
                if beta <= alpha:
                    break
            return best
