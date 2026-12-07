import random
import math
from pygame import Rect
from pgzero.actor import Actor
from config import (
    WIDTH, HEIGHT, HUD_HEIGHT, HERO_SPEED, DASH_SPEED,
    ENEMY_SPEED, BOSS_SPEED, BULLET_SPEED, BOSS_BULLET_SPEED, ANIM_FRAME_RATE
)
from maze import tem_linha_de_visao


class SpriteAnimado:
    def __init__(self, lista_imagem, pos, cor_fallback=(255, 255, 255), tamanho=(26, 26)):
        self.images = [f"{img}" for img in lista_imagem]
        self.image_index = 0
        self.last_update = 0
        self.cor_fallback = cor_fallback
        self.tem_imagem = True

        try:
            temp = Actor(self.images[0])
            self.width = min(temp.width, tamanho[0])
            self.height = min(temp.height, tamanho[1])
        except Exception:
            self.tem_imagem = False
            self.width, self.height = tamanho

        self.x = pos[0] - self.width // 2
        self.y = pos[1] - self.height // 2

    @property
    def imagem(self):
        return self.images[self.image_index]

    @property
    def rect(self):
        return Rect((self.x, self.y), (self.width, self.height))

    @property
    def centro(self):
        return (self.x + self.width / 2, self.y + self.height / 2)

    def atualizar_animacao(self, dt):
        self.last_update += dt
        if self.last_update > ANIM_FRAME_RATE:
            self.image_index = (self.image_index + 1) % len(self.images)
            self.last_update = 0

    def mover_com_colisao(self, dx, dy, velocidade, dt, paredes):
        self.x += dx * velocidade * dt
        self.x = max(0, min(WIDTH - self.width, self.x))
        r = self.rect
        for parede in paredes:
            if r.colliderect(parede):
                if dx > 0:
                    self.x = parede.left - self.width
                elif dx < 0:
                    self.x = parede.right
                r = self.rect

        # Impede qualquer entidade de entrar na faixa superior (HUD_HEIGHT)
        self.y += dy * velocidade * dt
        self.y = max(HUD_HEIGHT, min(HEIGHT - self.height, self.y))
        r = self.rect
        for parede in paredes:
            if r.colliderect(parede):
                if dy > 0:
                    self.y = parede.top - self.height
                elif dy < 0:
                    self.y = parede.bottom
                r = self.rect

    def draw(self, screen):
        if self.tem_imagem:
            screen.blit(self.imagem, (self.x, self.y))
        else:
            screen.draw.filled_rect(self.rect, self.cor_fallback)
            screen.draw.rect(self.rect, (255, 255, 255))


class Hero(SpriteAnimado):
    def __init__(self, pos):
        super().__init__([f'hero_walk_{i}' for i in range(4)], pos, (50, 200, 255), tamanho=(26, 26))
        self.vidas = 3
        self.invencivel_timer = 0
        self.passo_timer = 0

        self.dash_timer = 0
        self.dash_cooldown = 0
        self.ataque_cooldown = 0
        self.ultima_dir = (1.0, 0.0)

    def ativar_dash(self):
        if self.dash_cooldown <= 0 and self.dash_timer <= 0:
            self.dash_timer = 0.16
            self.dash_cooldown = 1.4

    def atirar(self, alvo_pos=None):
        if self.ataque_cooldown > 0:
            return None
        self.ataque_cooldown = 0.30
        hx, hy = self.centro

        if alvo_pos is not None:
            dx = alvo_pos[0] - hx
            dy = alvo_pos[1] - hy
            dist = math.hypot(dx, dy)
            dir_tiro = (dx / dist, dy / dist) if dist > 0 else self.ultima_dir
        else:
            dir_tiro = self.ultima_dir

        return Projetil((hx, hy), dir_tiro, dono="heroi")

    def update(self, dx, dy, dt, paredes, som_ativo=False, som_passos=None):
        if self.invencivel_timer > 0:
            self.invencivel_timer -= dt
        if self.dash_cooldown > 0:
            self.dash_cooldown -= dt
        if self.ataque_cooldown > 0:
            self.ataque_cooldown -= dt

        if dx != 0 and dy != 0:
            dx *= 0.7071
            dy *= 0.7071

        if dx != 0 or dy != 0:
            self.ultima_dir = (dx, dy)

        if self.dash_timer > 0:
            self.dash_timer -= dt
            vel = DASH_SPEED
            move_x, move_y = self.ultima_dir
        else:
            vel = HERO_SPEED
            move_x, move_y = dx, dy

        self.mover_com_colisao(move_x, move_y, vel, dt, paredes)

        if move_x != 0 or move_y != 0:
            self.atualizar_animacao(dt)
            self.passo_timer += dt
            if self.passo_timer >= 0.3:
                self.passo_timer = 0
                if som_ativo and som_passos:
                    som_passos.play()

    def draw(self, screen):
        if self.invencivel_timer > 0 and int(self.invencivel_timer * 15) % 2 == 0:
            return
        super().draw(screen)


class Enemy(SpriteAnimado):
    def __init__(self, pos, velocidade_extra=0, vida_extra=0):
        super().__init__([f'enemy_idle_{i}' for i in range(4)], pos, (220, 60, 60), tamanho=(26, 26))
        self.move_timer = 0
        self.dir = random.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
        self.speed = ENEMY_SPEED + velocidade_extra
        self.raio_visao = 200
        self.perseguindo = False
        self.vida_max = 2 + vida_extra
        self.vida = self.vida_max

    def update(self, dt, heroi_pos, paredes):
        hx, hy = heroi_pos
        ex, ey = self.centro
        dist = math.hypot(hx - ex, hy - ey)

        if dist < self.raio_visao and tem_linha_de_visao((ex, ey), (hx, hy), paredes):
            self.perseguindo = True
            if dist > 0:
                self.dir = ((hx - ex) / dist, (hy - ey) / dist)
        else:
            self.perseguindo = False
            self.move_timer += dt
            if self.move_timer > random.uniform(0.8, 1.8):
                self.dir = random.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
                self.move_timer = 0

        vel_atual = self.speed * (1.3 if self.perseguindo else 1.0)
        antigo_x, antigo_y = self.x, self.y
        self.mover_com_colisao(self.dir[0], self.dir[1], vel_atual, dt, paredes)

        if not self.perseguindo and abs(self.x - antigo_x) < 0.05 and abs(self.y - antigo_y) < 0.05:
            self.dir = random.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])

        self.atualizar_animacao(dt)

    def draw(self, screen):
        super().draw(screen)
        if self.vida < self.vida_max:
            proporcao = max(0.1, self.vida / self.vida_max)
            screen.draw.filled_rect(
                Rect((self.x, self.y - 6), (int(self.width * proporcao), 3)), (255, 80, 80)
            )
        if self.perseguindo:
            screen.draw.text("!", center=(self.x + self.width // 2, self.y - 12), fontsize=22, color="yellow")


class Boss(SpriteAnimado):
    """Chefão exclusivo da Fase 10: Senhor das Sombras."""
    def __init__(self, pos):
        super().__init__([f'enemy_idle_{i}' for i in range(4)], pos, (160, 30, 210), tamanho=(48, 48))
        # Força visual imponente de chefão (52x52)
        self.width = 52
        self.height = 52
        self.x = pos[0] - self.width // 2
        self.y = pos[1] - self.height // 2

        self.vida_max = 25
        self.vida = self.vida_max
        self.speed = BOSS_SPEED
        self.ataque_timer = 1.5
        self.dash_timer = 0
        self.dir = (0, 1)
        self.hit_flash = 0

    @property
    def enfurecido(self):
        return self.vida <= self.vida_max // 2

    def update(self, dt, heroi_pos, paredes):
        novos_projeteis = []
        if self.hit_flash > 0:
            self.hit_flash -= dt

        hx, hy = heroi_pos
        bx, by = self.centro
        dx = hx - bx
        dy = hy - by
        dist = math.hypot(dx, dy)

        if dist > 0:
            self.dir = (dx / dist, dy / dist)

        vel_atual = self.speed * (1.45 if self.enfurecido else 1.0)
        self.mover_com_colisao(self.dir[0], self.dir[1], vel_atual, dt, paredes)
        self.atualizar_animacao(dt)

        # Ataque à distância em leque
        self.ataque_timer -= dt
        if self.ataque_timer <= 0:
            self.ataque_timer = 1.5 if self.enfurecido else 2.2
            angulo_base = math.atan2(dy, dx)
            angulos = [-0.4, -0.2, 0.0, 0.2, 0.4] if self.enfurecido else [-0.25, 0.0, 0.25]

            for offset in angulos:
                ang = angulo_base + offset
                p_dir = (math.cos(ang), math.sin(ang))
                novos_projeteis.append(Projetil((bx, by), p_dir, dono="boss"))

        return novos_projeteis

    def draw(self, screen):
        cor_corpo = (255, 255, 255) if self.hit_flash > 0 else ((220, 20, 90) if self.enfurecido else (145, 30, 200))
        cor_borda = (255, 215, 0) if self.enfurecido else (255, 100, 255)

        screen.draw.filled_rect(self.rect, cor_corpo)
        screen.draw.rect(self.rect, cor_borda)
        # Olhos brilhantes do Boss
        olho_y = self.y + 18
        screen.draw.filled_circle((self.x + 16, olho_y), 5, "yellow")
        screen.draw.filled_circle((self.x + 36, olho_y), 5, "yellow")

    def draw_barra_vida(self, screen):
        """Desenha a barra de vida do Chefão no topo da arena."""
        largura_barra = 420
        altura_barra = 16
        bx = (WIDTH - largura_barra) // 2
        by = HUD_HEIGHT + 12

        screen.draw.filled_rect(Rect((bx - 2, by - 2), (largura_barra + 4, altura_barra + 4)), (15, 15, 22))
        proporcao = max(0.0, self.vida / self.vida_max)
        cor_vida = (255, 50, 80) if self.enfurecido else (180, 50, 240)
        screen.draw.filled_rect(Rect((bx, by), (int(largura_barra * proporcao), altura_barra)), cor_vida)
        screen.draw.rect(Rect((bx - 2, by - 2), (largura_barra + 4, altura_barra + 4)), "gold")

        titulo = "SENHOR DAS SOMBRAS (FÚRIA!)" if self.enfurecido else "SENHOR DAS SOMBRAS"
        screen.draw.text(
            f"{titulo}  [{self.vida}/{self.vida_max}]",
            center=(WIDTH // 2, by + altura_barra // 2),
            fontsize=16,
            color="white",
        )


class Projetil:
    def __init__(self, pos, direcao, dono="heroi"):
        self.x, self.y = pos
        self.dx, self.dy = direcao
        self.dono = dono  # "heroi" ou "boss"
        self.raio = 5 if dono == "heroi" else 7
        self.velocidade = BULLET_SPEED if dono == "heroi" else BOSS_BULLET_SPEED
        self.ativo = True

    @property
    def rect(self):
        return Rect((self.x - self.raio, self.y - self.raio), (self.raio * 2, self.raio * 2))

    def update(self, dt, paredes):
        self.x += self.dx * self.velocidade * dt
        self.y += self.dy * self.velocidade * dt
        if self.y <= HUD_HEIGHT + self.raio or self.y >= HEIGHT or self.x <= 0 or self.x >= WIDTH:
            self.ativo = False
            return
        r = self.rect
        for parede in paredes:
            if r.colliderect(parede):
                self.ativo = False
                break

    def draw(self, screen):
        if self.dono == "heroi":
            screen.draw.filled_circle((self.x, self.y), self.raio + 2, (0, 180, 255))
            screen.draw.filled_circle((self.x, self.y), self.raio - 1, (255, 255, 255))
        else:
            screen.draw.filled_circle((self.x, self.y), self.raio + 2, (200, 30, 120))
            screen.draw.filled_circle((self.x, self.y), self.raio - 2, (255, 200, 80))


class Particula:
    def __init__(self, pos, cor):
        self.x, self.y = pos
        ang = random.uniform(0, math.pi * 2)
        vel = random.uniform(40, 140)
        self.dx = math.cos(ang) * vel
        self.dy = math.sin(ang) * vel
        self.vida = random.uniform(0.2, 0.45)
        self.cor = cor

    def update(self, dt):
        self.x += self.dx * dt
        self.y += self.dy * dt
        self.vida -= dt

    def draw(self, screen):
        if self.vida > 0 and self.y > HUD_HEIGHT:
            screen.draw.filled_circle((self.x, self.y), 3, self.cor)


class Item:
    def __init__(self, pos, tipo="gema"):
        self.x, self.y = pos
        self.tipo = tipo  # "gema", "vida" ou "portal"
        self.raio = 10 if tipo != "portal" else 16
        self.pulso = random.uniform(0, math.pi * 2)

    @property
    def rect(self):
        return Rect((self.x - self.raio, self.y - self.raio), (self.raio * 2, self.raio * 2))

    def update(self, dt):
        self.pulso += dt * 5

    def draw(self, screen):
        offset = math.sin(self.pulso) * 2.5
        if self.tipo == "gema":
            screen.draw.filled_circle((self.x, self.y + offset), self.raio, (255, 215, 0))
            screen.draw.circle((self.x, self.y + offset), self.raio, (255, 255, 255))
        elif self.tipo == "vida":
            screen.draw.filled_circle((self.x, self.y + offset), self.raio, (50, 220, 100))
            screen.draw.text("+", center=(self.x, self.y + offset), fontsize=20, color="white")
        elif self.tipo == "portal":
            r = self.raio + offset
            screen.draw.filled_circle((self.x, self.y), r, (138, 43, 226))
            screen.draw.circle((self.x, self.y), r + 3, (0, 255, 255))