import pygame
from grid import Grid

pygame.init()
pygame.font.init()

WIDTH, HEIGHT = 800, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Jogo da Cobrinha - Trab2")

font_main = pygame.font.SysFont("Arial", 22, bold=True)
font_cells = pygame.font.SysFont("Arial", 18, bold=True)

grid = Grid(cols=16, rows=11, cell_size=50)

clock = pygame.time.Clock()
move_timer = 0
MOVE_DELAY = 160 

while True:
    delta = clock.tick(60)
    move_timer += delta

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()

        # Entrada por Teclado
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                exit()
            elif event.key in (pygame.K_UP, pygame.K_w):
                grid.set_direction(0, -1)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                grid.set_direction(0, 1)
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                grid.set_direction(-1, 0)
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                grid.set_direction(1, 0)
            elif event.key == pygame.K_r:
                grid.reset()

        # Entrada por Mouse
        elif event.type == pygame.MOUSEBUTTONDOWN and not grid.game_over:
            if event.button == 1:
                mx, my = pygame.mouse.get_pos()
                head_c, head_r = grid.snake[0]
                head_cell = grid.cells[head_c][head_r]

                dx = mx - head_cell.rect.centerx
                dy = my - head_cell.rect.centery

                if abs(dx) > abs(dy):
                    grid.set_direction(1 if dx > 0 else -1, 0)
                else:
                    grid.set_direction(0, 1 if dy > 0 else -1)

    # Atualização por tempo do avanço da cobrinha
    if move_timer >= MOVE_DELAY:
        grid.move_snake()
        move_timer = 0

    grid.update(delta / 1000.0)

    # Renderização
    screen.fill((20, 20, 20))

    # Interface Visual 
    txt_score = font_main.render(f"Pontos: {grid.score} | Tamanho: {len(grid.snake)}", True, (255, 255, 255))
    txt_info = font_main.render("Teclado: Setas/WASD | Mouse: Clique p/ Direcionar | R: Reiniciar", True, (160, 160, 160))

    screen.blit(txt_score, (20, 15))
    screen.blit(txt_info, (20, HEIGHT - 35))

    if grid.game_over:
        txt_over = font_main.render("FIM DE JOGO! Pressione 'R' para Reiniciar", True, (231, 76, 60))
        screen.blit(txt_over, (WIDTH // 2 - txt_over.get_width() // 2, 18))

    grid.draw(screen, font_cells)

    pygame.display.flip()