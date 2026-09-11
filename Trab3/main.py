import pygame
import random
from player import Player
from inimigo import Enemy
from projetil import Projectile
from events import EVENT_SHOOT, EVENT_SPAWN_ENEMY, EVENT_PLAYER_HIT

pygame.init()
pygame.font.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Survivor Shooter - Atividade 3")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 18, bold=True)

# Instâncias e Grupos de Sprites
player = Player((WIDTH // 2, HEIGHT // 2))
projectiles = pygame.sprite.Group()
enemies = pygame.sprite.Group()

# Timer automático de Spawn via eventos Pygame (a cada 1.2s)
pygame.time.set_timer(EVENT_SPAWN_ENEMY, 1200)

def handle_input(player):
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()
            
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                player.action_1()
            elif event.key == pygame.K_TAB:
                player.action_2()

        # TRATAMENTO DE EVENTOS PERSONALIZADOS
        elif event.type == EVENT_SPAWN_ENEMY:
            # Spawna inimigo em bordas aleatórias
            x = random.choice([0, WIDTH])
            y = random.randint(0, HEIGHT)
            enemies.add(Enemy((x, y)))

        elif event.type == EVENT_SHOOT:
            # Cria projéteis com base no estado do disparo
            px, py = event.pos
            if event.power == "POWERED": # Disparo quádruplo
                dirs = [(0, -1), (0, 1), (-1, 0), (1, 0)]
                for dx, dy in dirs:
                    projectiles.add(Projectile(px, py, dx, dy))
            else: # Disparo padrão para cima
                projectiles.add(Projectile(px, py, 0, -1))

        elif event.type == EVENT_PLAYER_HIT:
            player.take_damage(event.damage)

# Loop Principal
running = True
while running:
    dt = clock.tick(60)

    handle_input(player)

    # Atualizações
    player.update(dt)
    projectiles.update(dt)
    
    for enemy in enemies:
        enemy.update(dt, player.rect.center)

    # COLISÕES E EVENTOS DE ESTADO
    # 1. Projétil x Inimigo
    hits = pygame.sprite.groupcollide(enemies, projectiles, False, True)
    for enemy in hits:
        enemy.apply_stun() # Transiciona para estado "STUNNED"
        # Se atingido novamente atordoado, destrói
        if enemy.state == "STUNNED":
            enemy.kill()

    # 2. Inimigo x Jogador
    if not player.is_invincible:
        player_hits = pygame.sprite.spritecollide(player, enemies, False)
        if player_hits:
            hit_event = pygame.event.Event(EVENT_PLAYER_HIT, {'damage': 15})
            pygame.event.post(hit_event)

    # Desenho
    screen.fill((30, 30, 30))

    for proj in projectiles:
        screen.blit(proj.image, proj.rect)
    for enemy in enemies:
        enemy.draw(screen)
    
    player.draw(screen)

    # UI / Texto com Estados
    info_hp = font.render(f"HP: {player.hp} | Estado Jogador: {player.state_power} | Invencível: {player.is_invincible}", True, (255, 255, 255))
    info_ctrl = font.render("Mover: WASD/Setas | Atirar: Espaço | Mudar Estado Tiro: TAB", True, (180, 180, 180))
    screen.blit(info_hp, (15, 15))
    screen.blit(info_ctrl, (15, HEIGHT - 30))

    pygame.display.flip()