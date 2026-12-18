class Game:
    def __init__(self):
        self.board = [None] * 64
        self.board[27], self.board[36] = True, True
        self.board[28], self.board[35] = False, False

        self.gameover = False
        self.currentPlayer = True
        self.DIRECTIONS = (
            -9, -8, -7,
            -1,      1,
             7,  8,  9
        )

        self.pieces = 4
        self.passed = 0

    def get_legal_moves(self, player=None):
        if player is None:
            player = self.currentPlayer

        moves = []

        for index in range(64):
            flipped = self.get_flipped(index, player)

            if flipped:
                moves.append((index, flipped))

        return moves


    def get_flipped(self, index, player=None):
        if player is None:
            player = self.currentPlayer

        if self.board[index] is not None:
            return []

        opponent = not player
        flipped = []

        for i in self.DIRECTIONS:
            current = index + i
            prev_col = index % 8
            direction_flipped = []

            while 0 <= current < 64:
                c = current % 8

                if abs(c - prev_col) > 1:
                    break

                if self.board[current] is opponent:
                    direction_flipped.append(current)
                elif self.board[current] is player:
                    if direction_flipped:
                        flipped.extend(direction_flipped)
                    break
                else:
                    break

                prev_col = c
                current += i

        return flipped

    def make_move(self, move):
        index, flipped = move
        player = self.currentPlayer
        previous_passed = self.passed

        self.board[index] = self.currentPlayer

        for i in flipped:
            self.board[i] = self.currentPlayer

        self.pieces += 1
        self.currentPlayer = not self.currentPlayer
        self.passed = 0

        return index, flipped, player, previous_passed
    
    def undo_move(self, move):
        index, flipped, player, previous_passed = move

        self.board[index] = None

        for i in flipped:
            self.board[i] = not player

        self.pieces -= 1
        self.currentPlayer = player
        self.passed = previous_passed

    def check_winner(self):
        numBlack, numWhite = 0, 0

        for x in self.board:
            if x is True:
                numBlack += 1
            elif x is False:
                numWhite += 1

        if numBlack == numWhite:
            return "Draw"
        elif numBlack > numWhite:
            return "Black"
        else:
            return "White"