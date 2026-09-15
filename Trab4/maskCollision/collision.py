import pygame

def get_mask_overlap(ball_rect, ball_mask, target_mask, target_pos=(0, 0)):
    """Verifica se há sobreposição entre a máscara da bolinha e a máscara de um alvo."""
    offset = (int(ball_rect.x - target_pos[0]), int(ball_rect.y - target_pos[1]))
    return target_mask.overlap(ball_mask, offset)

def resolve_mask_bounce(ball, wall_mask, wall_pos=(0, 0)):
    """Detecta colisão com a máscara sólida e reflete o vetor velocidade."""
    offset = (int(ball.rect.x - wall_pos[0]), int(ball.rect.y - wall_pos[1]))
    overlap = wall_mask.overlap(ball.mask, offset)

    if overlap:
        # Estima a normal da superfície analisando os pixels vizinhos na máscara
        nx, ny = 0, 0
        for dx in (-2, 0, 2):
            for dy in (-2, 0, 2):
                if 0 <= overlap[0] + dx < wall_mask.get_size()[0] and 0 <= overlap[1] + dy < wall_mask.get_size()[1]:
                    if wall_mask.get_at((overlap[0] + dx, overlap[1] + dy)):
                        nx -= dx
                        ny -= dy

        normal = pygame.math.Vector2(nx, ny)
        if normal.length() > 0:
            normal = normal.normalize()
        else:
            normal = pygame.math.Vector2(0, -1)

        # Reflete o vetor velocidade (V_novo = V - 2*(V . N)*N)
        if ball.vel.dot(normal) < 0:
            ball.vel = ball.vel.reflect(normal) * ball.restitution
            ball.pos += normal * 3.0  # Afasta levemente para evitar travamento
            ball.rect.center = (int(ball.pos.x), int(ball.pos.y))
        return True
    return False