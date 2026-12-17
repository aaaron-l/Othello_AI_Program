class Game:

    def __init__(self):
        self.board = [[" " for _ in range(8)] for _ in range(8)] 
        self.board[3][3], self.board[4][4] = "W", "W"
        self.board[3][4], self.board[4][3] = "B", "B" 

        self.gameover = False
        self.currentPlayer = "black"
        self.DIRECTIONS = [
            (0, 1), (0, -1),
            (1, 0), (-1, 0),
            (-1, -1), (1, 1),
            (-1, 1) (1, -1)
        ]

    def get_legal_moves(self):
        moves = []
        for row in range(8):
            for col in range(8):
                if self.is_valid_move(row, col):
                    moves.append(check_valid_move(row, col))

        return moves

    