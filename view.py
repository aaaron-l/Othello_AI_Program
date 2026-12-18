import pygame
import asyncio


class View:

    def __init__(self):
        pygame.init()

        self.CELL_SIZE = 80
        self.BOARD_SIZE = self.CELL_SIZE * 8
        self.WIDTH = self.BOARD_SIZE
        self.HEIGHT = self.BOARD_SIZE + 60

        self.screen = pygame.display.set_mode(
            (self.WIDTH, self.HEIGHT)
        )

        pygame.display.set_caption("Othello")

        self.BLACK = (20, 20, 20)
        self.WHITE = (240, 240, 240)
        self.LIGHT_BROWN = (240, 217, 181)
        self.DARK_BROWN = (181, 136, 99)
        self.GRID = (80, 55, 35)
        self.YELLOW = (230, 210, 70)
        self.GREEN = (40, 130, 70)
        self.BLUE = (60, 110, 180)
        self.GRAY = (90, 90, 90)
        self.AI_HIGHLIGHT = (255, 80, 40)

        self.font = pygame.font.SysFont("Arial", 24)
        self.title_font = pygame.font.SysFont("Arial", 42, bold=True)
        self.small_font = pygame.font.SysFont("Arial", 18)

        self.BLACK_IMAGE = pygame.image.load(
            "assets/black.png"
        ).convert_alpha()

        self.WHITE_IMAGE = pygame.image.load(
            "assets/white.png"
        ).convert_alpha()

        image_size = (self.CELL_SIZE - 10, self.CELL_SIZE - 10)

        self.BLACK_IMAGE = pygame.transform.smoothscale(
            self.BLACK_IMAGE, image_size
        )

        self.WHITE_IMAGE = pygame.transform.smoothscale(
            self.WHITE_IMAGE, image_size
        )

        self.events = []
        self.ai_move = None

    def draw_text(self, text, font, color, center):
        surface = font.render(text, True, color)
        rect = surface.get_rect(center=center)
        self.screen.blit(surface, rect)

    def draw_button(self, text, rect, color=None):
        if color is None:
            color = self.BLUE

        pygame.draw.rect(self.screen, color, rect, border_radius=8)
        pygame.draw.rect(self.screen, self.WHITE, rect, 2, border_radius=8)

        self.draw_text(
            text,
            self.font,
            self.WHITE,
            rect.center
        )

    async def show_menu(self):
        depth = 5
        mode = "Human vs AI"
        human_color = "Black"

        modes = [
            "AI vs AI",
            "Human vs Human",
            "Human vs AI"
        ]

        depth_minus = pygame.Rect(180, 230, 60, 45)
        depth_plus = pygame.Rect(400, 230, 60, 45)

        mode_buttons = [
            pygame.Rect(120, 340, 400, 50),
            pygame.Rect(120, 405, 400, 50),
            pygame.Rect(120, 470, 400, 50)
        ]

        color_button = pygame.Rect(220, 545, 200, 45)
        start_button = pygame.Rect(200, 615, 240, 55)

        clock = pygame.time.Clock()

        while True:
            clock.tick(60)

            self.screen.fill(self.BLACK)

            self.draw_text(
                "OTHELLO",
                self.title_font,
                self.WHITE,
                (self.WIDTH // 2, 100)
            )

            self.draw_text(
                "Minimax Depth",
                self.font,
                self.WHITE,
                (self.WIDTH // 2, 190)
            )

            self.draw_button("-", depth_minus, self.GRAY)
            self.draw_button("+", depth_plus, self.GRAY)

            self.draw_text(
                str(depth),
                self.title_font,
                self.WHITE,
                (self.WIDTH // 2, 252)
            )

            self.draw_text(
                "Game Mode",
                self.font,
                self.WHITE,
                (self.WIDTH // 2, 310)
            )

            for i, button in enumerate(mode_buttons):
                color = self.GREEN if mode == modes[i] else self.GRAY
                self.draw_button(modes[i], button, color)

            if mode == "Human vs AI":
                self.draw_button(
                    f"Your Color: {human_color}",
                    color_button,
                    self.BLUE
                )

            self.draw_button(
                "START GAME",
                start_button,
                self.GREEN
            )

            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.quit()
                    raise SystemExit

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if depth_minus.collidepoint(event.pos):
                        depth = max(1, depth - 1)

                    elif depth_plus.collidepoint(event.pos):
                        depth = min(10, depth + 1)

                    for i, button in enumerate(mode_buttons):
                        if button.collidepoint(event.pos):
                            mode = modes[i]

                    if mode == "Human vs AI" and color_button.collidepoint(event.pos):
                        human_color = (
                            "White" if human_color == "Black" else "Black"
                        )

                    if start_button.collidepoint(event.pos):
                        return {
                            "depth": depth,
                            "mode": mode,
                            "human_color": human_color
                        }

            await asyncio.sleep(0)

    def get_events(self):
        self.events = pygame.event.get()
        return self.events

    def draw(self, game):
        self.screen.fill(self.BLACK)

        for row in range(8):
            for col in range(8):
                x = col * self.CELL_SIZE
                y = row * self.CELL_SIZE

                color = (
                    self.LIGHT_BROWN
                    if (row + col) % 2 == 0
                    else self.DARK_BROWN
                )

                rect = pygame.Rect(
                    x, y,
                    self.CELL_SIZE,
                    self.CELL_SIZE
                )

                pygame.draw.rect(self.screen, color, rect)
                pygame.draw.rect(self.screen, self.GRID, rect, 1)

                index = row * 8 + col
                piece = game.board[index]

                if piece is not None:
                    image = self.BLACK_IMAGE if piece else self.WHITE_IMAGE
                    image_rect = image.get_rect(center=rect.center)
                    self.screen.blit(image, image_rect)

        if self.ai_move is not None:
            row, col = divmod(self.ai_move, 8)

            rect = pygame.Rect(
                col * self.CELL_SIZE + 3,
                row * self.CELL_SIZE + 3,
                self.CELL_SIZE - 6,
                self.CELL_SIZE - 6
            )

            pygame.draw.rect(
                self.screen,
                self.AI_HIGHLIGHT,
                rect,
                5
            )

            center = (
                col * self.CELL_SIZE + self.CELL_SIZE // 2,
                row * self.CELL_SIZE + self.CELL_SIZE // 2
            )

            pygame.draw.circle(
                self.screen,
                self.AI_HIGHLIGHT,
                center,
                9
            )

        for index, flipped in game.get_legal_moves():
            row, col = divmod(index, 8)

            center = (
                col * self.CELL_SIZE + self.CELL_SIZE // 2,
                row * self.CELL_SIZE + self.CELL_SIZE // 2
            )

            pygame.draw.circle(
                self.screen,
                self.GREEN,
                center,
                5
            )

        color = "Black" if game.currentPlayer else "White"

        text = self.font.render(
            f"{color}'s Turn",
            True,
            self.WHITE
        )

        self.screen.blit(text, (10, self.BOARD_SIZE + 15))

        if self.ai_move is not None:
            row, col = divmod(self.ai_move, 8)
            notation = f"{chr(65 + col)}{8 - row}"

            move_text = self.small_font.render(
                f"AI move: {notation}",
                True,
                self.AI_HIGHLIGHT
            )

            self.screen.blit(
                move_text,
                (self.WIDTH - move_text.get_width() - 10,
                 self.BOARD_SIZE + 20)
            )

        pygame.display.flip()

    def get_player_move(self, moves):
        for event in self.events:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                x, y = event.pos

                if 0 <= x < self.BOARD_SIZE and 0 <= y < self.BOARD_SIZE:
                    row = y // self.CELL_SIZE
                    col = x // self.CELL_SIZE
                    index = row * 8 + col

                    for move in moves:
                        if move[0] == index:
                            return move

        return None

    def show_winner(self, winner):
        self.screen.fill(self.BLACK)

        self.draw_text(
            f"Winner: {winner}",
            self.title_font,
            self.WHITE,
            (self.WIDTH // 2, self.HEIGHT // 2 - 25)
        )

        self.draw_text(
            "Press R to return to menu",
            self.font,
            self.YELLOW,
            (self.WIDTH // 2, self.HEIGHT // 2 + 35)
        )

        pygame.display.flip()

    def quit(self):
        pygame.quit()
