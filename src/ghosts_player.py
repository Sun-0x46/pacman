
import pygame

from src.maze_gen import Maze


class GhostsPlayer:
    def __init__(self, maze: Maze) -> None:
        self.maze = maze

        self.ghost_size = int(self.maze.tile_size * 0.8)

        ghost_files = [
            "blueghost.png",
            "orangeghost.png",
            "pinkghost.png",
            "cyanghost.png",
            "redghost.png",
        ]

        self.ghost_images = {
            name.removesuffix(".png"): pygame.transform.scale(
                pygame.image.load(
                    f"assets/images/{name}"
                ).convert_alpha(),
                (self.ghost_size, self.ghost_size),
            )
            for name in ghost_files
        }

        self.ghosts: list[dict] = []

    def set_positions(self) -> None:
        corner_positions = [
            (2, 2),
            (self.maze.maze_width - 3, 2),
            (2, self.maze.maze_height - 3),
            (
                self.maze.maze_width - 3,
                self.maze.maze_height - 3,
            ),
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
            for position, ghost_type in zip(
                corner_positions,
                ghost_types,
            )
        ]

    def draw(self, screen: pygame.Surface) -> None:
        for ghost in self.ghosts:
            x, y = ghost["pos"]

            rect = ghost["image"].get_rect(
                center=(
                    x * self.maze.tile_size
                    + self.maze.tile_size // 2,
                    y * self.maze.tile_size
                    + self.maze.tile_size // 2,
                )
            )

            screen.blit(ghost["image"], rect)

