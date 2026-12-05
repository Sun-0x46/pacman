import pygame

class Game:
    def __init__(self) -> None:
        pygame.init()

        self.screen = pygame.display.set_mode((1280, 720))
        pygame.display.set_caption(icontitle="PacMan")
        pygame.time.Clock()
        self.font = pygame.font.Font(None, 48)
        
        self.state = "MAIN_MENU"
        self.running = True


    def run(self):
        while self.running:



    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            if 













