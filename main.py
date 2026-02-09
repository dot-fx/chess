from board import Board

def print_board(board, moves=None, selected=None):
    moves = moves or []
    symbols = {0: '.', 1: 'P', 2: 'R', 3: 'N', 4: 'B', 5: 'Q', 6: 'K',
               -1: 'p', -2: 'r', -3: 'n', -4: 'b', -5: 'q', -6: 'k'}

    print("  0  1  2  3  4  5  6  7")
    for r, row in enumerate(board.board):
        print(r, end=" ")
        for c, val in enumerate(row):
            symbol = symbols.get(val, '?')
            if (r, c) == selected:
                print(f"[{symbol}]", end="")
            elif (r, c) in moves:
                print(f" {symbol}*", end="")  # Highlight move targets
            else:
                print(f" {symbol} ", end="")
        print()
    print()


def has_legal_moves(board, turn):
    for r in range(8):
        for c in range(8):
            piece = board.board[r][c]
            if piece != 0 and (piece > 0) == (turn > 0):
                if board.get_valid_moves(piece, (r, c)):
                    return True
    return False


if __name__ == '__main__':
    board = Board()

    while board.state:
        print_board(board)
        player_color = "White" if board.turn == 1 else "Black"

        if not has_legal_moves(board, board.turn):
            if board.is_in_check(board.turn):
                print(f"CHECKMATE! {player_color} loses.")
            else:
                print("STALEMATE! It's a draw.")
            board.state = False
            break

        if board.is_in_check(board.turn):
            print(f"⚠️  {player_color} is in CHECK! ⚠️")

        print(f'Turn of {player_color}')

        try:
            sr = int(input("start row: "))
            sc = int(input("start col: "))
        except ValueError:
            print("Invalid input")
            continue

        if not (0 <= sr < 8 and 0 <= sc < 8):
            print("Out of bounds")
            continue

        piece = board.board[sr][sc]
        if piece == 0 or piece * board.turn < 0:
            print("No piece there or not your piece\n")
            continue

        moves = board.get_valid_moves(piece, (sr, sc))

        if not moves:
            print("No legal moves for this piece (King is likely in danger).")
            continue

        print("\nPossible moves:\n")
        print_board(board, moves, (sr, sc))

        try:
            er = int(input("end row: "))
            ec = int(input("end col: "))
        except ValueError:
            print("Invalid input")
            continue

        # 3. MOVE
        if board.move_piece(moves, piece, (sr, sc), (er, ec)):
            board.turn *= -1
