# /// script
# dependencies = [
#     "pygame-ce",
# ]
# ///

import asyncio
from game import Game
from agents import Agents
from controller import Controller
from view import View


async def main():
    view = View()

    while True:
        settings = await view.show_menu()

        depth = settings["depth"]
        mode = settings["mode"]
        human_color = settings["human_color"]

        black = None
        white = None

        if mode == "AI vs AI":
            black = Agents(type=1, color="Black")
            white = Agents(type=2, color="White")

        elif mode == "Human vs AI":
            if human_color == "Black":
                white = Agents(type=2, color="White")
            else:
                black = Agents(type=2, color="Black")

        for player in (black, white):
            if player is not None:
                player.depth = depth

        game = Game()

        controller = Controller(game, view, black, white)

        result = await controller.run()

        if result == "quit":
            break

    view.quit()


asyncio.run(main())