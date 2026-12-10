
import pygame

from src.maze_gen import Maze


class Pacman:
    def __init__(self, maze: Maze) -> None:
        self.maze = maze

        self.pos: tuple[int, int] | None = None

        sprite_size = int(self.maze.tile_size * 0.8)

        self.frames = [
            pygame.transform.scale(
                pygame.image.load(
                    f"assets/images/pacman_{frame}.png"
                ).convert_alpha(),
                (sprite_size, sprite_size),
            )
            for frame in ("closed", "half", "open")
        ]

        self.frame_index = 0
        self.animation_timer = 0
        self.frame_delay = 100

        # Direction Pac-Man is facing.
        # The original sprite faces right.
        self.direction = (1, 0)

        # Continuous movement settings (milliseconds).
        self.move_timer = 0
        self.move_interval = 150

    def set_position(self) -> None:
        logo_cells = self.maze.get_logo_cells()

        center_x = self.maze.maze_width // 2
        center_y = self.maze.maze_height // 2

        candidates = [
            (center_x, center_y),
            (center_x, center_y + 1),
            (center_x, center_y - 1),
            (center_x + 1, center_y),
            (center_x - 1, center_y),
        ]

        self.pos = next(
            (
                (x, y)
                for x, y in candidates
                if 0 <= x < self.maze.maze_width
                and 0 <= y < self.maze.maze_height
                and (x, y) not in logo_cells
            ),
            None,
        )

        if self.pos is None:
            raise ValueError(
                "Could not find a starting cell outside the 42 logo."
            )

        self.direction = (1, 0)
        self.move_timer = 0

    def update_animation(self, dt: int) -> None:
        self.animation_timer += dt

        while self.animation_timer >= self.frame_delay:
            self.animation_timer -= self.frame_delay

            self.frame_index = (
                self.frame_index + 1
            ) % len(self.frames)

    def draw(self, screen: pygame.Surface) -> None:
        if self.pos is None:
            return

        x, y = self.pos

        image = self.frames[self.frame_index]

        dx, dy = self.direction

        if (dx, dy) == (-1, 0):
            image = pygame.transform.flip(image, True, False)

        elif (dx, dy) == (0, -1):
            image = pygame.transform.rotate(image, 90)

        elif (dx, dy) == (0, 1):
            image = pygame.transform.rotate(image, -90)

        rect = image.get_rect(
            center=(
                x * self.maze.tile_size + self.maze.tile_size // 2,
                y * self.maze.tile_size + self.maze.tile_size // 2,
            )
        )

        screen.blit(image, rect)


    def update_movement(
        self,
        dx: int,
        dy: int,
        dt: int,
    ) -> None:
        if dx == 0 and dy == 0:
            self.move_timer = 0
            return
    
        self.move_timer += dt
    
        if self.move_timer >= self.move_interval:
            self.move(dx, dy)
            self.move_timer -= self.move_interval



    def move(self, dx: int, dy: int) -> None:
        if self.maze.maze is None or self.pos is None:
            return

        if (dx, dy) not in {
            (0, -1),
            (1, 0),
            (0, 1),
            (-1, 0),
        }:
            return

        # Face the requested direction, even if blocked.
        self.direction = (dx, dy)

        x, y = self.pos

        next_x = x + dx
        next_y = y + dy

        if not (
            0 <= next_x < self.maze.maze_width
            and 0 <= next_y < self.maze.maze_height
        ):
            return

        wall_bits = {
            (0, -1): 1,
            (1, 0): 2,
            (0, 1): 4,
            (-1, 0): 8,
        }

        opposite_bits = {
            (0, -1): 4,
            (1, 0): 8,
            (0, 1): 1,
            (-1, 0): 2,
        }

        current_cell = self.maze.maze[y][x]
        next_cell = self.maze.maze[next_y][next_x]

        if current_cell & wall_bits[(dx, dy)]:
            return

        if next_cell & opposite_bits[(dx, dy)]:
            return

        self.pos = (next_x, next_y)

