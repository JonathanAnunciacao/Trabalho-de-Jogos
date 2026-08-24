import pygame
import random

class Cell:
    def __init__(self, col, row, size, offset_y=60):
        self.col = col
        self.row = row
        self.size = size
        self.rect = pygame.Rect(col * size, row * size + offset_y, size, size)
        
       
        self.cell_type = "empty"
        
       
        self.scale = 1.0
        self.target_scale = 1.0

    def update(self, delta):
        if abs(self.scale - self.target_scale) > 0.01:
            self.scale += (self.target_scale - self.scale) * 0.2
        else:
            self.scale = self.target_scale

    def draw(self, screen, font):
        scaled_size = int(self.size * self.scale)
        draw_rect = self.rect.inflate(scaled_size - self.size, scaled_size - self.size)

        if self.cell_type == "empty":
            pygame.draw.rect(screen, (35, 35, 35), draw_rect, border_radius=3)
            pygame.draw.rect(screen, (25, 25, 25), draw_rect, 1)
        elif self.cell_type == "head":
            pygame.draw.rect(screen, (46, 204, 113), draw_rect, border_radius=6)
            eye_txt = font.render(":()", True, (255, 255, 255))
            screen.blit(eye_txt, eye_txt.get_rect(center=draw_rect.center))
        elif self.cell_type == "body":
            pygame.draw.rect(screen, (39, 174, 96), draw_rect, border_radius=4)
        elif self.cell_type == "food":
            pygame.draw.rect(screen, (231, 76, 60), draw_rect, border_radius=8)
            food_txt = font.render("()", True, (255, 255, 255))
            screen.blit(food_txt, food_txt.get_rect(center=draw_rect.center))


class Grid:
    def __init__(self, cols, rows, cell_size):
        self.cols = cols
        self.rows = rows
        self.cell_size = cell_size
        self.cells = [[Cell(c, r, cell_size) for r in range(rows)] for c in range(cols)]
        self.reset()

    def reset(self):
        # Posições iniciais da cobrinha
        self.snake = [(self.cols // 2, self.rows // 2), 
                      (self.cols // 2 - 1, self.rows // 2), 
                      (self.cols // 2 - 2, self.rows // 2)]
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        self.food = None
        self.score = 0
        self.game_over = False
        self.spawn_food()
        self.update_cells()

    def spawn_food(self):
        empty_positions = [(c, r) for c in range(self.cols) for r in range(self.rows) if (c, r) not in self.snake]
        if empty_positions:
            self.food = random.choice(empty_positions)
            # Animação ao gerar comida
            self.cells[self.food[0]][self.food[1]].scale = 0.2
            self.cells[self.food[0]][self.food[1]].target_scale = 1.0

    def set_direction(self, dx, dy):
        # Evita inversão direta de sentido
        if (dx, dy) != (-self.direction[0], -self.direction[1]):
            self.next_direction = (dx, dy)

    def move_snake(self):
        if self.game_over:
            return

        self.direction = self.next_direction
        head_c, head_r = self.snake[0]
        new_head = (head_c + self.direction[0], head_r + self.direction[1])

        # Colisão com as paredes
        if not (0 <= new_head[0] < self.cols and 0 <= new_head[1] < self.rows):
            self.game_over = True
            return

        # Colisão com o próprio corpo
        if new_head in self.snake:
            self.game_over = True
            return

        self.snake.insert(0, new_head)

        # Comer a fruta
        if new_head == self.food:
            self.score += 10
            # Animação de expansão na cabeça
            self.cells[new_head[0]][new_head[1]].scale = 1.3
            self.cells[new_head[0]][new_head[1]].target_scale = 1.0
            self.spawn_food()
        else:
            self.snake.pop()

        self.update_cells()

    def update_cells(self):
        for c in range(self.cols):
            for r in range(self.rows):
                self.cells[c][r].cell_type = "empty"

        for idx, (c, r) in enumerate(self.snake):
            self.cells[c][r].cell_type = "head" if idx == 0 else "body"

        if self.food:
            fc, fr = self.food
            self.cells[fc][fr].cell_type = "food"

    def update(self, delta):
        for col in self.cells:
            for cell in col:
                cell.update(delta)

    def draw(self, screen, font):
        for c in range(self.cols):
            for r in range(self.rows):
                self.cells[c][r].draw(screen, font)