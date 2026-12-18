import time
from random import shuffle

class Agents:

    def __init__(self, type=1, color="Black", depth=10, time_limit=120):
        self.type = type
        self.COLOR = color
        self.MAXIMIZING = color == "Black"
        self.depth = depth
        self.time_limit = time_limit
        self.deadline = 0

    def random(self, game):
        moves = game.get_legal_moves()
        shuffle(moves)
        return moves[0] if moves else None

    def get_weights(self, game):
        if game.pieces <= 39:
            phase = "Early"
        elif game.pieces <= 49:
            phase = "Mid"
        else:
            phase = "Late"

        return self.WEIGHTS[phase]

    def order_moves(self, moves, game):
        weights = self.get_weights(game)[0]
        corners = {0, 7, 56, 63}

        return sorted(
            moves,
            key=lambda move: (
                move[0] in corners,
                weights[move[0]]
            ),
            reverse=True
        )

    def order_root_moves(self, moves, game):
        weights = self.get_weights(game)[0]
        corners = {0, 7, 56, 63}

        scored_moves = []

        for move in moves:
            undo = game.make_move(move)

            try:
                opponent_moves = len(game.get_legal_moves())
            finally:
                game.undo_move(undo)

            move_score = weights[move[0]]

            if move[0] in corners:
                move_score += 10000

            move_score -= opponent_moves * 20

            scored_moves.append((move_score, move))

        scored_moves.sort(
            key=lambda item: item[0],
            reverse=True
        )

        return [move for move_score, move in scored_moves]

    def get_best_move(self, game, maxDepth=None):
        if maxDepth is None:
            maxDepth = self.depth

        moves = game.get_legal_moves()

        if not moves:
            return None

        self.deadline = time.perf_counter() + self.time_limit

        best_move = moves[0]
        best_score = float("-inf")
        alpha = float("-inf")
        beta = float("inf")

        try:
            moves = self.order_root_moves(moves, game)

            for move in moves:
                undo = game.make_move(move)

                try:
                    score = self.minimax(
                        game,
                        maximizing=False,
                        depth=1,
                        maxDepth=maxDepth,
                        alpha=alpha,
                        beta=beta
                    )
                finally:
                    game.undo_move(undo)

                if score > best_score:
                    best_score = score
                    best_move = move

                alpha = max(alpha, best_score)

        except TimeoutError:
            return best_move

        return best_move

    def minimax(
        self,
        game,
        maximizing=True,
        depth=0,
        maxDepth=10,
        alpha=float("-inf"),
        beta=float("inf")
    ):
        if time.perf_counter() >= self.deadline:
            raise TimeoutError

        moves = game.get_legal_moves()

        if not moves:
            if game.passed == 1:
                winner = game.check_winner()

                if winner == "Draw":
                    return 0

                return (
                    10000 - depth
                    if winner == self.COLOR
                    else depth - 10000
                )

            previous_player = game.currentPlayer
            previous_passed = game.passed

            game.currentPlayer = not game.currentPlayer
            game.passed += 1

            try:
                return self.minimax(
                    game,
                    not maximizing,
                    depth,
                    maxDepth,
                    alpha,
                    beta
                )
            finally:
                game.currentPlayer = previous_player
                game.passed = previous_passed

        if depth >= maxDepth:
            return self.eval(game)

        moves = self.order_moves(moves, game)

        if maximizing:
            best = float("-inf")

            for move in moves:
                undo = game.make_move(move)

                try:
                    score = self.minimax(
                        game,
                        False,
                        depth + 1,
                        maxDepth,
                        alpha,
                        beta
                    )
                finally:
                    game.undo_move(undo)

                best = max(best, score)
                alpha = max(alpha, best)

                if alpha >= beta:
                    break

            return best

        else:
            best = float("inf")

            for move in moves:
                undo = game.make_move(move)

                try:
                    score = self.minimax(
                        game,
                        True,
                        depth + 1,
                        maxDepth,
                        alpha,
                        beta
                    )
                finally:
                    game.undo_move(undo)

                best = min(best, score)
                beta = min(beta, best)

                if alpha >= beta:
                    break

            return best

    WEIGHTS = {
        "Early": (
            [
                100, -25, 15, 10, 10, 15, -25, 100,
                -25, -50, -5, -5, -5, -5, -50, -25,
                15, -5, 1, 1, 1, 1, -5, 15,
                10, -5, 1, 1, 1, 1, -5, 10,
                10, -5, 1, 1, 1, 1, -5, 10,
                15, -5, 1, 1, 1, 1, -5, 15,
                -25, -50, -5, -5, -5, -5, -50, -25,
                100, -25, 15, 10, 10, 15, -25, 100
            ],
            3,
            1,
            2.71828
        ),

        "Mid": (
            [
                100, -30, 15, 10, 10, 15, -30, 100,
                -30, -50, -5, -5, -5, -5, -50, -30,
                15, -5, 3, 2, 2, 3, -5, 15,
                10, -5, 2, 1, 1, 2, -5, 10,
                10, -5, 2, 1, 1, 2, -5, 10,
                15, -5, 3, 2, 2, 3, -5, 15,
                -30, -50, -5, -5, -5, -5, -50, -30,
                100, -30, 15, 10, 10, 15, -30, 100
            ],
            2,
            5,
            1.5
        ),

        "Late": (
            [
                100, -20, 10, 10, 10, 10, -20, 100,
                -20, -30, 0, 0, 0, 0, -30, -20,
                10, 1, 5, 5, 5, 5, 1, 10,
                10, 1, 5, 5, 5, 5, 1, 10,
                10, 1, 5, 5, 5, 5, 1, 10,
                10, 1, 5, 5, 5, 5, 1, 10,
                -20, -30, 1, 1, 1, 1, -30, -20,
                100, -20, 10, 10, 10, 10, -20, 100
            ],
            1,
            15,
            1
        )
    }

    def eval(self, game):
        score = 0

        weight, position, piece, mobility = self.get_weights(game)

        for i in range(64):
            if game.board[i] is self.MAXIMIZING:
                score += weight[i] * position + piece

            elif game.board[i] is not None:
                score -= weight[i] * position + piece

        return score + mobility * (
            len(game.get_legal_moves(self.MAXIMIZING))
            - len(game.get_legal_moves(not self.MAXIMIZING))
        )
