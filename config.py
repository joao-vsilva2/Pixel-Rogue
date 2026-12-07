import pgzero.loaders

# Configurações da Janela e Grade
TITLE = "Pixel Rogue: Labirinto das Sombras"
WIDTH = 800
HUD_HEIGHT = 80
HEIGHT = 560 + HUD_HEIGHT  # 640px total (mantém 14 linhas exatas de 40px)
TILE_SIZE = 40

COLS = WIDTH // TILE_SIZE
ROWS = (HEIGHT - HUD_HEIGHT) // TILE_SIZE

# Progressão e Salvamento
TOTAL_FASES = 10
SAVE_FILE = "progresso/save_pixel_rogue.json"

# Atributos das Entidades
HERO_SPEED = 145
DASH_SPEED = 420
ENEMY_SPEED = 65
BOSS_SPEED = 55
BULLET_SPEED = 380
BOSS_BULLET_SPEED = 230
ANIM_FRAME_RATE = 0.12


def carregar_sons():
    """Carrega os efeitos sonoros com fallback seguro caso os arquivos não existam."""
    sons = {"passos": None, "colisao": None, "coleta": None}
    try:
        sons["passos"] = pgzero.loaders.sounds.hero_walk
    except Exception:
        pass
    try:
        sons["colisao"] = pgzero.loaders.sounds.enemy_hit
    except Exception:
        pass
    try:
        sons["coleta"] = pgzero.loaders.sounds.coin
    except Exception:
        pass
    return sons