
from os import environ
from typing import Any

environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import pygame

from src.maze_gen import Maze
from src.pacman_player import Pacman
from src.ghosts_player import GhostsPlayer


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

        self.pacman = Pacman(self.maze)
        self.ghosts_player = GhostsPlayer(self.maze)

    def generate_maze(self) -> None:
        self.maze.generate_maze()

        self.pacman.set_position()
        self.ghosts_player.set_positions()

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

    
    def get_movement_direction(self) -> tuple[int, int]:
        keys = pygame.key.get_pressed()
    
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            return (0, -1)
    
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            return (1, 0)
    
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            return (0, 1)
    
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            return (-1, 0)
    
        return (0, 0)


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

                    elif event.key in (pygame.K_UP, pygame.K_w):
                        self.pacman.move(0, -1)

                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        self.pacman.move(1, 0)

                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        self.pacman.move(0, 1)

                    elif event.key in (pygame.K_LEFT, pygame.K_a):
                        self.pacman.move(-1, 0)

        return True


    def run(self) -> None:
        running = True
    
        while running:
            dt = self.clock.tick(60)
    
            running = self.handle_events()
    
            if self.state == "MAIN_MENU":
                self.draw_menu()
    
            elif self.state == "RUNNING":
                dx, dy = self.get_movement_direction()
    
                self.pacman.update_movement(dx, dy, dt)
                self.pacman.update_animation(dt)
    
                self.maze.draw_maze(self.screen)
                self.ghosts_player.draw(self.screen)
                self.pacman.draw(self.screen)
    
            pygame.display.flip()
    
        pygame.quit()
    
