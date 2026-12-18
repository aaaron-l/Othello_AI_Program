import pygame
import asyncio


class Controller:

    MOVE_DELAY = 900

    def __init__(self, game, view, black=None, white=None):
        self.game = game
        self.view = view

        self.players = {
            True: black,
            False: white
        }

        self.running = True
        self.pending_move = None
        self.move_at = 0

        self.view.ai_move = None

    def queue_move(self, move, is_ai=False):
        if move not in self.game.get_legal_moves():
            raise ValueError(f"Attempted to queue an illegal move: {move}")

        self.pending_move = move
        self.move_at = pygame.time.get_ticks() + self.MOVE_DELAY

        if is_ai:
            self.view.ai_move = move[0]

    def handle_turn(self):
        moves = self.game.get_legal_moves()

        if not moves:
            self.game.passed += 1

            if self.game.passed >= 2:
                self.end_game()
                return

            self.game.currentPlayer = not self.game.currentPlayer
            return

        player = self.players[self.game.currentPlayer]

        if player is None:
            move = self.view.get_player_move(moves)

            if move is not None:
                self.queue_move(move)

        elif player.type == 1:
            move = player.random(self.game)

            if move is not None:
                self.queue_move(move, is_ai=True)

        elif player.type == 2:
            move = player.get_best_move(self.game)

            if move is not None:
                self.queue_move(move, is_ai=True)

        else:
            raise ValueError("Invalid agent type")

    def apply_pending_move(self):
        if self.pending_move is None:
            return

        if pygame.time.get_ticks() < self.move_at:
            return

        current_moves = self.game.get_legal_moves()

        if self.pending_move not in current_moves:
            self.pending_move = None
            self.view.ai_move = None
            raise ValueError("The queued move is no longer legal.")

        self.game.make_move(self.pending_move)

        self.pending_move = None
        self.view.ai_move = None

    def end_game(self):
        winner = self.game.check_winner()
        self.game.gameover = True
        self.view.show_winner(winner)

    async def run(self):
        clock = pygame.time.Clock()

        while self.running:
            clock.tick(60)

            events = self.view.get_events()

            for event in events:
                if event.type == pygame.QUIT:
                    self.running = False

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        self.pending_move = None
                        self.view.ai_move = None
                        return "menu"

            if not self.running:
                return "quit"

            if self.game.gameover:
                self.view.show_winner(self.game.check_winner())
            else:
                self.view.draw(self.game)

                if self.pending_move is not None:
                    self.apply_pending_move()
                else:
                    self.handle_turn()

            await asyncio.sleep(0)

        return "quit"
