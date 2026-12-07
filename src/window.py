from os import environ

environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import pygame

class Game:
    def __init__(self) -> None:
        pygame.init()

        self.screen = pygame.display.set_mode((1280, 720))
        pygame.display.set_caption("PacMan")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 48)
        
        self.state = "MAIN_MENU"
        self.running = True


    def run(self):
        while self.running:
            self.handle_events()
            self.draw()
            self.clock.tick(60)
        
        pygame.quit()


    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            if event.type == pygame.KEYDOWN:
                if self.state == "MAIN_MENU" and event.key == pygame.K_RETURN:
                    self.state = "PLAYING"

                elif self.state == "PLAYING" and event.key == pygame.K_ESCAPE:
                    self.state = "MAIN_MENU"

    def draw_text(self, text, y):
        image = self.font.render(text, True, (250, 250, 0))
        rect = image.get_rect(center=(400, y))
        self.screen.blit(image, rect)


    def draw(self):
        self.screen.fill((0, 0, 0))

        if self.state == "MAIN_MENU":
            self.draw_text("pac_man", 250)
            self.draw_text("press ENTER to start", 350)
        elif self.state == "PLAYING":
            self.draw_text("game in progress", 300)
            self.draw_text("press ESC to return ", 370)

        pygame.display.flip()












