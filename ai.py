import random

class ChessAI:
    def get_move(self, board, algorithm):
        if algorithm == "IA Aleatoria":
            return self.random_move(board)

        return None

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
