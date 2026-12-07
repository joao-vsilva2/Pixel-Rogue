import pgzrun
import random
import math
from pygame import Rect, Surface, SRCALPHA, draw as pygame_draw

from config import TITLE, WIDTH, HEIGHT, HUD_HEIGHT, TILE_SIZE, TOTAL_FASES, carregar_sons
from save_manager import SaveManager
from maze import gerar_labirinto
from entities import Hero, Enemy, Boss, Item, Particula

# Inicializa gerenciador de save e sons
save_mgr = SaveManager()
sons = carregar_sons()

# Estados: "menu" / "selecionar_fase" / "comandos" / "jogando" / "fase_concluida" / "vitoria" / "game_over"
inicio_jogo = "menu"
som_ativo = True
modo_sombras = True

# Variáveis da partida
nivel = 1
pontuacao = 0
estrelas_ganhas_na_fase = 0
inimigos_totais_fase = 0

# Entidades ativas
heroi = None
boss = None
paredes = []
celulas_livres = []
inimigos = []
itens = []
projeteis = []
particulas = []
portal = None


def criar_explosao(pos, cor, qtd=10):
    for _ in range(qtd):
        particulas.append(Particula(pos, cor))


def iniciar_fase(numero_fase, resetar_pontos=False):
    global heroi, boss, paredes, celulas_livres, inimigos, itens, projeteis, particulas, portal
    global nivel, pontuacao, inimigos_totais_fase

    nivel = max(1, min(TOTAL_FASES, numero_fase))
    if resetar_pontos:
        pontuacao = 0

    paredes, celulas_livres = gerar_labirinto(nivel)
    projeteis = []
    particulas = []
    portal = None
    boss = None

    spawn_heroi = (TILE_SIZE + TILE_SIZE // 2, HUD_HEIGHT + TILE_SIZE + TILE_SIZE // 2)
    heroi = Hero(spawn_heroi)
    heroi.invencivel_timer = 1.2

    candidatos = [
        c for c in celulas_livres
        if math.hypot(c[0] - spawn_heroi[0], c[1] - spawn_heroi[1]) > 140
    ]
    random.shuffle(candidatos)

    if nivel == TOTAL_FASES:
        # Fase 10: Batalha contra o Chefão na arena central + escolta menor
        pos_boss = (WIDTH // 2 + 120, HUD_HEIGHT + (HEIGHT - HUD_HEIGHT) // 2)
        boss = Boss(pos_boss)

        qtd_inimigos = 4
        inimigos = [Enemy(candidatos.pop(), velocidade_extra=20, vida_extra=0) for _ in range(qtd_inimigos) if candidatos]
        inimigos_totais_fase = len(inimigos) + 1  # Inclui o Boss na contagem

        qtd_gemas = 6
        itens = [Item(candidatos.pop(), "gema") for _ in range(qtd_gemas) if candidatos]
        # Garante 2 poções de vida extras na arena do Chefão
        for _ in range(2):
            if candidatos:
                itens.append(Item(candidatos.pop(), "vida"))
    else:
        qtd_inimigos = min(len(candidatos) // 2, 3 + nivel * 2)
        vel_extra = (nivel - 1) * 5
        vida_extra = 1 if nivel >= 6 else 0
        inimigos = [Enemy(candidatos.pop(), vel_extra, vida_extra) for _ in range(qtd_inimigos) if candidatos]
        inimigos_totais_fase = len(inimigos)

        qtd_gemas = min(len(candidatos), 3 + nivel)
        itens = [Item(candidatos.pop(), "gema") for _ in range(qtd_gemas) if candidatos]

        if candidatos and random.random() < 0.5:
            itens.append(Item(candidatos.pop(), "vida"))


def calcular_estrelas():
    boss_vivo = 1 if (boss is not None and boss.vida > 0) else 0
    inimigos_restantes = len(inimigos) + boss_vivo
    derrotados = max(0, inimigos_totais_fase - inimigos_restantes)
    taxa_abate = (derrotados / inimigos_totais_fase) if inimigos_totais_fase > 0 else 1.0

    if heroi.vidas == 3 and inimigos_restantes == 0:
        return 3
    elif heroi.vidas >= 2 or taxa_abate >= 0.5:
        return 2
    return 1


def concluir_fase():
    global inicio_jogo, estrelas_ganhas_na_fase, pontuacao

    estrelas_ganhas_na_fase = calcular_estrelas()
    pontuacao += 200 + (estrelas_ganhas_na_fase * 100)
    save_mgr.registrar_conclusao_fase(nivel, estrelas_ganhas_na_fase, pontuacao)

    if nivel >= TOTAL_FASES:
        inicio_jogo = "vitoria"
    else:
        inicio_jogo = "fase_concluida"


iniciar_fase(1, resetar_pontos=True)

# Botões da Interface
botao_inicio = Rect(275, 205, 250, 48)
botao_fases = Rect(275, 265, 250, 48)
botao_som = Rect(275, 325, 250, 48)
botao_sombras = Rect(275, 385, 250, 48)
botao_sair = Rect(275, 445, 250, 48)

botao_menu_hud = Rect(WIDTH - 102, 7, 90, 28)
botao_comecar_partida = Rect(260, 520, 280, 52)
botao_voltar_menu = Rect(300, 540, 200, 48)
botao_proxima_fase = Rect(250, 430, 300, 52)


def obter_botoes_fases():
    botoes = []
    largura_card = 128
    altura_card = 135
    espaco_x = 18
    espaco_y = 22
    inicio_x = (WIDTH - (5 * largura_card + 4 * espaco_x)) // 2
    inicio_y = 165

    for idx in range(TOTAL_FASES):
        col = idx % 5
        lin = idx // 5
        x = inicio_x + col * (largura_card + espaco_x)
        y = inicio_y + lin * (altura_card + espaco_y)
        botoes.append((idx + 1, Rect(x, y, largura_card, altura_card)))
    return botoes


def on_mouse_down(pos, button):
    global inicio_jogo, som_ativo, modo_sombras

    if inicio_jogo == "menu":
        if botao_inicio.collidepoint(pos):
            iniciar_fase(save_mgr.fase_desbloqueada, resetar_pontos=True)
            inicio_jogo = "comandos"
        elif botao_fases.collidepoint(pos):
            inicio_jogo = "selecionar_fase"
        elif botao_som.collidepoint(pos):
            som_ativo = not som_ativo
            try:
                music.unpause() if som_ativo else music.pause()
            except Exception:
                pass
        elif botao_sombras.collidepoint(pos):
            modo_sombras = not modo_sombras
        elif botao_sair.collidepoint(pos):
            exit()

    elif inicio_jogo == "selecionar_fase":
        if botao_voltar_menu.collidepoint(pos):
            inicio_jogo = "menu"
            return
        for num_fase, rect_fase in obter_botoes_fases():
            if rect_fase.collidepoint(pos) and num_fase <= save_mgr.fase_desbloqueada:
                iniciar_fase(num_fase, resetar_pontos=True)
                inicio_jogo = "comandos"
                return

    elif inicio_jogo == "comandos":
        if botao_comecar_partida.collidepoint(pos):
            inicio_jogo = "jogando"

    elif inicio_jogo == "jogando":
        if botao_menu_hud.collidepoint(pos):
            save_mgr.salvar(pontuacao)
            inicio_jogo = "menu"
            return

        if button == mouse.LEFT and pos[1] > HUD_HEIGHT:
            proj = heroi.atirar(alvo_pos=pos)
            if proj:
                projeteis.append(proj)

    elif inicio_jogo == "fase_concluida":
        if botao_proxima_fase.collidepoint(pos):
            iniciar_fase(nivel + 1, resetar_pontos=False)
            inicio_jogo = "jogando"
        elif botao_voltar_menu.collidepoint(pos):
            inicio_jogo = "menu"

    elif inicio_jogo in ("vitoria", "game_over"):
        if botao_voltar_menu.collidepoint(pos):
            inicio_jogo = "menu"


def on_key_down(key):
    global inicio_jogo, som_ativo, modo_sombras

    if inicio_jogo == "comandos":
        if key in (keys.SPACE, keys.RETURN):
            inicio_jogo = "jogando"
        elif key == keys.ESCAPE:
            inicio_jogo = "menu"

    elif inicio_jogo == "selecionar_fase":
        if key == keys.ESCAPE:
            inicio_jogo = "menu"

    elif inicio_jogo == "jogando":
        if key == keys.SPACE:
            heroi.ativar_dash()
        elif key == keys.Z:
            proj = heroi.atirar()
            if proj:
                projeteis.append(proj)
        elif key == keys.L:
            modo_sombras = not modo_sombras
        elif key == keys.M:
            som_ativo = not som_ativo
            try:
                music.unpause() if som_ativo else music.pause()
            except Exception:
                pass
        elif key == keys.ESCAPE:
            save_mgr.salvar(pontuacao)
            inicio_jogo = "menu"

    elif inicio_jogo == "fase_concluida":
        if key in (keys.SPACE, keys.RETURN):
            iniciar_fase(nivel + 1, resetar_pontos=False)
            inicio_jogo = "jogando"

    elif inicio_jogo in ("game_over", "vitoria"):
        if key == keys.SPACE:
            iniciar_fase(nivel if inicio_jogo == "game_over" else 1, resetar_pontos=True)
            inicio_jogo = "jogando"


def causar_dano_heroi():
    global inicio_jogo
    if heroi.invencivel_timer > 0:
        return
    if som_ativo and sons["colisao"]:
        sons["colisao"].play()
    heroi.vidas -= 1
    heroi.invencivel_timer = 1.5
    criar_explosao(heroi.centro, (255, 50, 50), qtd=12)
    if heroi.vidas <= 0:
        save_mgr.salvar(pontuacao)
        inicio_jogo = "game_over"


def update(dt):
    global inicio_jogo, pontuacao, portal, boss

    if inicio_jogo in ("menu", "comandos", "selecionar_fase"):
        try:
            if som_ativo and not music.is_playing("som de fundo"):
                music.play("som de fundo")
        except Exception:
            pass

    elif inicio_jogo == "jogando":
        dx = (keyboard.RIGHT or keyboard.D) - (keyboard.LEFT or keyboard.A)
        dy = (keyboard.DOWN or keyboard.S) - (keyboard.UP or keyboard.W)
        heroi.update(dx, dy, dt, paredes, som_ativo, sons["passos"])

        # Atualiza projéteis (do herói e do chefão)
        for proj in projeteis[:]:
            proj.update(dt, paredes)
            if not proj.ativo:
                cor_p = (0, 200, 255) if proj.dono == "heroi" else (220, 50, 150)
                criar_explosao((proj.x, proj.y), cor_p, qtd=5)
                projeteis.remove(proj)
                continue

            if proj.dono == "heroi":
                acertou = False
                for inimigo in inimigos[:]:
                    if proj.rect.colliderect(inimigo.rect):
                        inimigo.vida -= 1
                        criar_explosao((proj.x, proj.y), (255, 200, 50), qtd=8)
                        if som_ativo and sons["colisao"]:
                            sons["colisao"].play()
                        if inimigo.vida <= 0:
                            pontuacao += 150 * nivel
                            criar_explosao(inimigo.centro, (255, 70, 70), qtd=16)
                            inimigos.remove(inimigo)
                        acertou = True
                        break

                if not acertou and boss is not None and proj.rect.colliderect(boss.rect):
                    boss.vida -= 1
                    boss.hit_flash = 0.1
                    criar_explosao((proj.x, proj.y), (255, 100, 255), qtd=10)
                    if som_ativo and sons["colisao"]:
                        sons["colisao"].play()
                    if boss.vida <= 0:
                        pontuacao += 1500
                        criar_explosao(boss.centro, (255, 215, 0), qtd=35)
                        boss = None
                    acertou = True

                if acertou and proj in projeteis:
                    projeteis.remove(proj)

            elif proj.dono == "boss":
                if proj.rect.colliderect(heroi.rect):
                    causar_dano_heroi()
                    if proj in projeteis:
                        projeteis.remove(proj)

        for p in particulas[:]:
            p.update(dt)
            if p.vida <= 0:
                particulas.remove(p)

        for item in itens[:]:
            item.update(dt)
            if heroi.rect.colliderect(item.rect):
                if som_ativo and sons["coleta"]:
                    sons["coleta"].play()
                if item.tipo == "gema":
                    pontuacao += 100 * nivel
                    criar_explosao((item.x, item.y), (255, 215, 0), qtd=10)
                elif item.tipo == "vida":
                    heroi.vidas = min(3, heroi.vidas + 1)
                    pontuacao += 50
                    criar_explosao((item.x, item.y), (50, 220, 100), qtd=10)
                itens.remove(item)

        # Abre o portal quando todas as gemas forem coletadas E o Boss (se houver) estiver derrotado
        gemas_restantes = [i for i in itens if i.tipo == "gema"]
        if len(gemas_restantes) == 0 and boss is None and portal is None:
            longe = [
                c for c in celulas_livres
                if math.hypot(c[0] - heroi.centro[0], c[1] - heroi.centro[1]) > 120
            ]
            pos_portal = random.choice(longe) if longe else random.choice(celulas_livres)
            portal = Item(pos_portal, "portal")

        if portal:
            portal.update(dt)
            if heroi.rect.colliderect(portal.rect):
                concluir_fase()
                return

        # Atualiza inimigos comuns
        for inimigo in inimigos:
            inimigo.update(dt, heroi.centro, paredes)
            if heroi.rect.colliderect(inimigo.rect):
                causar_dano_heroi()

        # Atualiza Chefão da Fase 10
        if boss is not None:
            tiros_boss = boss.update(dt, heroi.centro, paredes)
            projeteis.extend(tiros_boss)
            if heroi.rect.colliderect(boss.rect):
                causar_dano_heroi()


def desenhar_paredes():
    for parede in paredes:
        screen.draw.filled_rect(parede, (55, 60, 75))
        screen.draw.filled_rect(Rect(parede.x, parede.y, TILE_SIZE, 5), (85, 92, 115))
        screen.draw.rect(parede, (35, 38, 48))


def desenhar_sombra_lanterna():
    sombra = Surface((WIDTH, HEIGHT - HUD_HEIGHT), SRCALPHA)
    sombra.fill((5, 5, 15, 225))
    hx = int(heroi.centro[0])
    hy = int(heroi.centro[1] - HUD_HEIGHT)
    # Na Fase 10 a lanterna tem alcance um pouco maior para enxergar os projéteis do Boss
    raio_luz = 175 if nivel == TOTAL_FASES else 135
    pygame_draw.circle(sombra, (0, 0, 0, 0), (hx, hy), raio_luz)
    pygame_draw.circle(sombra, (0, 0, 0, 120), (hx, hy), raio_luz + 30, 30)
    screen.blit(sombra, (0, HUD_HEIGHT))


def desenhar_hud_e_comandos():
    screen.draw.filled_rect(Rect((0, 0), (WIDTH, HUD_HEIGHT)), (18, 20, 30))
    screen.draw.line((0, 41), (WIDTH, 41), (45, 55, 80))
    screen.draw.filled_rect(Rect((0, HUD_HEIGHT - 3), (WIDTH, 3)), (70, 130, 180))

    # LINHA 1: Todos os comandos possíveis + Botão MENU
    comandos_barra = (
        "[WASD/Setas] Mover  |  [Clique/Z] Atirar  |  "
        "[SPACE] Dash  |  [L] Luz  |  [M] Som"
    )
    screen.draw.text(comandos_barra, midleft=(14, 21), fontsize=17, color=(190, 215, 245))

    screen.draw.filled_rect(botao_menu_hud, (70, 130, 180))
    screen.draw.rect(botao_menu_hud, (255, 255, 255))
    screen.draw.text("MENU", center=botao_menu_hud.center, fontsize=19, color="white")

    # LINHA 2: Status da partida
    coracoes = "♥ " * heroi.vidas + "♡ " * (3 - heroi.vidas)
    screen.draw.text(f"Vidas: {coracoes}", (14, 51), fontsize=22, color=(255, 80, 80))
    screen.draw.text(f"Fase: {nivel}/{TOTAL_FASES}", (215, 51), fontsize=22, color="cyan")
    screen.draw.text(f"Pontos: {pontuacao}", (375, 51), fontsize=22, color="gold")

    dash_txt = "Dash: PRONTO" if heroi.dash_cooldown <= 0 else f"Dash: {heroi.dash_cooldown:.1f}s"
    dash_cor = "lightgreen" if heroi.dash_cooldown <= 0 else "gray"
    screen.draw.text(dash_txt, (585, 51), fontsize=21, color=dash_cor)


def formatar_estrelas(qtd):
    return "★ " * qtd + "☆ " * (3 - qtd)


def desenhar_tela_selecionar_fase():
    screen.draw.text("SELECIONAR FASE (1 A 10)", center=(WIDTH // 2, 65), fontsize=40, color="gold")
    screen.draw.text(
        f"Progresso Salvo: {save_mgr.total_estrelas} / {TOTAL_FASES * 3} Estrelas  |  Recorde: {save_mgr.recorde}",
        center=(WIDTH // 2, 112),
        fontsize=22,
        color="lightgray",
    )

    for num_fase, rect_fase in obter_botoes_fases():
        desbloqueada = num_fase <= save_mgr.fase_desbloqueada
        estrelas = save_mgr.estrelas_da_fase(num_fase)

        if desbloqueada:
            cor_fundo = (85, 35, 95) if num_fase == TOTAL_FASES else ((45, 75, 115) if estrelas > 0 else (35, 45, 65))
            cor_borda = (255, 215, 0) if estrelas == 3 else (100, 170, 230)
            screen.draw.filled_rect(rect_fase, cor_fundo)
            screen.draw.rect(rect_fase, cor_borda)

            titulo_card = "FASE 10 (BOSS)" if num_fase == TOTAL_FASES else f"FASE {num_fase}"
            screen.draw.text(titulo_card, center=(rect_fase.centerx, rect_fase.y + 32), fontsize=20 if num_fase == 10 else 24, color="white")
            screen.draw.text(
                formatar_estrelas(estrelas).strip(),
                center=(rect_fase.centerx, rect_fase.y + 72),
                fontsize=24,
                color="gold" if estrelas > 0 else "gray",
            )
            screen.draw.text("JOGAR", center=(rect_fase.centerx, rect_fase.y + 108), fontsize=18, color="lightgreen")
        else:
            screen.draw.filled_rect(rect_fase, (25, 27, 35))
            screen.draw.rect(rect_fase, (60, 65, 80))
            screen.draw.text(f"FASE {num_fase}", center=(rect_fase.centerx, rect_fase.y + 35), fontsize=22, color="gray")
            screen.draw.text("BLOQUEADA", center=(rect_fase.centerx, rect_fase.y + 82), fontsize=18, color=(150, 70, 70))

    screen.draw.filled_rect(botao_voltar_menu, (180, 70, 70))
    screen.draw.text("Voltar ao Menu", center=botao_voltar_menu.center, fontsize=24, color="white")


def desenhar_tela_comandos():
    titulo_fase = f"FASE {nivel} (CHEFÃO FINAL) - COMANDOS" if nivel == TOTAL_FASES else f"FASE {nivel} - GUIA DE COMANDOS"
    screen.draw.text(titulo_fase, center=(WIDTH // 2, 75), fontsize=36, color="gold")

    caixa = Rect(110, 125, 580, 365)
    screen.draw.filled_rect(caixa, (30, 34, 48))
    screen.draw.rect(caixa, (70, 130, 180))

    lista_comandos = [
        ("W, A, S, D  ou  Setas", "Mover o herói pelo labirinto", "cyan"),
        ("Clique Esquerdo ou Z", "Disparar magia (mira no mouse ou direção atual)", "lightblue"),
        ("SPACE (Espaço)", "Ativar Dash (esquiva rápida com recarga)", "lightgreen"),
        ("Tecla L", "Ligar / Desligar o efeito de lanterna (escuridão)", "yellow"),
        ("Tecla M", "Ativar / Silenciar os sons e a música", "orange"),
        ("Botão MENU ou ESC", "Salvar e voltar ao Menu Principal", "lightgray"),
    ]

    y_pos = 152
    for tecla, descricao, cor in lista_comandos:
        screen.draw.text(f"• {tecla}:", (140, y_pos), fontsize=23, color=cor)
        screen.draw.text(descricao, (365, y_pos + 2), fontsize=20, color="white")
        y_pos += 42

    screen.draw.line((135, 412), (665, 412), (70, 130, 180))
    screen.draw.text(
        "DICA PARA 3 ESTRELAS: Vença com 3 vidas cheias e elimine todos os monstros!",
        center=(WIDTH // 2, 442),
        fontsize=19,
        color="gold",
    )
    objetivo_txt = (
        "Derrote o Senhor das Sombras e colete todas as gemas para abrir o portal!"
        if nivel == TOTAL_FASES
        else "Colete todas as gemas douradas para abrir o portal roxo."
    )
    screen.draw.text(objetivo_txt, center=(WIDTH // 2, 468), fontsize=18, color="lightgray")

    screen.draw.filled_rect(botao_comecar_partida, (46, 160, 90))
    screen.draw.rect(botao_comecar_partida, (255, 255, 255))
    screen.draw.text("COMEÇAR FASE [SPACE]", center=botao_comecar_partida.center, fontsize=24, color="white")


def draw():
    screen.clear()
    screen.fill((22, 24, 32))

    if inicio_jogo == "menu":
        screen.draw.text(TITLE, center=(WIDTH // 2, 95), fontsize=44, color="gold")
        screen.draw.text(
            f"Fase Atual: {save_mgr.fase_desbloqueada}/{TOTAL_FASES}   |   Estrelas: {save_mgr.total_estrelas}/{TOTAL_FASES * 3} ★",
            center=(WIDTH // 2, 152),
            fontsize=22,
            color="cyan",
        )

        texto_jogar = f"Continuar (Fase {save_mgr.fase_desbloqueada})" if save_mgr.fase_desbloqueada > 1 else "Iniciar Jogo"
        screen.draw.filled_rect(botao_inicio, (46, 160, 90))
        screen.draw.text(texto_jogar, center=botao_inicio.center, fontsize=25, color="white")

        screen.draw.filled_rect(botao_fases, (70, 130, 180))
        screen.draw.text("Selecionar Fase (1-10)", center=botao_fases.center, fontsize=24, color="white")

        screen.draw.filled_rect(botao_som, (70, 130, 180))
        screen.draw.text(f"Som: {'On' if som_ativo else 'Off'}", center=botao_som.center, fontsize=25, color="white")

        screen.draw.filled_rect(botao_sombras, (70, 130, 180))
        screen.draw.text(f"Escuridão: {'On' if modo_sombras else 'Off'}", center=botao_sombras.center, fontsize=25, color="white")

        screen.draw.filled_rect(botao_sair, (180, 70, 70))
        screen.draw.text("Sair", center=botao_sair.center, fontsize=25, color="white")

    elif inicio_jogo == "selecionar_fase":
        desenhar_tela_selecionar_fase()

    elif inicio_jogo == "comandos":
        desenhar_tela_comandos()

    elif inicio_jogo == "jogando":
        desenhar_paredes()

        for item in itens:
            item.draw(screen)
        if portal:
            portal.draw(screen)

        heroi.draw(screen)
        for enemy in inimigos:
            enemy.draw(screen)
        if boss is not None:
            boss.draw(screen)

        for proj in projeteis:
            proj.draw(screen)
        for p in particulas:
            p.draw(screen)

        if modo_sombras:
            desenhar_sombra_lanterna()

        desenhar_hud_e_comandos()

        if boss is not None:
            boss.draw_barra_vida(screen)

        if portal:
            screen.draw.text("PORTAL ABERTO!", center=(WIDTH // 2, HUD_HEIGHT + 22), fontsize=24, color="cyan")

    elif inicio_jogo == "fase_concluida":
        screen.draw.text(f"FASE {nivel} CONCLUÍDA!", center=(WIDTH // 2, 140), fontsize=52, color="lightgreen")
        screen.draw.text(
            formatar_estrelas(estrelas_ganhas_na_fase),
            center=(WIDTH // 2, 235),
            fontsize=64,
            color="gold",
        )
        screen.draw.text(
            f"Você conquistou {estrelas_ganhas_na_fase} de 3 estrelas! (Progresso Salvo)",
            center=(WIDTH // 2, 310),
            fontsize=24,
            color="white",
        )
        screen.draw.text(f"Pontuação Atual: {pontuacao}", center=(WIDTH // 2, 355), fontsize=26, color="cyan")

        screen.draw.filled_rect(botao_proxima_fase, (46, 160, 90))
        screen.draw.rect(botao_proxima_fase, (255, 255, 255))
        screen.draw.text(f"PRÓXIMA FASE ({nivel + 1}) [SPACE]", center=botao_proxima_fase.center, fontsize=23, color="white")

        screen.draw.filled_rect(botao_voltar_menu, (70, 130, 180))
        screen.draw.text("Menu Principal", center=botao_voltar_menu.center, fontsize=23, color="white")

    elif inicio_jogo == "vitoria":
        screen.draw.text("PARABÉNS! JOGO ZERADO!", center=(WIDTH // 2, 130), fontsize=50, color="gold")
        screen.draw.text(
            formatar_estrelas(estrelas_ganhas_na_fase),
            center=(WIDTH // 2, 215),
            fontsize=60,
            color="gold",
        )
        screen.draw.text(
            f"O Senhor das Sombras caiu! Estrelas totais: {save_mgr.total_estrelas}/{TOTAL_FASES * 3}",
            center=(WIDTH // 2, 290),
            fontsize=24,
            color="lightgreen",
        )
        screen.draw.text(
            f"Pontuação Final: {pontuacao}  |  Recorde: {save_mgr.recorde}",
            center=(WIDTH // 2, 345),
            fontsize=26,
            color="white",
        )
        screen.draw.text("Pressione 'SPACE' para jogar novamente", center=(WIDTH // 2, 420), fontsize=24, color="cyan")

        screen.draw.filled_rect(botao_voltar_menu, (70, 130, 180))
        screen.draw.text("Menu Principal", center=botao_voltar_menu.center, fontsize=23, color="white")

    elif inicio_jogo == "game_over":
        screen.draw.text("GAME OVER", center=(WIDTH // 2, HEIGHT // 2 - 80), fontsize=64, color="red")
        screen.draw.text(
            f"Pontuação Final: {pontuacao}  |  Fase: {nivel}/{TOTAL_FASES}",
            center=(WIDTH // 2, HEIGHT // 2 - 15),
            fontsize=28,
            color="white",
        )
        screen.draw.text(f"Recorde: {save_mgr.recorde}", center=(WIDTH // 2, HEIGHT // 2 + 25), fontsize=26, color="gold")
        screen.draw.text("Pressione 'SPACE' para tentar a fase novamente", center=(WIDTH // 2, HEIGHT // 2 + 80), fontsize=24, color="lightgreen")

        screen.draw.filled_rect(botao_voltar_menu, (70, 130, 180))
        screen.draw.text("Menu Principal", center=botao_voltar_menu.center, fontsize=23, color="white")


pgzrun.go()