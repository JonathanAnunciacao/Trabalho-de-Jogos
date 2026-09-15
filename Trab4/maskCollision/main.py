import pygame
import os
import math
from collision import get_mask_overlap, resolve_mask_bounce

pygame.init()
pygame.font.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Trab4 - Physics Ball (Mask Collision)")

# Helper para gerar assets padrão caso base.png ou cursor.png não existam
def generate_default_assets():
    cursor_is_valid = False
    if os.path.exists("cursor.png"):
        cursor_is_valid = pygame.image.load("cursor.png").get_size() == (24, 24)
    if not cursor_is_valid:
        surf = pygame.Surface((24, 24), pygame.SRCALPHA)
        pygame.draw.circle(surf, (236, 240, 241), (12, 12), 12)
        pygame.image.save(surf, "cursor.png")

    base_is_valid = False
    if os.path.exists("base.png"):
        base_is_valid = pygame.image.load("base.png").get_size() == (WIDTH, HEIGHT)
    if not base_is_valid:
        surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        # Paredes/Obstáculos Poligonais em Vermelho (Sólidos)
        pygame.draw.polygon(surf, (231, 76, 60), [(100, 220), (250, 280), (120, 310)])
        pygame.draw.polygon(surf, (231, 76, 60), [(700, 220), (550, 280), (680, 310)])
        pygame.draw.polygon(surf, (155, 89, 182), [(350, 400), (450, 400), (400, 460)])
        
        # Zonas de Gatilho/Impulso em Amarelo (Estrelas - Não Sólidas)
        for center in [(400, 200), (250, 380), (550, 380)]:
            pts = []
            for i in range(10):
                r = 35 if i % 2 == 0 else 15
                ang = i * math.pi / 5 - math.pi / 2
                pts.append((center[0] + r * math.cos(ang), center[1] + r * math.sin(ang)))
            pygame.draw.polygon(surf, (241, 196, 15), pts)
            
        pygame.image.save(surf, "base.png")

generate_default_assets()

# Carregamento de Imagens e Criação das Máscaras Separadas
base_img = pygame.image.load("base.png").convert_alpha()
cursor_img = pygame.image.load("cursor.png").convert_alpha()

# Máscara 1: Apenas Obstáculos Sólidos (Filtro por Cor Vermelha/Roxa)
wall_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
# Máscara 2: Apenas Zonas de Gatilho (Filtro por Cor Amarela)
trigger_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

for x in range(WIDTH):
    for y in range(HEIGHT):
        color = base_img.get_at((x, y))
        if color.a > 0:
            if color.r > 200 and color.g > 180: # Amarelo (Trigger)
                trigger_surface.set_at((x, y), color)
            else: # Outras cores (Paredes Sólidas)
                wall_surface.set_at((x, y), color)

wall_mask = pygame.mask.from_surface(wall_surface)
trigger_mask = pygame.mask.from_surface(trigger_surface)

# Classe da Bolinha Física
class PhysicsBall(pygame.sprite.Sprite):
    def __init__(self, img, pos):
        super().__init__()
        self.image = img
        self.rect = self.image.get_rect(center=pos)
        self.mask = pygame.mask.from_surface(self.image)
        self.pos = pygame.math.Vector2(pos)
        self.vel = pygame.math.Vector2(0, 0)
        self.gravity = pygame.math.Vector2(0, 0.35)
        self.restitution = 0.75

    def update(self):
        self.vel += self.gravity
        self.pos += self.vel
        self.rect.center = (int(self.pos.x), int(self.pos.y))

        # Colisão com limites da janela
        if self.pos.x - 12 < 0 or self.pos.x + 12 > WIDTH:
            self.vel.x *= -self.restitution
            self.pos.x = max(12, min(WIDTH - 12, self.pos.x))
        if self.pos.y + 12 > HEIGHT:
            self.pos = pygame.math.Vector2(400, 60)
            self.vel = pygame.math.Vector2(0, 0)

ball = PhysicsBall(cursor_img, (400, 60))
score = 0
trigger_cooldown = 0
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 20, bold=True)

running = True
while running:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            # Lança/Impulsiona a bolinha em direção ao cursor do mouse
            mx, my = pygame.mouse.get_pos()
            dir_vec = pygame.math.Vector2(mx - ball.pos.x, my - ball.pos.y)
            if dir_vec.length() > 0:
                ball.vel = dir_vec.normalize() * 12

    # 1. Atualiza Física
    ball.update()

    # 2. Colisão com Paredes Sólidas (Altera e reflete a trajetória)
    if resolve_mask_bounce(ball, wall_mask):
        score += 10

    # 3. Colisão com Zonas de Gatilho (Não altera direção; acelera e soma pontos)
    if trigger_cooldown > 0:
        trigger_cooldown -= 1
    else:
        if get_mask_overlap(ball.rect, ball.mask, trigger_mask):
            score += 100
            ball.vel *= 1.3  # Acelera mantendo a direção atual
            trigger_cooldown = 15  # Evita pontuação múltipla em quadros seguidos

    # Renderização
    screen.fill((25, 25, 35))
    screen.blit(base_img, (0, 0)) # Desenha o mapa base
    screen.blit(ball.image, ball.rect) # Desenha a bolinha

    # UI / Texto
    txt_score = font.render(f"Pontuação: {score}", True, (255, 255, 255))
    txt_info = font.render("Espaço: Lançar na direção do Mouse | R: Resetar Posição", True, (180, 180, 180))
    screen.blit(txt_score, (20, 20))
    screen.blit(txt_info, (20, HEIGHT - 35))

    pygame.display.flip()

pygame.quit()