import pygame

from mazegenerator import MazeGenerator
from typing import Any


class maze:
    def __init__(
            self, 
            config: dict[str, Any],
            screen: tuple[int, int, int]
    ) -> None:
        level = config["levels"][0]

        self.maze_width = config["width"]
        self.maze_height = config["height"]
        self.seed = config["seed"]

        self.tile_size = 40
        self.screen = screen 


    def generate_maze(self) -> None:
        generator = MazeGenerator(
            size=(self.maze_height, self.maze_height),
            seed=self.seed,
                )

        self.maze = generator.maze
        self.set_character_positions()





    #args that it takes: 
    #   self.screen
    #   self.maze
    def draw_maze(self) -> None:
        self.screen.fill((0, 0, 0))

        if self.maze is None:
            return

        wall_color = (40, 100, 255)

        for y, row in enumerate(self.maze):
            for x, cell in enumerate(row):
                left = x * self.tile_size
                top = y * self.tile_size
                right = left + self.tile_size
                bottom = top + self.tile_size

                # Wall bits: 1 = north, 2 = east, 4 = south, 8 = west
                if cell & 1:
                    pygame.draw.line(
                        self.screen,
                        wall_color,
                        (left, top),
                        (right, top),
                        2,
                    )

                if cell & 2:
                    pygame.draw.line(
                        self.screen,
                        wall_color,
                        (right, top),
                        (right, bottom),
                        2,
                    )

                if cell & 4:
                    pygame.draw.line(
                        self.screen,
                        wall_color,
                        (left, bottom),
                        (right, bottom),
                        2,
                    )

                if cell & 8:
                    pygame.draw.line(
                        self.screen,
                        wall_color,
                        (left, top),
                        (left, bottom),
                        2,
                    )


    # ------>       set the characters in the maze
    # find the logo to avoid placing the player inside the logo
    def get_logo_cells(self) -> set[tuple[int, int]]:
        logo = [
            "10010 11111",
            "10010 00001",
            "10010 00001",
            "11111 11111",
            "00010 10000",
            "00010 10000",
            "00010 11111",
        ]

        logo_width = len(logo[0])
        logo_height = len(logo)

        start_x = (self.maze_width - logo_width) // 2
        start_y = (self.maze_height - logo_height) // 2

        return {
            (start_x + x, start_y + y)
            for y, row in enumerate(logo)
            for x, pixel in enumerate(row)
            if pixel == "1"
        }


    
    # ghosts_pacman_player
    # set the position of players: pacman and ghosts 
    def set_character_positions(self) -> None:
        logo_cells = self.get_logo_cells()

        center_x = self.maze_width // 2
        center_y = self.maze_height // 2

        candidates = [
            (center_x, center_y),
            (center_x, center_y + 1),
            (center_x, center_y - 1),
            (center_x + 1, center_y),
            (center_x - 1, center_y),
        ]

        self.pacman_pos = next(
            (
                (x, y)
                for x, y in candidates
                if 0 <= x < self.maze_width
                and 0 <= y < self.maze_height
                and (x, y) not in logo_cells
            ),
            None,
        )

        if self.pacman_pos is None:
            raise ValueError(
                "Could not find a starting cell outside the 42 logo."
            )

        # Ghost positions, one cell inward from the corners
        corner_positions = [
            (2, 2),  # top-left
            (self.maze_width - 3, 2),  # top-right
            (2, self.maze_height - 3),  # bottom-left
            (self.maze_width - 3, self.maze_height - 3),  # bottom-right
        ]

        ghost_types = [
            "redghost",
            "pinkghost",
            "blueghost",
            "orangeghost",
        ]

        self.ghosts = [
            {
                "pos": position,
                "image": self.ghost_images[ghost_type],
            }
            for position, ghost_type in zip(corner_positions, ghost_types)
        ]




