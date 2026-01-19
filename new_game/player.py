import pygame

class Player:
    def __init__(self, game):
        self.rect = pygame.rect.FRect(40, 120, 16, 16)
        self.game = game
        self.falling_speed = 1
        self.falling = 1
        self.og_image = pygame.image.load("Spritesheet/flappy_bird.png").convert_alpha()
        self.og_image = pygame.transform.scale(self.og_image, (self.rect.w, self.rect.h))
        self.image = self.og_image.copy()
        self.rotation_length = 90
        self.rotation_direction = 1



    def move_player(self):

        if self.rect.colliderect(self.game.floor):
            self.falling = 0
            self.rect.bottom = self.game.floor.top
        if self.game.life != 0:
            self.falling_speed += 0.1
        self.rect.y += self.falling * self.falling_speed
        if self.rotation_length >= 0:
            self.rotate(self.rotation_direction)
        self.rotation_length -= 2

        if self.rotation_length < 0:
            self.rotation_length = 0


    def draw(self, display):
        display.blit(self.image, self.rect.topleft)

    
    def rotate(self, direction):
        max_rotation = 90
        rotated = pygame.transform.rotate(self.og_image, direction * (max_rotation - self.rotation_length))
        self.rect = rotated.get_rect(center=(int(self.rect.centerx), int(self.rect.centery)))
        self.image = rotated