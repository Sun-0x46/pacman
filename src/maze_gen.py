
from typing import Any

import pygame
from mazegenerator import MazeGenerator


class Maze:
    def __init__(self, config: dict[str, Any]) -> None:
        level = config["levels"][0]

        self.maze_width: int = level["width"]
        self.maze_height: int = level["height"]
        self.tile_size: int = 40

        self.seed = config.get("seed")
        self.maze: list[list[int]] | None = None

    def generate_maze(self) -> None:
        generator = MazeGenerator(
            size=(self.maze_width, self.maze_height),
            seed=self.seed,
        )

        self.maze = generator.maze

    def draw_maze(self, screen: pygame.Surface) -> None:
        screen.fill((0, 0, 0))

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
                        screen,
                        wall_color,
                        (left, top),
                        (right, top),
                        2,
                    )

                if cell & 2:
                    pygame.draw.line(
                        screen,
                        wall_color,
                        (right, top),
                        (right, bottom),
                        2,
                    )

                if cell & 4:
                    pygame.draw.line(
                        screen,
                        wall_color,
                        (left, bottom),
                        (right, bottom),
                        2,
                    )

                if cell & 8:
                    pygame.draw.line(
                        screen,
                        wall_color,
                        (left, top),
                        (left, bottom),
                        2,
                    )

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

