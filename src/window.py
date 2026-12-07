from os import environ
from typing import Any

from mazegen import MazeGenerator, generator
from mazegenerator import mazegenerator

environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import pygame

class Game:
    def __init__(self, config: dict[str, Any]) -> None:
        self.config = config

        level = config["levels"][0]
        self.maze_width = level["width"]
        self.maze_height= level["height"]

        self.title_size = 32
        self.window_width = self.maze_width * self.title_size
        self.window_height= self.maze_height * self.title_size

        pygame.init()

        self.screen = pygame.display.set_mode(
                (self.maze_width, self.window_height)
        )
        pygame.display.set_caption("PacMan")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 48)
        
        self.state = "MAIN_MENU"
        self.maze = None #whats this for?


    def generate_maze(self) -> None:
        generator = MazeGenerator(
                size=(self.maze_width, self.maze_height),
                seed=self.config["seed"]
        )
        self.maze = generator.maze


    def draw_menu(self) -> None:
        self.screen.fill((0, 0, 0))

        title = self.font.render("PAC-MAN", True, (255, 220, 0))
        start_text = self.font.render("Press Enter to start", True, (255, 255, 0))
        quit_text = self.font.render("Press ESC to quit", True, (180, 180, 180))

        self.screen.blit(
            title,
            title.get_rect(center=(self.window_width // 2, self.window_height // 2 - 60)),
        )

        self.screen.blit(
            start_text,
            start_text.get_rect(center=(self.window_width // 2, self.window_height // 2)),
        )

        self.screen.blit(
            quit_text,
            quit_text.get_rect(center=(self.window_width // 2, self.window_height // 2 + 45)),
        )


    def draw_maze(self) -> None:
        self.screen.fill((0, 0, 0))

        if self.maze is None:
            return

        wall_color = (40, 100, 255)

        for y, row in enumerate(self.maze):
            for x, cell in enumerate(row):
                left = x * self.title_size
                top = y * self.title_size
                right = left * self.title_size
                bottom = right * self.title_size

                #generator encode walls as bits
                #1 north, 2 east, 3 south, 4, west
                if cell & 1:
                    pygame.draw.line(
                        self.screen, wall_color, (left, top), (right, top), 2 
                )

                if cell & 2:
                    pygame.draw.line(
                        self.screen, wall_color, (right, top), (right, bottom), 2
                )

                if cell & 4:
                    pygame.draw.line(
                        self.screen, wall_color, (left, bottom), (right, bottom), 2 
                )

                if cell & 8:
                    pygame.draw.line(
                        self.screen, wall_color, (left, top), (left, bottom), 2 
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

        return True


    def run(self):
        running = True
        
        while running:
            running = self.handle_events()

            if self.state == "MAIN_MENU":
                self.draw_menu()
            elif self.state == "RUNNING":
                self.draw_maze()

            pygame.display.flip()
            self.clock.tick(60)
        
        pygame.quit()


































