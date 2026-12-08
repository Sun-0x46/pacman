from os import environ
from typing import Any

environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import pygame
from mazegenerator import MazeGenerator


class Game:
    def __init__(self, config: dict[str, Any]) -> None:
        self.config = config

        level = config["levels"][0]
        self.maze_width = level["width"]
        self.maze_height = level["height"]

        # Pixel size of each maze cell
        self.tile_size = 40

        # Add one pixel for the final right and bottom boundary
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
        self.maze = None  # No maze exists until the player starts

        # Pac-Man position and animation
        self.pacman_pos = (self.maze_width // 2, self.maze_height // 2)

        sprite_size = int(self.tile_size * 0.8)
        self.pacman_frames = [
            pygame.transform.scale(
                pygame.image.load(
                    f"assets/images/pacman_{frame}.png"
                ).convert_alpha(),
                (sprite_size, sprite_size),
            )
            for frame in ("closed", "half", "open")
        ]

        self.pacman_frame_index = 0
        self.pacman_animation_timer = 0
        self.pacman_frame_delay = 100  # 100 milliseconds per frame

        # Ghost images
        ghost_size = int(self.tile_size * 0.8)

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
                (ghost_size, ghost_size),
            )
            for name in ghost_files
        }

    def generate_maze(self) -> None:
        generator = MazeGenerator(
            size=(self.maze_width, self.maze_height),
            seed=self.config["seed"],
        )
        self.maze = generator.maze
        self.set_character_positions()

    def draw_menu(self) -> None:
        self.screen.fill((0, 0, 0))

        title = self.font.render("PAC-MAN", True, (255, 220, 0))
        start_text = self.font.render(
            "Press Enter to start", True, (255, 255, 0)
        )
        quit_text = self.font.render(
            "Press ESC to quit", True, (180, 180, 180)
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

    def update_pacman_animation(self, dt: int) -> None:
        self.pacman_animation_timer += dt

        if self.pacman_animation_timer >= self.pacman_frame_delay:
            self.pacman_animation_timer = 0
            self.pacman_frame_index = (
                self.pacman_frame_index + 1
            ) % len(self.pacman_frames)

    def draw_pacman(self) -> None:
        x, y = self.pacman_pos

        image = self.pacman_frames[self.pacman_frame_index]
        rect = image.get_rect(
            center=(
                x * self.tile_size + self.tile_size // 2,
                y * self.tile_size + self.tile_size // 2,
            )
        )

        self.screen.blit(image, rect)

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

    def draw_ghosts(self) -> None:
        for ghost in self.ghosts:
            x, y = ghost["pos"]

            rect = ghost["image"].get_rect(
                center=(
                    x * self.tile_size + self.tile_size // 2,
                    y * self.tile_size + self.tile_size // 2,
                )
            )

            self.screen.blit(ghost["image"], rect)

    def move_pacman(self, dx: int, dy: int) -> None:
        if self.maze is None:
            return

        x, y = self.pacman_pos
        next_x = x + dx
        next_y = y + dy

        # Keep Pac-Man inside the maze
        if not (
            0 <= next_x < self.maze_width
            and 0 <= next_y < self.maze_height
        ):
            return

        # Wall bits for the direction of movement
        wall_bits = {
            (0, -1): 1,  # north
            (1, 0): 2,   # east
            (0, 1): 4,   # south
            (-1, 0): 8,  # west
        }

        # Opposite wall bits in the destination cell
        opposite_bits = {
            (0, -1): 4,  # south
            (1, 0): 8,   # west
            (0, 1): 1,   # north
            (-1, 0): 2,  # east
        }

        current_cell = self.maze[y][x]
        next_cell = self.maze[next_y][next_x]

        # Block movement if either side has a wall
        if current_cell & wall_bits[(dx, dy)]:
            return

        if next_cell & opposite_bits[(dx, dy)]:
            return

        self.pacman_pos = (next_x, next_y)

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

                    # Arrow keys and WASD movement
                    elif event.key in (pygame.K_UP, pygame.K_w):
                        self.move_pacman(0, -1)

                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        self.move_pacman(1, 0)

                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        self.move_pacman(0, 1)

                    elif event.key in (pygame.K_LEFT, pygame.K_a):
                        self.move_pacman(-1, 0)

        return True

    def run(self) -> None:
        running = True

        while running:
            running = self.handle_events()

            if self.state == "MAIN_MENU":
                self.draw_menu()

            elif self.state == "RUNNING":
                dt = self.clock.tick(60)
                self.update_pacman_animation(dt)
                self.draw_maze()
                self.draw_pacman()
                self.draw_ghosts()

            pygame.display.flip()

        pygame.quit()
