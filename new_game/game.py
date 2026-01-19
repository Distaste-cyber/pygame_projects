import pygame
import random
import sys
import math
from utils import Pair
from player import Player


class Game:
    def __init__(self):
        pygame.init()

        pygame.display.set_caption("New Game Project")

        self.screen = pygame.display.set_mode((960, 720))
        self.display = pygame.Surface((320, 240), pygame.SRCALPHA)
        self.running = True
        self.clock = pygame.time.Clock()

        self.ceiling = pygame.rect.FRect(0, 0, 320, 20)
        self.floor = pygame.rect.FRect(0, 220, 320, 20)
        self.score = 0

        self.player = Player(self)

        self.menu = pygame.Surface((160, 120), pygame.SRCALPHA)
        self.game_font = pygame.font.Font("bytebounce/ByteBounce.ttf", 18)
        self.gameover = self.game_font.render("Game Over", False, (255, 255, 255), (0, 255, 0))
 
        self.restart  =  self.game_font.render("Press R to Restart", False, (255, 255, 255), (0, 200, 0))
        self.menu.fill((0, 0, 0))
        self.menu.blit(self.gameover, (50, 20))
        self.menu.blit(self.restart, (30, 50))
        self.pillars = []

        self.life = 1
        
        self.generate_pillar()
        self.frequency = 120
    


        

    def generate_pillar(self):
        pillar_size = random.choice([3,4,5,6,7,8])
        gap_size = random.choice([2,2,3,3,4])
        pillar = Pair(16, 1, pillar_size, gap_size=gap_size)
        self.pillars.append(pillar)


    def check_collisions(self):
        for pair in self.pillars:
            if pair.pillar1.rect.colliderect(self.player.rect):
                return True
            if pair.pillar2.rect.colliderect(self.player.rect):
                return True

        if self.player.rect.colliderect(self.floor):
            return True

        return False

    def reset(self):
            self.life = 1
            self.player.rect.topleft = (40, 120)
            self.pillars = []
            self.generate_pillar()
            self.frequency = 120
            self.player.falling = 1
            self.score = 0
            self.player.rotation_direction = 1
            self.player.rotation_length = 90
            self.player.falling_speed = 0
            

    def run(self):
        while self.running:
            self.frequency -= 0.5
            if self.frequency == 0 and self.life != 0:
                self.generate_pillar()
                self.frequency = 120
            self.display.fill((135, 206, 235))
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE and self.life != 0:
                        self.player.falling = 1
                        self.player.falling_speed = -2
                        self.player.rotation_direction = -1
                        self.player.rotation_length = 90
                    if event.key == pygame.K_r:
                        self.reset()

            
            if self.life != 0:
                for pair in self.pillars:
                    pair.pillar1.rect.x -= 0.5
                    if (pair.pillar1.rect.right == self.player.rect.left) and pair.passed == False:
                        pair.passed == True
                        self.score += 1
                    

                    pair.pillar2.rect.x -= 0.5
                    if pair.pillar1.rect.x < -40:
                           del pair
                            
                        

                
            if self.check_collisions() and self.life != 0:
                self.life -= 1
                self.player.falling_speed = 2

            

            self.player.move_player()
            pygame.draw.rect(self.display, (180, 180, 180), self.ceiling)
            pygame.draw.rect(self.display, (180, 180, 180), self.floor)
            
            for pair in self.pillars:
                pair.pillar1.place_evenly(self.display)
                pair.pillar2.place_evenly(self.display)

            self.player.draw(self.display)
            
            self.score_label = self.game_font.render(f"Score: {math.floor(self.score)}", False, (255, 255, 255))
            self.display.blit(self.score_label, (20, 20))

            if self.life == 0:
                self.score_label = self.game_font.render(f"Score: {math.floor(self.score)}", False, (255, 255, 255))
                self.menu.blit(self.score_label, (50, 80))
                self.display.blit(self.menu, (80, 60))

            

            self.screen.blit(pygame.transform.scale(self.display, self.screen.get_size()))
            pygame.display.update()
            self.clock.tick(60)
        
        


if __name__ == "__main__":
    game = Game()
    game.run()

