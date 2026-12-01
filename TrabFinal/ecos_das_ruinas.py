"""
Ecos das Ruínas
Jogo 2D em Python + Pygame.

Técnicas da disciplina:
1) Geração procedural: ruínas/cavernas geradas por Perlin Noise 2D.
2) Pathfinding: inimigos encontram o caminho até o jogador usando A*.

Instalação:
    python -m pip install pygame

Execução:
    python ecos_das_ruinas.py

Controles:
    WASD ou setas: mover
    R: gerar outro mapa / reiniciar
    ESC: sair
"""

import math
import random
import heapq
import pygame
# ----------------------------- Configurações -----------------------------

TILE = 32
COLS = 25
ROWS = 19
WIDTH = COLS * TILE
HEIGHT = ROWS * TILE + 64
FPS = 60

WALL = 1
FLOOR = 0

COLORS = {
    "background": (13, 17, 28),
    "floor_a": (43, 54, 67),
    "floor_b": (48, 61, 73),
    "wall": (20, 28, 40),
    "wall_edge": (65, 81, 94),
    "player": (75, 220, 170),
    "enemy": (235, 89, 100),
    "crystal": (95, 190, 255),
    "text": (235, 241, 248),
    "muted": (155, 170, 185),
}


# -------------------------- Perlin Noise 2D ------------------------------

def fade(t):
    """Curva suave usada pela interpolação do Perlin Noise."""
    return 6 * t**5 - 15 * t**4 + 10 * t**3


def lerp(a, b, t):
    return a + (b - a) * t


def gradient_dot(ix, iy, x, y, gradients):
    """Produto escalar entre o gradiente do ponto da grade e o deslocamento."""
    gx, gy = gradients[(ix, iy)]
    return gx * (x - ix) + gy * (y - iy)


def perlin_noise(x, y, gradients):
    """Calcula um valor de Perlin Noise para uma posição."""
    x0, y0 = math.floor(x), math.floor(y)
    x1, y1 = x0 + 1, y0 + 1

    sx = fade(x - x0)
    sy = fade(y - y0)

    n00 = gradient_dot(x0, y0, x, y, gradients)
    n10 = gradient_dot(x1, y0, x, y, gradients)
    n01 = gradient_dot(x0, y1, x, y, gradients)
    n11 = gradient_dot(x1, y1, x, y, gradients)

    ix0 = lerp(n00, n10, sx)
    ix1 = lerp(n01, n11, sx)
    return lerp(ix0, ix1, sy)


def generate_perlin_map(cols, rows, seed=None):
    """
    Cria um mapa procedural.
    Valores de ruído abaixo do limite viram chão; os demais, parede.
    As bordas são sempre paredes para manter o jogador dentro do mapa.
    """
    rng = random.Random(seed)
    gradients = {}
    for gx in range(-1, cols + 2):
        for gy in range(-1, rows + 2):
            angle = rng.uniform(0, math.tau)
            gradients[(gx, gy)] = (math.cos(angle), math.sin(angle))

    scale = 0.105
    grid = []
    for y in range(rows):
        row = []
        for x in range(cols):
            value = perlin_noise(x * scale, y * scale, gradients)
            # Pequenas variações evitam regiões excessivamente uniformes.
            value += rng.uniform(-0.10, 0.10)
            row.append(WALL if value > 0.035 else FLOOR)
        grid.append(row)

    for x in range(cols):
        grid[0][x] = WALL
        grid[rows - 1][x] = WALL
    for y in range(rows):
        grid[y][0] = WALL
        grid[y][cols - 1] = WALL

    return grid

# ------------------------------ Pathfinding ------------------------------

def astar(grid, start, goal):
    """
    A* em uma grade.
    Retorna uma lista de posições (x, y), incluindo start e goal.
    Retorna [] quando não existe caminho.
    """
    if start == goal:
        return [start]

    rows, cols = len(grid), len(grid[0])

    def heuristic(a, b):
        # Distância Manhattan: adequada para movimento em quatro direções.
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    open_heap = [(heuristic(start, goal), 0, start)]
    came_from = {}
    g_score = {start: 0}
    closed = set()

    while open_heap:
        _, current_cost, current = heapq.heappop(open_heap)

        if current in closed:
            continue
        if current == goal:
            path = [current]
            while current in came_from:
                current = came_from[current]
                path.append(current)
            return list(reversed(path))

        closed.add(current)
        x, y = current

        for neighbor in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            nx, ny = neighbor
            if not (0 <= nx < cols and 0 <= ny < rows):
                continue
            if grid[ny][nx] == WALL or neighbor in closed:
                continue

            tentative_g = g_score[current] + 1
            if tentative_g < g_score.get(neighbor, float("inf")):
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                f_score = tentative_g + heuristic(neighbor, goal)
                heapq.heappush(open_heap, (f_score, tentative_g, neighbor))

    return []


# ------------------------------ Jogo -------------------------------------

class RuinsGame:
    def __init__(self):
        self.reset()

    def reset(self):
        self.grid = generate_perlin_map(COLS, ROWS, random.randrange(1_000_000))
        self.player = self.find_open_cell((COLS // 2, ROWS // 2))
        self.enemy = self.find_open_cell((COLS - 2, ROWS - 2), avoid={self.player})
        self.crystals = set()
        while len(self.crystals) < 7:
            pos = (random.randrange(1, COLS - 1), random.randrange(1, ROWS - 1))
            if self.is_floor(pos) and pos not in {self.player, self.enemy}:
                self.crystals.add(pos)

        self.score = 0
        self.game_over = False
        self.won = False
        self.enemy_timer = 0.0
        self.message = "Encontre os 7 cristais e evite o guardião!"

    def is_floor(self, pos):
        x, y = pos
        return 0 <= x < COLS and 0 <= y < ROWS and self.grid[y][x] == FLOOR

    def find_open_cell(self, preferred, avoid=None):
        avoid = avoid or set()
        if self.is_floor(preferred) and preferred not in avoid:
            return preferred

        # Procura a célula de chão mais próxima da posição preferida.
        candidates = [
            (x, y)
            for y in range(1, ROWS - 1)
            for x in range(1, COLS - 1)
            if self.is_floor((x, y)) and (x, y) not in avoid
        ]
        if not candidates:
            # Garante uma área inicial jogável caso o ruído gere muitas paredes.
            for y in range(ROWS // 2 - 2, ROWS // 2 + 3):
                for x in range(COLS // 2 - 2, COLS // 2 + 3):
                    self.grid[y][x] = FLOOR
            candidates = [
                (x, y) for y in range(1, ROWS - 1)
                for x in range(1, COLS - 1)
                if self.is_floor((x, y)) and (x, y) not in avoid
            ]
        return min(candidates, key=lambda p: abs(p[0] - preferred[0]) + abs(p[1] - preferred[1]))

 
    def move_player(self, dx, dy):
                if self.game_over:
                    return
                target = (self.player[0] + dx, self.player[1] + dy)
                if self.is_floor(target):
                    self.player = target
        
                if self.player in self.crystals:
                    self.crystals.remove(self.player)
                    self.score += 1
                    self.message = f"Você encontrou um cristal! ({self.score}/7)"
        
                if self.player == self.enemy:
                    self.game_over = True
                    self.message = "O guardião pegou você! Pressione R para tentar novamente."
                elif not self.crystals:
                    self.game_over = True
                    self.won = True
                    self.message = "Você venceu! Pressione R para explorar novas ruínas."
        
    def update_enemy(self, dt):
                if self.game_over:
                    return
        
                self.enemy_timer += dt
                if self.enemy_timer < 0.28:
                    return
                self.enemy_timer = 0.0
        
                path = astar(self.grid, self.enemy, self.player)
                if len(path) > 1:
                    self.enemy = path[1]
        
                if self.enemy == self.player:
                    self.game_over = True
                    self.message = "O guardião pegou você! Pressione R para tentar novamente."
        
    def draw(self, screen, font, small_font):
                screen.fill(COLORS["background"])
        
                for y in range(ROWS):
                    for x in range(COLS):
                        rect = pygame.Rect(x * TILE, y * TILE, TILE, TILE)
                        if self.grid[y][x] == WALL:
                            pygame.draw.rect(screen, COLORS["wall"], rect)
                            pygame.draw.rect(screen, COLORS["wall_edge"], rect, 1)
                        else:
                            shade = COLORS["floor_a"] if (x + y) % 2 == 0 else COLORS["floor_b"]
                            pygame.draw.rect(screen, shade, rect)
        
                # Cristais
                for x, y in self.crystals:
                    cx, cy = x * TILE + TILE // 2, y * TILE + TILE // 2
                    points = [(cx, cy - 9), (cx + 7, cy), (cx, cy + 9), (cx - 7, cy)]
                    pygame.draw.polygon(screen, COLORS["crystal"], points)
        
                # Jogador
                px, py = self.player
                pygame.draw.circle(
                    screen, COLORS["player"],
                    (px * TILE + TILE // 2, py * TILE + TILE // 2), 11
                )
                pygame.draw.circle(
                    screen, (220, 255, 245),
                    (px * TILE + TILE // 2 - 3, py * TILE + TILE // 2 - 3), 3
                )
        
                # Guardião
                ex, ey = self.enemy
                pygame.draw.circle(
                    screen, COLORS["enemy"],
                    (ex * TILE + TILE // 2, ey * TILE + TILE // 2), 12
                )
                pygame.draw.circle(
                    screen, (255, 220, 220),
                    (ex * TILE + TILE // 2 - 4, ey * TILE + TILE // 2 - 2), 2
                )
                pygame.draw.circle(
                    screen, (255, 220, 220),
                    (ex * TILE + TILE // 2 + 4, ey * TILE + TILE // 2 - 2), 2
                )
        
                panel_y = ROWS * TILE
                pygame.draw.rect(screen, (10, 14, 24), (0, panel_y, WIDTH, 64))
                status = font.render(f"Cristais: {self.score}/7", True, COLORS["text"])
                screen.blit(status, (14, panel_y + 8))
                message = small_font.render(self.message, True, COLORS["muted"])
                screen.blit(message, (150, panel_y + 12))
        


def main():
    pygame.init()
    pygame.display.set_caption("Ecos das Ruínas — Perlin Noise + A*")
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 30)
    small_font = pygame.font.Font(None, 22)

    game = RuinsGame()
    running = True

    while running:
        dt = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    game.reset()
                elif not game.game_over:
                    moves = {
                        pygame.K_UP: (0, -1), pygame.K_w: (0, -1),
                        pygame.K_DOWN: (0, 1), pygame.K_s: (0, 1),
                        pygame.K_LEFT: (-1, 0), pygame.K_a: (-1, 0),
                        pygame.K_RIGHT: (1, 0), pygame.K_d: (1, 0),
                    }
                    if event.key in moves:
                        game.move_player(*moves[event.key])

        game.update_enemy(dt)
        game.draw(screen, font, small_font)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()