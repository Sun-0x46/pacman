from os import environ
from typing import Any

environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import pygame

from src.maze_gen import Maze
from src.pacman_player import Pacman
from src.ghosts_player import GhostsPlayer
from src.collectibles import Collectibles
from src.highscores import load_highscores
from src.menu import Menu

# Game states.
MAIN_MENU = "MAIN_MENU"
HIGH_SCORES = "HIGH_SCORES"
RUNNING = "RUNNING"
PAUSED = "PAUSED"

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

# Keys that leave the high scores screen.
BACK_KEYS = {
    pygame.K_ESCAPE,
    pygame.K_BACKSPACE,
    pygame.K_RETURN,
    pygame.K_KP_ENTER,
    pygame.K_SPACE,
}

TITLE_COLOR = (255, 220, 0)
TEXT_COLOR = (255, 255, 255)
HINT_COLOR = (150, 150, 150)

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

        self.title_font = pygame.font.Font(None, 84)
        self.menu_font = pygame.font.Font(None, 46)
        self.text_font = pygame.font.Font(None, 32)
        self.hint_font = pygame.font.Font(None, 24)

        self.state = MAIN_MENU
        self.score = 0
        self.highscores: list[tuple[str, int]] = []

        self.main_menu = Menu(
            [
                ("start", "Start game"),
                ("scores", "View high scores"),
                ("exit", "Exit"),
            ]
        )

        self.pause_menu = Menu(
            [
                ("resume", "Resume"),
                ("menu", "Exit to menu"),
            ]
        )

        # Darkens the game behind the pause menu.
        self.pause_overlay = pygame.Surface(
            (self.window_width, self.window_height),
            pygame.SRCALPHA,
        )
        self.pause_overlay.fill((0, 0, 0, 170))

        self.pacman = Pacman(self.maze)
        self.ghosts_player = GhostsPlayer(self.maze)
        self.collectibles = Collectibles(self.maze, config)

    # ------------------------------------------------------------------ #
    # State changes
    # ------------------------------------------------------------------ #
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

    def start_game(self) -> None:
        self.generate_maze()
        self.state = RUNNING

    def pause_game(self) -> None:
        self.pause_menu.reset()
        self.state = PAUSED

    def resume_game(self) -> None:
        self.state = RUNNING

    def go_to_main_menu(self) -> None:
        self.main_menu.reset()
        pygame.display.set_caption("PacMan")
        self.state = MAIN_MENU

    def open_high_scores(self) -> None:
        self.highscores = load_highscores(
            self.config.get("highscore_filename", "highscores.json")
        )
        self.state = HIGH_SCORES

    # ------------------------------------------------------------------ #
    # Drawing
    # ------------------------------------------------------------------ #
    def draw_centered(
        self,
        text: str,
        font: pygame.font.Font,
        color: tuple[int, int, int],
        y: int,
    ) -> None:
        surface = font.render(text, True, color)

        self.screen.blit(
            surface,
            surface.get_rect(center=(self.window_width // 2, y)),
        )

    def draw_main_menu(self) -> None:
        self.screen.fill((0, 0, 0))

        self.draw_centered(
            "PAC-MAN",
            self.title_font,
            TITLE_COLOR,
            self.window_height // 4,
        )

        self.main_menu.draw(
            self.screen,
            self.menu_font,
            self.window_width // 2,
            self.window_height // 2 - 10,
        )

        self.draw_centered(
            "UP / DOWN to move   ENTER to select",
            self.hint_font,
            HINT_COLOR,
            self.window_height - 30,
        )

    def draw_high_scores(self) -> None:
        self.screen.fill((0, 0, 0))

        self.draw_centered(
            "HIGH SCORES",
            self.title_font,
            TITLE_COLOR,
            self.window_height // 7,
        )

        if not self.highscores:
            self.draw_centered(
                "No scores yet",
                self.text_font,
                HINT_COLOR,
                self.window_height // 2,
            )

        top = self.window_height * 27 // 100

        for rank, (name, score) in enumerate(self.highscores, start=1):
            self.draw_centered(
                f"{rank}. {name} - {score} pts",
                self.text_font,
                TEXT_COLOR,
                top + (rank - 1) * 34,
            )

        self.draw_centered(
            "Press ESC or ENTER to go back",
            self.hint_font,
            HINT_COLOR,
            self.window_height - 30,
        )

    def draw_game(self) -> None:
        self.maze.draw_maze(self.screen)
        self.collectibles.draw(self.screen)
        self.ghosts_player.draw(self.screen)
        self.pacman.draw(self.screen)

    def draw_pause(self) -> None:
        # The game stays frozen behind a dark layer.
        self.draw_game()
        self.screen.blit(self.pause_overlay, (0, 0))

        self.draw_centered(
            "PAUSED",
            self.title_font,
            TITLE_COLOR,
            self.window_height // 3,
        )

        self.pause_menu.draw(
            self.screen,
            self.menu_font,
            self.window_width // 2,
            self.window_height // 2,
        )

    # ------------------------------------------------------------------ #
    # Input
    # ------------------------------------------------------------------ #
    def handle_key(self, key: int) -> bool:
        """Handle one key press. Returns False when the game must quit."""
        if self.state == MAIN_MENU:
            action = self.main_menu.handle_key(key)

            if action == "start":
                self.start_game()

            elif action == "scores":
                self.open_high_scores()

            elif action == "exit":
                return False

        elif self.state == HIGH_SCORES:
            if key in BACK_KEYS:
                self.go_to_main_menu()

        elif self.state == RUNNING:
            if key == pygame.K_ESCAPE:
                self.pause_game()

            elif key in KEY_DIRECTIONS:
                self.pacman.set_direction(KEY_DIRECTIONS[key])

        elif self.state == PAUSED:
            if key == pygame.K_ESCAPE:
                self.resume_game()

            else:
                action = self.pause_menu.handle_key(key)

                if action == "resume":
                    self.resume_game()

                elif action == "menu":
                    self.go_to_main_menu()

        return True

    def handle_events(self) -> bool:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.KEYDOWN:
                if not self.handle_key(event.key):
                    return False

        return True

    # ------------------------------------------------------------------ #
    # Game loop
    # ------------------------------------------------------------------ #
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

            if self.state == MAIN_MENU:
                self.draw_main_menu()

            elif self.state == HIGH_SCORES:
                self.draw_high_scores()

            elif self.state == RUNNING:
                self.pacman.update_movement(dt)
                self.eat()
                self.pacman.update_animation(dt)

                self.draw_game()

            elif self.state == PAUSED:
                self.draw_pause()

            pygame.display.flip()

        pygame.quit()
