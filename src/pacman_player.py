import pygame

from src.maze_gen import Maze

# Wall bits used by the maze generator:
# 1 = north, 2 = east, 4 = south, 8 = west
WALL_BITS = {
    (0, -1): 1,
    (1, 0): 2,
    (0, 1): 4,
    (-1, 0): 8,
}

OPPOSITE_BITS = {
    (0, -1): 4,
    (1, 0): 8,
    (0, 1): 1,
    (-1, 0): 2,
}

# Movement speed in cells per second. Lower = easier to take turns.
PACMAN_SPEED = 4.5


class Pacman:
    def __init__(self, maze: Maze) -> None:
        self.maze = maze

        # Last cell Pac-Man has fully reached.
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

        # Direction Pac-Man is facing (the sprite faces right).
        self.direction: tuple[int, int] = (1, 0)

        # Direction requested by the player. It is kept (buffered) until
        # Pac-Man can actually turn that way, so you can press a turn
        # slightly before the junction.
        self.queued: tuple[int, int] | None = None

        # Pac-Man stays still until the first key press of a game.
        self.started = False

        # While travelling between two cells:
        #   target   = cell being walked to
        #   progress = 0.0 .. 1.0 of the way there
        self.target: tuple[int, int] | None = None
        self.progress = 0.0

        # True when Pac-Man actually moved during the last update.
        self.moving = False

        self.speed = PACMAN_SPEED

    # ------------------------------------------------------------------ #
    # Setup
    # ------------------------------------------------------------------ #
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
        self.queued = None
        self.started = False
        self.target = None
        self.progress = 0.0
        self.moving = False

    # ------------------------------------------------------------------ #
    # Helpers
    # ------------------------------------------------------------------ #
    @property
    def cell(self) -> tuple[int, int] | None:
        """Cell Pac-Man is closest to (used for eating Pac-Gums)."""
        if self.target is not None and self.progress >= 0.5:
            return self.target
        return self.pos

    def can_move(
        self,
        cell: tuple[int, int],
        direction: tuple[int, int],
    ) -> bool:
        """True if there is no wall between `cell` and its neighbour."""
        if self.maze.maze is None or direction not in WALL_BITS:
            return False

        x, y = cell
        dx, dy = direction
        next_x = x + dx
        next_y = y + dy

        if not (
            0 <= next_x < self.maze.maze_width
            and 0 <= next_y < self.maze.maze_height
        ):
            return False

        if self.maze.maze[y][x] & WALL_BITS[direction]:
            return False

        if self.maze.maze[next_y][next_x] & OPPOSITE_BITS[direction]:
            return False

        return True

    # ------------------------------------------------------------------ #
    # Input / movement
    # ------------------------------------------------------------------ #
    def set_direction(self, direction: tuple[int, int]) -> None:
        """Remember the direction the player wants to go."""
        if direction in WALL_BITS:
            self.queued = direction
            self.started = True

    def update_movement(self, dt: int) -> None:
        """Keep walking after a single key press.

        * Pac-Man keeps going until he hits a wall, then waits there.
        * A requested turn is buffered and taken at the first opening.
        * Reversing is allowed at any time, even between two cells.
        """
        self.moving = False

        if (
            not self.started
            or self.pos is None
            or self.maze.maze is None
        ):
            return

        # Reversing is allowed at any time, even between two cells.
        if (
            self.target is not None
            and self.queued == (-self.direction[0], -self.direction[1])
        ):
            self.pos, self.target = self.target, self.pos
            self.progress = 1.0 - self.progress
            self.direction = self.queued
            self.queued = None

        remaining = self.speed * dt / 1000.0  # cells to travel this frame

        while remaining > 0:
            if self.target is None:
                # Standing exactly on a cell: decide where to go next.
                if self.queued is not None:
                    if self.can_move(self.pos, self.queued):
                        self.direction = self.queued
                        self.queued = None
                    elif self.queued == self.direction:
                        self.queued = None

                if not self.can_move(self.pos, self.direction):
                    # Blocked: wait here (a buffered turn may still fire).
                    return

                dx, dy = self.direction
                self.target = (self.pos[0] + dx, self.pos[1] + dy)
                self.progress = 0.0

            step = min(remaining, 1.0 - self.progress)
            self.progress += step
            remaining -= step
            self.moving = True

            if self.progress >= 1.0 - 1e-9:
                self.pos = self.target
                self.target = None
                self.progress = 0.0

    def update_animation(self, dt: int) -> None:
        if not self.moving:
            # Mouth half open while standing still.
            self.frame_index = 1
            self.animation_timer = 0
            return

        self.animation_timer += dt

        while self.animation_timer >= self.frame_delay:
            self.animation_timer -= self.frame_delay

            self.frame_index = (
                self.frame_index + 1
            ) % len(self.frames)

    # ------------------------------------------------------------------ #
    # Drawing
    # ------------------------------------------------------------------ #
    def draw(self, screen: pygame.Surface) -> None:
        if self.pos is None:
            return

        tile = self.maze.tile_size

        x, y = self.pos

        if self.target is not None:
            tx, ty = self.target
            x += (tx - x) * self.progress
            y += (ty - y) * self.progress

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
                round((x + 0.5) * tile),
                round((y + 0.5) * tile),
            )
        )

        screen.blit(image, rect)
