import random
import math
from pygame import Rect
from config import COLS, ROWS, TILE_SIZE, HUD_HEIGHT, TOTAL_FASES


def gerar_labirinto(fase_atual):
    """Gera grade 2D (1 = parede, 0 = chão). Na Fase 10, esculpe uma arena central para o Boss."""
    grade = [[1 for _ in range(COLS)] for _ in range(ROWS)]

    def esculpir(cx, cy):
        grade[cy][cx] = 0
        direcoes = [(0, -2), (0, 2), (-2, 0), (2, 0)]
        random.shuffle(direcoes)
        for dx, dy in direcoes:
            nx, ny = cx + dx, cy + dy
            if 1 <= nx < COLS - 1 and 1 <= ny < ROWS - 1 and grade[ny][nx] == 1:
                grade[cy + dy // 2][cx + dx // 2] = 0
                esculpir(nx, ny)

    esculpir(1, 1)

    chance_abertura = max(0.14, 0.26 - (fase_atual * 0.01))
    for y in range(1, ROWS - 1):
        for x in range(1, COLS - 1):
            if grade[y][x] == 1 and random.random() < chance_abertura:
                if (grade[y][x - 1] == 0 and grade[y][x + 1] == 0) or (
                    grade[y - 1][x] == 0 and grade[y + 1][x] == 0
                ):
                    grade[y][x] = 0

    # Área segura inicial no canto superior esquerdo
    grade[1][1] = 0
    grade[1][2] = 0
    grade[2][1] = 0

    # Na Fase 10 (Chefão), abre uma arena no centro-direita com pilares estratégicos
    if fase_atual == TOTAL_FASES:
        for y in range(3, ROWS - 3):
            for x in range(6, COLS - 2):
                grade[y][x] = 0
        # Adiciona 4 pilares de cobertura dentro da arena do Boss
        for px, py in [(9, 5), (9, 8), (14, 5), (14, 8)]:
            grade[py][px] = 1

    paredes = []
    celulas_livres = []
    for y in range(ROWS):
        for x in range(COLS):
            px = x * TILE_SIZE
            py = HUD_HEIGHT + y * TILE_SIZE
            if grade[y][x] == 1:
                paredes.append(Rect(px, py, TILE_SIZE, TILE_SIZE))
            else:
                celulas_livres.append((px + TILE_SIZE // 2, py + TILE_SIZE // 2))

    return paredes, celulas_livres


def tem_linha_de_visao(p1, p2, paredes):
    """Verifica se existe parede bloqueando a visão entre p1 e p2."""
    x1, y1 = p1
    x2, y2 = p2
    dist = math.hypot(x2 - x1, y2 - y1)
    passos = max(1, int(dist // 15))
    for i in range(1, passos):
        t = i / passos
        px = x1 + (x2 - x1) * t
        py = y1 + (y2 - y1) * t
        for parede in paredes:
            if parede.collidepoint(px, py):
                return False
    return True