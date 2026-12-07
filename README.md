# 🗡️ Pixel Rogue: Labirinto das Sombras

Um jogo de ação e exploração *roguelike* 2D desenvolvido em Python com **Pygame Zero**, onde você atravessa labirintos gerados proceduralmente, coleta gemas místicas, enfrenta monstros nas sombras e desafia o **Senhor das Sombras** no 10º andar.

---

## ✨ Funcionalidades

* **Labirintos Procedurais:** Cada fase gera um mapa conectado único em grade (`40x40px`), garantindo corredores exploráveis e caminhos sempre acessíveis.
* **Campanha de 10 Fases + Chefão Final:** Progressão de dificuldade ao longo de 10 níveis, culminando na batalha contra o **Senhor das Sombras** na Fase 10 (com ataques em leque e modo fúria).
* **Sistema de Estrelas (1 a 3 ★) e Save Automático:** Seu progresso, recorde e estrelas conquistadas em cada fase são salvos automaticamente em `save_pixel_rogue.json`, permitindo rejogar qualquer fase desbloqueada pelo menu.
* **Combate e Mobilidade:** Ataques à distância com mira livre pelo mouse ou teclado, além de habilidade de **Dash** (esquiva rápida com tempo de recarga).
* **Modo Lanterna (Escuridão):** Efeito dinâmico de campo de visão limitado ao redor do herói (pode ser alternado durante a partida).
* **Arquitetura Modular:** Código organizado em módulos independentes para facilitar a manutenção e expansão.

---

## 🎮 Comandos

| Tecla / Ação | Função |
| :--- | :--- |
| **`W`, `A`, `S`, `D`** ou **Setas** | Mover o herói pelo labirinto |
| **Clique Esquerdo** ou **`Z`** | Disparar projétil mágico (mira no cursor ou direção atual) |
| **`SPACE` (Espaço)** | Ativar **Dash** (esquiva rápida) |
| **`L`** | Ligar / Desligar o efeito de lanterna (escuridão) |
| **`M`** | Ativar / Silenciar música e efeitos sonoros |
| **`ESC`** ou botão **`MENU`** | Salvar e retornar ao Menu Principal |

---

## 🏆 Critérios de Pontuação (Estrelas)

* **★ (1 Estrela):** Concluir a fase coletando todas as gemas e entrando no portal.
* **★★ (2 Estrelas):** Concluir a fase mantendo pelo menos 2 corações de vida **ou** derrotando 50% ou mais dos monstros.
* **★★★ (3 Estrelas):** Concluir a fase com **3 vidas cheias** e **100% dos monstros eliminados**.

---

## 📂 Estrutura do Projeto

```text
pixel_rogue/
├── images/                 # Sprites animados do herói e dos inimigos (.png)
│   ├── enemy_idle_0.png ... enemy_idle_3.png
│   └── hero_walk_0.png  ... hero_walk_3.png
├── music/                  # Trilha sonora de fundo (.ogg)
│   └── som_de_fundo.ogg
├── sounds/                 # Efeitos sonoros curtos (.wav)
│   ├── enemy_hit.wav
│   └── hero_walk.wav
├── main.py                 # Loop principal, renderização de telas e eventos de entrada
├── config.py               # Constantes globais, dimensões e carregamento de áudio
├── save_manager.py         # Persistência de progresso e estrelas em JSON
├── maze.py                 # Geração procedural do labirinto e linha de visão
├── entities.py             # Classes Hero, Enemy, Boss, Projetil, Item e Particula
└── README.md               # Documentação do projeto