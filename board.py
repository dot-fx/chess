PAWN = 1
ROOK = 2
KNIGHT = 3
BISHOP = 4
QUEEN = 5
KING = 6
EMPTY = 0

class Board:
    board = None
    turn = 1
    state = False # in-game

    def __init__(self):
        self.board = [
            [-ROOK, -KNIGHT, -BISHOP, -QUEEN, -KING, -BISHOP, -KNIGHT, -ROOK],
            [-PAWN, -PAWN, -PAWN, -PAWN, -PAWN, -PAWN, -PAWN, -PAWN],
            [EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY],
            [PAWN, PAWN, PAWN, PAWN, PAWN, PAWN, PAWN, PAWN],
            [ROOK, KNIGHT, BISHOP, QUEEN, KING, BISHOP, KNIGHT, ROOK],
        ]

    def get_sliding_moves(self, directions, piece, row, col, possible_moves):
        for dr, dc in directions:
            r, c = row, col

            while True:
                r += dr
                c += dc

                # bounds check FIRST (prevents wrapping)
                if not (0 <= r < 8 and 0 <= c < 8):
                    break

                target = self.board[r][c]

                if target == EMPTY:
                    possible_moves.append((r, c))
                elif target * piece < 0:  # enemy
                    possible_moves.append((r, c))
                    break
                else:  # friendly
                    break

    def get_jump_moves(self, directions, piece, row, col, possible_moves):
        for dr, dc in directions:
            r, c = row, col
            r += dr
            c += dc

            # prevent wrapping
            if not (0 <= r < 8 and 0 <= c < 8):
                continue

            target = self.board[r][c]

            if target == EMPTY or target * piece < 0:
                possible_moves.append((r, c))

    def move_piece(self, possible_moves: list, piece: int, start_pos: list, end_pos: list) -> bool:
        if end_pos not in possible_moves:
            print("Illegal move!")
            return False

        if self.board[end_pos[0]][end_pos[1]] * piece < 0:
            print(f'{piece} takes {self.board[end_pos[0]][end_pos[1]]}')

        sr, sc = start_pos
        er, ec = end_pos

        self.board[sr][sc] = EMPTY
        self.board[er][ec] = piece

        # promotion (auto-queen for now)
        if abs(piece) == PAWN and (er == 0 or er == 7):
            self.board[er][ec] = (1 if piece > 0 else -1) * QUEEN

        return True

    def possible_moves(self, piece: int, position: list) -> list:
        possible_moves: list[tuple[int, int]] = []
        row, col = position

        match abs(piece):
            case 1:  # PAWN
                # TODO: en passant
                direction = 1 if piece > 0 else -1
                start_row = 1 if piece > 0 else 6

                # forward 1
                new_row = row + direction
                if 0 <= new_row < 8 and self.board[new_row][col] == EMPTY:
                    possible_moves.append((new_row, col))

                    # forward 2
                    if row == start_row:
                        new_row2 = row + 2 * direction
                        if self.board[new_row2][col] == EMPTY:
                            possible_moves.append((new_row2, col))

                # captures
                for dc in (-1, 1):
                    new_col = col + dc
                    new_row = row + direction

                    if 0 <= new_row < 8 and 0 <= new_col < 8:
                        target = self.board[new_row][new_col]
                        if target != EMPTY and target * piece < 0:
                            possible_moves.append((new_row, new_col))

            case 2:  # ROOK
                # TODO: castling

                directions = (
                    (1, 0),  # down
                    (-1, 0),  # up
                    (0, 1),  # right
                    (0, -1),  # left
                )

                self.get_sliding_moves(directions, piece, row, col, possible_moves)

            case 3:  # KNIGHT
                directions = (
                    (2, 1),
                    (2, -1),
                    (-2, 1),
                    (-2, -1),
                    (1, -2),
                    (-1, -2),
                    (-1, 2),
                    (1, 2),
                )

                self.get_jump_moves(directions, piece, row, col, possible_moves)

            case 4:  # BISHOP
                directions = (
                    (1, 1),  # down-right
                    (1, -1),  # down-left
                    (-1, 1),  # up-right
                    (-1, -1),  # up-left
                )

                self.get_sliding_moves(directions, piece, row, col, possible_moves)

            case 5:  # QUEEN
                directions = (
                    (0, 1),
                    (0, -1),
                    (1, 0),
                    (-1, 0),
                    (-1, -1),
                    (1, 1),
                    (1, -1),
                    (-1, 1),
                )

                self.get_sliding_moves(directions, piece, row, col, possible_moves)
            case 6:  # KING
                # TODO: castling
                # TODO: ilegal moves, check preventing

                directions = (
                    (0, 1),
                    (0, -1),
                    (1, 0),
                    (-1, 0),
                    (-1, -1),
                    (1, 1),
                    (1, -1),
                    (-1, 1),
                )

                self.get_jump_moves(directions, piece, row, col, possible_moves)

            case _:
                print('Unknown piece')

        return possible_moves
