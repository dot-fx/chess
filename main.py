from board import Board

def print_board(board, moves=None, selected=None):
    moves = moves or []

    for r, row in enumerate(board.board):
        for c, val in enumerate(row):
            if (r, c) == selected:
                print(" P", end=" ")
            elif (r, c) in moves:
                print(" *", end=" ")
            else:
                print(f"{val:2}", end=" ")
        print()
    print()


if __name__ == '__main__':
    board = Board()

    while board.state: # Until someone wins
        print_board(board)

        print(f'Turn of P{board.turn}')
        sr = int(input("start row: "))
        sc = int(input("start col: "))

        piece = board.board[sr][sc]
        if piece == 0 or piece * board.turn < 0:
            print("No piece there\n")
            continue

        moves = board.possible_moves(piece, (sr, sc))

        print("\nPossible moves:\n")
        print_board(board, moves, (sr, sc))

        er = int(input("end row: "))
        ec = int(input("end col: "))

        if board.move_piece(moves, piece, (sr, sc), (er, ec)):
            board.turn *= -1
