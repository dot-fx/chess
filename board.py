import copy

PAWN = 1
ROOK = 2
KNIGHT = 3
BISHOP = 4
QUEEN = 5
KING = 6
EMPTY = 0

# TODO: Other rules where game en in draw or lose
class Board:

    def __init__(self):
        self.turn = 1
        self.state = True  # True = Playing, False = Game Over

        # game state
        self.en_passant_target = None
        self.b_king_moved = False
        self.lb_rook_moved = False
        self.rb_rook_moved = False
        self.w_king_moved = False
        self.lw_rook_moved = False
        self.rw_rook_moved = False

        self.halfmove_clock = 0

        self.history = []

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

    def get_pieces(self, color_sign):
        pieces = []
        for r in range(8):
            for c in range(8):
                piece = self.board[r][c]
                if piece * color_sign > 0:
                    pieces.append((piece, (r, c)))
        return pieces

    def draw_conditions(self):
        black_pieces = [p for p, pos in self.get_pieces(-1)]
        white_pieces = [p for p, pos in self.get_pieces(1)]

        # King vs King
        if black_pieces == [-KING] and white_pieces == [KING]:
            self.state = False
            return

        # King + Knight or King + Bishop vs King (either side)
        if (set(black_pieces) in [{-KING, -BISHOP}, {-KING, -KNIGHT}] and white_pieces == [KING]) \
                or (set(white_pieces) in [{KING, BISHOP}, {KING, KNIGHT}] and black_pieces == [-KING]):
            self.state = False
            return

        # King + Bishop vs King + Bishop
        if set(black_pieces) == {-KING, -BISHOP} and set(white_pieces) == {KING, BISHOP}:
            self.state = False
            return

        if self.halfmove_clock >= 100: # Fifty-fifty move rule
            self.state = False
            return

    def _record_move(self, start_pos, end_pos, piece, captured):
        move_record = {
            'start': start_pos,
            'end': end_pos,
            'piece_moved': piece,
            'captured': captured,
            'prev_en_passant': self.en_passant_target,
            'prev_castling': {
                'w_king': self.w_king_moved,
                'b_king': self.b_king_moved,
                'lw_rook': self.lw_rook_moved,
                'rw_rook': self.rw_rook_moved,
                'lb_rook': self.lb_rook_moved,
                'rb_rook': self.rb_rook_moved,
            }
        }
        self.history.append(move_record)

    def undo_move(self):
        if not self.history:
            return

        record = self.history.pop()

        sr, sc = record['start']
        er, ec = record['end']
        piece = record['piece_moved']
        captured = record['captured']

        self.board[sr][sc] = piece
        self.board[er][ec] = captured

        self.en_passant_target = record['prev_en_passant']

        flags = record['prev_castling']
        self.w_king_moved = flags['w_king']
        self.b_king_moved = flags['b_king']
        self.lw_rook_moved = flags['lw_rook']
        self.rw_rook_moved = flags['rw_rook']
        self.lb_rook_moved = flags['lb_rook']
        self.rb_rook_moved = flags['rb_rook']

        # Castling
        if abs(piece) == 6 and abs(ec - sc) == 2:
            row = sr
            if ec > sc:  # Kingside
                self.board[row][7] = self.board[row][5]
                self.board[row][5] = 0
            else:  # Queenside
                self.board[row][0] = self.board[row][3]
                self.board[row][3] = 0

        # en passant capture
        if abs(piece) == 1 and captured == 0 and sc != ec:
            direction = -1 if piece > 0 else 1
            captured_pawn = -1 if piece > 0 else 1  # Enemy pawn
            self.board[er - direction][ec] = captured_pawn
            self.board[er][ec] = 0

        self.turn *= -1

    def get_sliding_moves(self, directions, piece, row, col, possible_moves):
        for dr, dc in directions:
            r, c = row, col
            while True:
                r += dr
                c += dc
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
        if ec > sc:  # Kingside
            self.board[row][5] = self.board[row][7]
            self.board[row][7] = EMPTY
        else:  # Queenside
            self.board[row][3] = self.board[row][0]
            self.board[row][0] = EMPTY

    def _handle_en_passant(self, piece, sr, sc, er, ec):
        old_ep = self.en_passant_target
        self.en_passant_target = None

        # Perform capture
        if abs(piece) == PAWN and old_ep == (er, ec):
            direction = -1 if piece > 0 else 1
            self.board[er - direction][ec] = EMPTY

        # Set new target
        if abs(piece) == PAWN and abs(er - sr) == 2:
            self.en_passant_target = ((sr + er) // 2, sc)

    def _handle_promotion(self, piece, er, ec, promotion):
        if abs(piece) == PAWN and (er == 0 or er == 7):
            promo_type = abs(promotion) if promotion is not None else QUEEN
            self.board[er][ec] = (1 if piece > 0 else -1) * promo_type

    def _update_castling_flags(self, piece, sr, sc, captured, er, ec):
        # Flags logic
        if piece == KING:
            self.w_king_moved = True
        elif piece == -KING:
            self.b_king_moved = True

        # Rook moves
        if piece == ROOK:
            if (sr, sc) == (7, 0):
                self.lw_rook_moved = True
            elif (sr, sc) == (7, 7):
                self.rw_rook_moved = True
        elif piece == -ROOK:
            if (sr, sc) == (0, 0):
                self.lb_rook_moved = True
            elif (sr, sc) == (0, 7):
                self.rb_rook_moved = True

        if captured == ROOK:
            if (er, ec) == (7, 0):
                self.lw_rook_moved = True
            elif (er, ec) == (7, 7):
                self.rw_rook_moved = True
        elif captured == -ROOK:
            if (er, ec) == (0, 0):
                self.lb_rook_moved = True
            elif (er, ec) == (0, 7):
                self.rb_rook_moved = True

    def move_piece(self, possible_moves, piece: int, start_pos, end_pos: list, promotion = None) -> bool:
        if end_pos not in possible_moves:
            return False

        sr, sc = start_pos
        er, ec = end_pos
        captured = self.board[er][ec]

        self._record_move(start_pos, end_pos, piece, captured)

        self._update_castling_flags(piece, sr, sc, captured, er, ec)
        self._apply_move(piece, sr, sc, er, ec)
        self._handle_castling(piece, sr, sc, er, ec)
        self._handle_en_passant(piece, sr, sc, er, ec)
        self._handle_promotion(piece, er, ec, promotion)
        self.turn *= -1

        if piece == PAWN or captured != EMPTY:
            self.halfmove_clock = 0
        else:
            self.halfmove_clock += 1
        return True

    def find_king(self, color_sign):
        target = KING * (1 if color_sign > 0 else -1)
        for r in range(8):
            for c in range(8):
                if self.board[r][c] == target:
                    return (r, c)
        return None

    def is_in_check(self, color_sign):
        king_pos = self.find_king(color_sign)
        if not king_pos: return False
        return self.is_square_attacked(king_pos[0], king_pos[1], by_white=(color_sign < 0))

    def is_square_attacked(self, row, col, by_white: bool) -> bool:
        for r in range(8):
            for c in range(8):
                piece = self.board[r][c]
                if piece == EMPTY:
                    continue
                if (piece > 0) != by_white:
                    continue

                p = abs(piece)

                # Pawn
                if p == PAWN:
                    direction = -1 if piece > 0 else 1
                    for dc in (-1, 1):
                        if (r + direction, c + dc) == (row, col):
                            return True
                    continue

                # King
                if p == KING:
                    if abs(r - row) <= 1 and abs(c - col) <= 1:
                        return True
                    continue

                moves = self.possible_moves(piece, (r, c))
                if (row, col) in moves:
                    return True

        return False

    def get_valid_moves(self, piece: int, position: tuple) -> list:
        pseudo_moves = self.possible_moves(piece, position)
        valid_moves = []

        color = 1 if piece > 0 else -1

        for move in pseudo_moves:
            temp_board = copy.deepcopy(self)
            temp_board.move_piece(pseudo_moves, piece, position, move)

            if not temp_board.is_in_check(color):
                valid_moves.append(move)

        return valid_moves

    def possible_moves(self, piece: int, position) -> list:
        possible_moves: list[tuple[int, int]] = []
        row, col = position

        match abs(piece):
            case 1:  # PAWN
                direction = -1 if piece > 0 else 1
                start_row = 6 if piece > 0 else 1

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
                        elif self.en_passant_target == (new_row, new_col):
                            possible_moves.append((new_row, new_col))

            case 2:  # ROOK
                self.get_sliding_moves(((1, 0), (-1, 0), (0, 1), (0, -1)), piece, row, col, possible_moves)

            case 3:  # KNIGHT
                directions = ((2, 1), (2, -1), (-2, 1), (-2, -1), (1, -2), (-1, -2), (-1, 2), (1, 2))
                self.get_jump_moves(directions, piece, row, col, possible_moves)

            case 4:  # BISHOP
                self.get_sliding_moves(((1, 1), (1, -1), (-1, 1), (-1, -1)), piece, row, col, possible_moves)

            case 5:  # QUEEN
                directions = ((0, 1), (0, -1), (1, 0), (-1, 0), (-1, -1), (1, 1), (1, -1), (-1, 1))
                self.get_sliding_moves(directions, piece, row, col, possible_moves)

            case 6:  # KING
                directions = ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1))
                self.get_jump_moves(directions, piece, row, col, possible_moves)

                # CASTLING (Safety checks are here because you can't castle THROUGH check)
                is_white = piece > 0
                enemy_is_white = not is_white

                if is_white and not self.w_king_moved:
                    # Kingside
                    if (not self.rw_rook_moved and self.board[row][5] == EMPTY and self.board[row][6] == EMPTY and
                            not self.is_square_attacked(row, 4, enemy_is_white) and  # Start
                            not self.is_square_attacked(row, 5, enemy_is_white) and  # Path
                            not self.is_square_attacked(row, 6, enemy_is_white)):  # End
                        possible_moves.append((row, 6))
                    # Queenside
                    if (not self.lw_rook_moved and self.board[row][1] == EMPTY and self.board[row][2] == EMPTY and
                            self.board[row][3] == EMPTY and
                            not self.is_square_attacked(row, 4, enemy_is_white) and
                            not self.is_square_attacked(row, 3, enemy_is_white) and
                            not self.is_square_attacked(row, 2, enemy_is_white)):
                        possible_moves.append((row, 2))

                elif not is_white and not self.b_king_moved:
                    # Kingside
                    if (not self.rb_rook_moved and self.board[row][5] == EMPTY and self.board[row][6] == EMPTY and
                            not self.is_square_attacked(row, 4, enemy_is_white) and
                            not self.is_square_attacked(row, 5, enemy_is_white) and
                            not self.is_square_attacked(row, 6, enemy_is_white)):
                        possible_moves.append((row, 6))
                    # Queenside
                    if (not self.lb_rook_moved and self.board[row][1] == EMPTY and self.board[row][2] == EMPTY and
                            self.board[row][3] == EMPTY and
                            not self.is_square_attacked(row, 4, enemy_is_white) and
                            not self.is_square_attacked(row, 3, enemy_is_white) and
                            not self.is_square_attacked(row, 2, enemy_is_white)):
                        possible_moves.append((row, 2))

        return possible_moves
