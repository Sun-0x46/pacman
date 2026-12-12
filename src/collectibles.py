import math

import pygame

from src.maze_gen import Maze


class Collectibles:
    def __init__(self, maze: Maze, config: dict) -> None:
        self.maze = maze

        self.pacgums: set[tuple[int, int]] = set()
        self.super_pacgums: set[tuple[int, int]] = set()

        self.color = (255, 255, 255)
        self.radius = 3

        self.super_color = (255, 184, 174)
        self.super_radius = 8

    def generate(
        self,
        start: tuple[int, int] | None = None,
    ) -> None:
        """Fill every cell with a Pac-Gum, except the 42 logo.

        If `start` is given, only cells Pac-Man can actually walk to from
        there get a Pac-Gum. The four corners get a super Pac-Gum instead
        of a normal one.
        """
        if self.maze.maze is None:
            raise ValueError("Generate the maze before placing Pac-Gums.")

        width = self.maze.maze_width
        height = self.maze.maze_height

        logo = self.maze.get_logo_cells()

        self.pacgums = {
            (x, y)
            for y in range(height)
            for x in range(width)
            if (x, y) not in logo
        }

        if start is not None:
            self.pacgums &= self.maze.reachable_cells(start)

        corners = {
            (0, 0),
            (width - 1, 0),
            (0, height - 1),
            (width - 1, height - 1),
        }

        self.super_pacgums = corners & self.pacgums
        self.pacgums -= self.super_pacgums

    def draw(self, screen: pygame.Surface) -> None:
        tile_size = self.maze.tile_size

        for x, y in self.pacgums:
            center = (
                x * tile_size + tile_size // 2,
                y * tile_size + tile_size // 2,
            )

            pygame.draw.circle(
                screen,
                self.color,
                center,
                self.radius,
            )

        # Super Pac-Gums pulse so they stand out.
        pulse = math.sin(pygame.time.get_ticks() / 150.0)
        super_radius = round(self.super_radius + 2 * pulse)

        for x, y in self.super_pacgums:
            center = (
                x * tile_size + tile_size // 2,
                y * tile_size + tile_size // 2,
            )

            pygame.draw.circle(
                screen,
                self.super_color,
                center,
                super_radius,
            )

    def collect_at(self, position: tuple[int, int]) -> str | None:
        """Remove the gum at `position`.

        Returns "pacgum", "super_pacgum", or None if nothing was there.
        """
        if position in self.pacgums:
            self.pacgums.remove(position)
            return "pacgum"

        if position in self.super_pacgums:
            self.super_pacgums.remove(position)
            return "super_pacgum"

        return None
