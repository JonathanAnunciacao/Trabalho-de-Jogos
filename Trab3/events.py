import pygame

# Eventos para comunicação desacoplada entre objetos
EVENT_SHOOT = pygame.USEREVENT + 1
EVENT_SPAWN_ENEMY = pygame.USEREVENT + 2
EVENT_PLAYER_HIT = pygame.USEREVENT + 3
EVENT_ENEMY_DIED = pygame.USEREVENT + 4