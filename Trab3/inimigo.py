import pygame
import random

class Enemy(pygame.sprite.Sprite):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((28, 28))
        self.rect = self.image.get_rect(center=pos)
        self.speed = 2
        
        # ESTADOS DO INIMIGO: "APPROACHING", "STUNNED"
        self.state = "APPROACHING"
        self.stun_timer = 0
        self.stun_duration = 600  # ms de atordoamento ao ser atingido

    def apply_stun(self):
        """Transiciona inimigo para o estado ATORDOADO."""
        self.state = "STUNNED"
        self.stun_timer = pygame.time.get_ticks()

    def update(self, dt, target_pos):
        now = pygame.time.get_ticks()

        # Transição de estado: STUNNED -> APPROACHING
        if self.state == "STUNNED":
            if now - self.stun_timer >= self.stun_duration:
                self.state = "APPROACHING"
            return  # Não se move enquanto atordoado

        # Estado APPROACHING: Persegue o jogador
        if self.state == "APPROACHING":
            tx, ty = target_pos
            dir_x = tx - self.rect.centerx
            dir_y = ty - self.rect.centery
            dist = (dir_x**2 + dir_y**2)**0.5
            
            if dist != 0:
                self.rect.x += int((dir_x / dist) * self.speed)
                self.rect.y += int((dir_y / dist) * self.speed)

    def draw(self, screen):
        # Cor altera conforme estado atual
        color = (52, 73, 94) if self.state == "STUNNED" else (231, 76, 60)
        self.image.fill(color)
        screen.blit(self.image, self.rect)