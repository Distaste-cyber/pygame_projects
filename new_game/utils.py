import pygame
import random

class Pillar:
    
    def __init__(self, x_pos, y_pos, size, inverted):
        self.block_size = 20
        self.rect = pygame.rect.FRect(x_pos * self.block_size, y_pos * self.block_size,
         1.5 * self.block_size, size * self.block_size)
        self.image_top = pygame.image.load("Spritesheet/pipe_2.png").convert_alpha()
        self.image_top = pygame.transform.scale(self.image_top, (self.block_size * 2, self.block_size + 6))
        if inverted:
            self.image_top = pygame.transform.flip(self.image_top, False, True)
        self.image = pygame.image.load("Spritesheet/pipe_1.png").convert_alpha()
        self.image = pygame.transform.scale(self.image, (self.block_size * 1.6, self.block_size + 6))
        self.block_count = size
        self.inverted = inverted

    def place_evenly(self, surface):
        if self.inverted:
            size = self.block_count
            for i in range(self.block_count):
                x = self.rect.x - self.image.get_width() // 2
                y = self.rect.y + (i) * self.block_size - self.image.get_height() // 2
                if size == 1:
                    surface.blit(self.image_top, (x - 4, y))
                else:
                    surface.blit(self.image, (x, y))
                size -= 1
        else:
            size = self.block_count
            for i in range(self.block_count):
                x = self.rect.x - self.image.get_width() // 2
                y = self.rect.y + (i + 1) * self.block_size - self.image.get_height() // 2
                if size == self.block_count:
                    surface.blit(self.image_top, (x - 4, y))
                else:
                    surface.blit(self.image, (x, y))
                size -= 1


class Pair:
    def __init__(self, x_pos, y_pos, size, gap_size):
        max_space = 11
        self.pillar1 = Pillar(x_pos, y_pos, size, inverted=True)
        self.pillar2 = Pillar(x_pos, size + gap_size, max_space - gap_size - size, inverted=False)
        self.passed = False


