import pygame
from events import EVENT_SHOOT

class Player(pygame.sprite.Sprite):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((32, 32))
        self.rect = self.image.get_rect(center=pos)
        self.speed = 4
        self.hp = 100

        # ESTADOS DO JOGADOR
        self.state_power = "NORMAL"      # "NORMAL" ou "POWERED"
        self.is_invincible = False       # Estado de invencibilidade pós-dano
        
        # Temporizadores de estado
        self.invincible_timer = 0
        self.invincible_duration = 1500  # 1.5 segundos em ms
        self.last_shot_time = 0
        self.fire_rate = 300             # ms entre disparos

    def action_1(self):
        """Ação de Disparo (Espaço): Emite evento de tiro."""
        now = pygame.time.get_ticks()
        current_rate = 120 if self.state_power == "POWERED" else self.fire_rate

        if now - self.last_shot_time >= current_rate:
            self.last_shot_time = now
            
            # Posta evento de tiro para ser processado pela Main
            event = pygame.event.Event(EVENT_SHOOT, {
                'pos': self.rect.center,
                'power': self.state_power
            })
            pygame.event.post(event)

    def action_2(self):
        """Alterna estado de Power-up (TAB)."""
        self.state_power = "POWERED" if self.state_power == "NORMAL" else "NORMAL"

    def take_damage(self, amount):
        """Transiciona para estado INVINCIBLE pós-dano."""
        if not self.is_invincible:
            self.hp -= amount
            self.is_invincible = True
            self.invincible_timer = pygame.time.get_ticks()

    def update(self, dt):
        # Gerenciamento do Estado Invencível
        now = pygame.time.get_ticks()
        if self.is_invincible and (now - self.invincible_timer >= self.invincible_duration):
            self.is_invincible = False

        # Movimentação do Jogador
        keys = pygame.key.get_pressed()
        dx = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT])
        dy = (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP])
        
        self.rect.x += dx * self.speed
        self.rect.y += dy * self.speed
        self.rect.clamp_ip(pygame.Rect(0, 0, 800, 600))

    def draw(self, screen):
        # Renderização com feedback visual de estado
        if self.is_invincible and (pygame.time.get_ticks() // 100) % 2 == 0:
            return # Efeito de piscar na invencibilidade

        color = (155, 89, 182) if self.state_power == "POWERED" else (52, 152, 219)
        self.image.fill(color)
        screen.blit(self.image, self.rect)