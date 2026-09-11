import pygame

class Projectile(pygame.sprite.Sprite):
    def __init__(self, x, y, dir_x, dir_y):
        super().__init__()
        self.image = pygame.Surface((8, 8))
        self.image.fill((241, 196, 15)) # Amarelo
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = 8
        self.dir_x = dir_x
        self.dir_y = dir_y

    def update(self, dt):
        self.rect.x += self.dir_x * self.speed
        self.rect.y += self.dir_y * self.speed

        # Destrói fora da tela
        if not (0 <= self.rect.x <= 800 and 0 <= self.rect.y <= 600):
            self.kill()