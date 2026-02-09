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

    # game state
    en_passant_target = None

    b_king_moved = False
    lb_rook_moved = False
    rb_rook_moved = False

    w_king_moved = False
    lw_rook_moved = False
    rw_rook_moved = False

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

    def _apply_move(self, piece, sr, sc, er, ec):
        self.board[sr][sc] = EMPTY
        self.board[er][ec] = piece

    def _handle_castling(self, piece, sr, sc, er, ec):
        if abs(piece) != KING or abs(ec - sc) != 2:
            return

        row = er
        if ec > sc:
            self.board[row][5] = self.board[row][7]
            self.board[row][7] = EMPTY
        else:
            self.board[row][3] = self.board[row][0]
            self.board[row][0] = EMPTY

    def _handle_en_passant(self, piece, sr, sc, er, ec):
        old_ep = self.en_passant_target
        self.en_passant_target = None

        if abs(piece) == PAWN and old_ep == (er, ec):
            direction = 1 if piece > 0 else -1
            self.board[er - direction][ec] = EMPTY

        if abs(piece) == PAWN and abs(er - sr) == 2:
            self.en_passant_target = ((sr + er) // 2, sc)

    def _handle_promotion(self, piece, er, ec):
        if abs(piece) == PAWN and (er == 0 or er == 7):
            self.board[er][ec] = (1 if piece > 0 else -1) * QUEEN

    def _update_castling_flags(self, piece, sr, sc, captured, er, ec):
        if piece == KING:
            self.w_king_moved = True
        elif piece == -KING:
            self.b_king_moved = True

        if piece == ROOK:
            if (sr, sc) == (0, 0):
                self.lw_rook_moved = True
            elif (sr, sc) == (0, 7):
                self.rw_rook_moved = True
        elif piece == -ROOK:
            if (sr, sc) == (7, 0):
                self.lb_rook_moved = True
            elif (sr, sc) == (7, 7):
                self.rb_rook_moved = True

        if captured == ROOK:
            if (er, ec) == (0, 0):
                self.lw_rook_moved = True
            elif (er, ec) == (0, 7):
                self.rw_rook_moved = True

        elif captured == -ROOK:
            if (er, ec) == (7, 0):
                self.lb_rook_moved = True
            elif (er, ec) == (7, 7):
                self.rb_rook_moved = True

    def move_piece(self, possible_moves: list, piece: int, start_pos: list, end_pos: list) -> bool:
        if end_pos not in possible_moves:
            return False

        sr, sc = start_pos
        er, ec = end_pos

        captured = self.board[er][ec]

        self._update_castling_flags(piece, sr, sc, captured, er, ec)
        self._apply_move(piece, sr, sc, er, ec)
        self._handle_castling(piece, sr, sc, er, ec)
        self._handle_en_passant(piece, sr, sc, er, ec)
        self._handle_promotion(piece, er, ec)

        return True

    def is_square_attacked(self, row, col, by_white: bool) -> bool:
        for r in range(8):
            for c in range(8):
                piece = self.board[r][c]
                if piece == EMPTY:
                    continue

                if (piece > 0) != by_white:
                    continue

                moves = self.possible_moves(piece, (r, c))
                if (row, col) in moves:
                    return True

        return False

    def possible_moves(self, piece: int, position: list) -> list:
        possible_moves: list[tuple[int, int]] = []
        row, col = position

        match abs(piece):
            case 1:  # PAWN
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
                        # en passant capture
                        elif self.en_passant_target == (new_row, new_col):
                            possible_moves.append((new_row, new_col))

            case 2:  # ROOK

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
                directions = (
                    (0, 1), (0, -1),
                    (1, 0), (-1, 0),
                    (1, 1), (1, -1),
                    (-1, 1), (-1, -1),
                )

                # normal 1-square king moves
                self.get_jump_moves(directions, piece, row, col, possible_moves)

                is_white = piece > 0
                enemy_is_white = not is_white

                # CASTLING
                if is_white and not self.w_king_moved:

                    # kingside (e1 -> g1)
                    if (
                            not self.rw_rook_moved and
                            self.board[row][5] == EMPTY and
                            self.board[row][6] == EMPTY and
                            not self.is_square_attacked(row, 4, enemy_is_white) and
                            not self.is_square_attacked(row, 5, enemy_is_white) and
                            not self.is_square_attacked(row, 6, enemy_is_white)
                    ):
                        possible_moves.append((row, 6))

                    # queenside (e1 -> c1)
                    if (
                            not self.lw_rook_moved and
                            self.board[row][1] == EMPTY and
                            self.board[row][2] == EMPTY and
                            self.board[row][3] == EMPTY and
                            not self.is_square_attacked(row, 4, enemy_is_white) and
                            not self.is_square_attacked(row, 3, enemy_is_white) and
                            not self.is_square_attacked(row, 2, enemy_is_white)
                    ):
                        possible_moves.append((row, 2))


                elif not is_white and not self.b_king_moved:

                    # kingside (e8 -> g8)
                    if (
                            not self.rb_rook_moved and
                            self.board[row][5] == EMPTY and
                            self.board[row][6] == EMPTY and
                            not self.is_square_attacked(row, 4, enemy_is_white) and
                            not self.is_square_attacked(row, 5, enemy_is_white) and
                            not self.is_square_attacked(row, 6, enemy_is_white)
                    ):
                        possible_moves.append((row, 6))

                    # queenside (e8 -> c8)
                    if (
                            not self.lb_rook_moved and
                            self.board[row][1] == EMPTY and
                            self.board[row][2] == EMPTY and
                            self.board[row][3] == EMPTY and
                            not self.is_square_attacked(row, 4, enemy_is_white) and
                            not self.is_square_attacked(row, 3, enemy_is_white) and
                            not self.is_square_attacked(row, 2, enemy_is_white)
                    ):
                        possible_moves.append((row, 2))

                legal_moves = []
                for r, c in possible_moves:
                    if not self.is_square_attacked(r, c, enemy_is_white):
                        legal_moves.append((r, c))

                possible_moves[:] = legal_moves

            case _:
                print('Unknown piece')

        return possible_moves
