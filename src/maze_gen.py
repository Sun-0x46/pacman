from typing import Any

import pygame
from mazegenerator import MazeGenerator

# (dx, dy, wall bit on this cell, wall bit on the neighbour facing back)
# Wall bits: 1 = north, 2 = east, 4 = south, 8 = west
NEIGHBOURS = (
    (0, -1, 1, 4),
    (1, 0, 2, 8),
    (0, 1, 4, 1),
    (-1, 0, 8, 2),
)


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
        """Cells that make up the 42 logo.

        The maze generator draws the 42 with fully closed cells (all four
        walls set), which no cell of the real maze ever has. Reading the
        logo from the generated maze means it always matches what is drawn,
        whatever the maze size.
        """
        if self.maze is None:
            return set()

        return {
            (x, y)
            for y, row in enumerate(self.maze)
            for x, cell in enumerate(row)
            if cell & 15 == 15
        }

    def reachable_cells(
        self,
        start: tuple[int, int],
    ) -> set[tuple[int, int]]:
        """Every cell that can be walked to from `start`."""
        if self.maze is None:
            return set()

        seen = {start}
        stack = [start]

        while stack:
            x, y = stack.pop()
            cell = self.maze[y][x]

            for dx, dy, wall, opposite in NEIGHBOURS:
                nx = x + dx
                ny = y + dy

                if (nx, ny) in seen:
                    continue

                if not (
                    0 <= nx < self.maze_width
                    and 0 <= ny < self.maze_height
                ):
                    continue

                if cell & wall or self.maze[ny][nx] & opposite:
                    continue

                seen.add((nx, ny))
                stack.append((nx, ny))

        return seen
