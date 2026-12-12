from os import environ
from typing import Any

environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import pygame

from src.maze_gen import Maze
from src.pacman_player import Pacman
from src.ghosts_player import GhostsPlayer
from src.collectibles import Collectibles

# Arrow keys, WASD (QWERTY) and ZQSD (AZERTY).
KEY_DIRECTIONS = {
    pygame.K_UP: (0, -1),
    pygame.K_w: (0, -1),
    pygame.K_z: (0, -1),
    pygame.K_RIGHT: (1, 0),
    pygame.K_d: (1, 0),
    pygame.K_DOWN: (0, 1),
    pygame.K_s: (0, 1),
    pygame.K_LEFT: (-1, 0),
    pygame.K_a: (-1, 0),
    pygame.K_q: (-1, 0),
}

# Longest frame time used for movement, so a window drag or a lag spike
# can never make Pac-Man jump across the maze.
MAX_FRAME_MS = 50


class Game:
    def __init__(self, config: dict[str, Any]) -> None:
        self.config = config

        self.maze = Maze(config)

        self.maze_width = self.maze.maze_width
        self.maze_height = self.maze.maze_height
        self.tile_size = self.maze.tile_size

        self.window_width = self.maze_width * self.tile_size + 1
        self.window_height = self.maze_height * self.tile_size + 1

        pygame.init()

        self.screen = pygame.display.set_mode(
            (self.window_width, self.window_height)
        )

        pygame.display.set_caption("PacMan")

        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 48)

        self.state = "MAIN_MENU"
        self.score = 0

        self.pacman = Pacman(self.maze)
        self.ghosts_player = GhostsPlayer(self.maze)
        self.collectibles = Collectibles(self.maze, config)

    def generate_maze(self) -> None:
        self.maze.generate_maze()

        self.pacman.set_position()
        self.ghosts_player.set_positions()

        self.collectibles.generate(start=self.pacman.pos)

        # Pac-Man's starting cell starts empty.
        self.collectibles.collect_at(self.pacman.pos)

        self.set_score(0)

    def set_score(self, score: int) -> None:
        self.score = score
        pygame.display.set_caption(f"PacMan - Score: {self.score}")

    def draw_menu(self) -> None:
        self.screen.fill((0, 0, 0))

        title = self.font.render("PAC-MAN", True, (255, 220, 0))

        start_text = self.font.render(
            "Press Enter to start",
            True,
            (255, 255, 0),
        )

        quit_text = self.font.render(
            "Press ESC to quit",
            True,
            (180, 180, 180),
        )

        self.screen.blit(
            title,
            title.get_rect(
                center=(
                    self.window_width // 2,
                    self.window_height // 2 - 60,
                )
            ),
        )

        self.screen.blit(
            start_text,
            start_text.get_rect(
                center=(
                    self.window_width // 2,
                    self.window_height // 2,
                )
            ),
        )

        self.screen.blit(
            quit_text,
            quit_text.get_rect(
                center=(
                    self.window_width // 2,
                    self.window_height // 2 + 45,
                )
            ),
        )

    def handle_events(self) -> bool:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.KEYDOWN:
                if self.state == "MAIN_MENU":
                    if event.key == pygame.K_RETURN:
                        self.generate_maze()
                        self.state = "RUNNING"

                    elif event.key == pygame.K_ESCAPE:
                        return False

                elif self.state == "RUNNING":
                    if event.key == pygame.K_ESCAPE:
                        self.state = "MAIN_MENU"
                        pygame.display.set_caption("PacMan")

                    elif event.key in KEY_DIRECTIONS:
                        self.pacman.set_direction(KEY_DIRECTIONS[event.key])

        return True

    def eat(self) -> None:
        cell = self.pacman.cell

        if cell is None:
            return

        eaten = self.collectibles.collect_at(cell)

        if eaten == "pacgum":
            self.set_score(self.score + self.config["points_per_pacgum"])

        elif eaten == "super_pacgum":
            self.set_score(
                self.score + self.config["points_per_super_pacgum"]
            )

    def run(self) -> None:
        running = True

        while running:
            dt = min(self.clock.tick(60), MAX_FRAME_MS)

            running = self.handle_events()

            if not running:
                break

            if self.state == "MAIN_MENU":
                self.draw_menu()

            elif self.state == "RUNNING":
                self.pacman.update_movement(dt)
                self.eat()
                self.pacman.update_animation(dt)

                self.maze.draw_maze(self.screen)
                self.collectibles.draw(self.screen)
                self.ghosts_player.draw(self.screen)
                self.pacman.draw(self.screen)

            pygame.display.flip()

        pygame.quit()
