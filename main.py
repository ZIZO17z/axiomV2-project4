import pygame
import sys
from config import SCREEN_WIDTH, SCREEN_HEIGHT, FPS
from scenes import MenuScene, SimulationScene




class App:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)
        pygame.display.set_caption("Electrostatics")
        self.clock = pygame.time.Clock()
        self.running = True
        self.scenes = {
            "menu": MenuScene(self),
            "sim": SimulationScene(self)
        }

        self.current_scene = self.scenes["menu"]



    def change_scene(self, name):
        self.current_scene.exit()
        self.current_scene = self.scenes[name]
        self.current_scene.enter()



    def run(self):
        while self.running:
            self.clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                self.current_scene.handle_event(event)
            self.current_scene.update()
            self.current_scene.draw(self.screen)
            pygame.display.flip()
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    app = App()
    app.run()