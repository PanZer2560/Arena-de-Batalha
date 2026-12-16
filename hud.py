"""
HUD dos Pokémon, separada em "corpos".

Cada corpo é uma função que desenha UMA parte do card (nome, tipos, barra de PS...).
Para customizar, quase sempre basta mexer em TEMA ou LAYOUTS:

  - mover:     mude x / y (relativos ao card; valor negativo conta da direita/de baixo)
  - esconder:  apague a linha ou coloque visivel=False
  - mostrar:   adicione a linha com o nome do corpo
  - ordem:     quem vem depois é desenhado por cima
  - criar:     escreva uma função com @corpo("nome") e use o nome em LAYOUTS
"""
import pygame

# ---------------------------------------------------------------- aparência
TEMA = dict(
    fundo=(248, 248, 252),
    fundo_rival=(248, 244, 252),
    fundo_selecionado=(255, 245, 200),
    fundo_desmaiado=(200, 190, 195),
    borda=(48, 72, 128),
    borda_rival=(112, 72, 128),
    acento_rival=(184, 84, 140),
    raio=12,
    texto=(30, 30, 60),
    texto_fraco=(60, 60, 90),
    rotulo_ps=(200, 120, 40),
    barra_stat=(90, 140, 230),
    bola_viva=(225, 60, 50),
    bola_desmaiada=(120, 120, 130),
    aumento=(55, 155, 85),
    reducao=(190, 65, 65),
)

NIVEL = 80

# Onde os cards aparecem durante a batalha (x, y, largura, altura)
POSICAO_BATALHA = {
    "batalha_rival": (26, 26, 354, 98),
    "batalha_jogador": (580, 372, 354, 98),
}

# ---------------------------------------------------------------- layouts
LAYOUTS = {
    "batalha_rival": {
        "fundo": {},
        "nome": dict(x=18, y=10, tamanho=24, sombra=True),
        "nivel": dict(x=-74, y=14, tamanho=15, negrito=False, sombra=True),
        "status": dict(x=200, y=16, largura=28),
        "tipos": dict(x=18, y=42),
        "ps": dict(x=18, y=62, largura=-18),
        "ps_numeros": dict(x=-14, y=76, tamanho=14),
        "bolas": dict(x=26, y=86, raio=6),
        "sprite": dict(x=-80, y=8, tam=48, visivel=False),
        "estagios": dict(x=10, y=102),
    },
    "batalha_jogador": {
        "fundo": {},
        "nome": dict(x=18, y=10, tamanho=24, sombra=True),
        "nivel": dict(x=-74, y=14, tamanho=15, negrito=False, sombra=True),
        "status": dict(x=200, y=16, largura=28),
        "tipos": dict(x=18, y=42),
        "ps": dict(x=18, y=62, largura=-18),
        "ps_numeros": dict(x=-14, y=76, tamanho=14),
        "bolas": dict(x=26, y=86, raio=6),
        "sprite": dict(x=-80, y=8, tam=48, visivel=False),
        "estagios": dict(x=10, y=102),
    },
    # tela de troca de Pokémon
    "equipe": {
        "fundo": {},
        "pokebola": dict(x=18, y=8, tam=58),
        "sprite": dict(x=12, y=2, tam=54),
        "nome": dict(x=96, y=8),
        "status": dict(x=760, y=8, largura=28),
        "tipos": dict(x=96, y=44),
        "nivel": dict(x=270, y=44),
        "ps": dict(x=340, y=30, largura=330),
        "ps_numeros": dict(x=682, y=24, tamanho=17, right=False),
        "em_campo": dict(x=340, y=48),
    },
    # escolha de treinador e customização (card 350 x 84)
    "selecao": {
        "fundo": {},
        "sprite": dict(x=8, y=7, tam=54),
        "nome": dict(x=86, y=8, tamanho=18),
        "tipos": dict(x=86, y=36, largura=52, espaco=4),
        "nivel": dict(x=86, y=58, tamanho=13),
        "stats": dict(x=-146, y=8),
    },
}

# ---------------------------------------------------------------- motor
g = None          # módulo do jogo (funções de desenho)
CORPOS = {}


def iniciar(jogo):
    global g
    g = jogo


def corpo(nome):
    def registrar(funcao):
        CORPOS[nome] = funcao
        return funcao
    return registrar


def desenhar_card(surf, rect, mon, layout, **estado):
    """estado aceita: ps (PS exibido), equipe, ativo, em_campo e hovered."""
    rect = pygame.Rect(rect)
    estado["layout"] = layout
    for nome, cfg in LAYOUTS[layout].items():
        if not cfg.get("visivel", True):
            continue
        x, y = cfg.get("x", 0), cfg.get("y", 0)
        x = rect.right + x if x < 0 else rect.x + x
        y = rect.bottom + y if y < 0 else rect.y + y
        CORPOS[nome](surf, rect, x, y, mon, cfg, estado)


def card_batalha(surf, lado, mon, ps, equipe):
    layout = "batalha_jogador" if lado == "p" else "batalha_rival"
    desenhar_card(surf, POSICAO_BATALHA[layout], mon, layout, ps=ps, equipe=equipe)


# ---------------------------------------------------------------- corpos
@corpo("fundo")
def corpo_fundo(surf, rect, x, y, mon, cfg, estado):
    rival = estado.get("layout") == "batalha_rival"
    paleta = estado.get("paleta")
    if paleta:
        cor = paleta["destaque"] if estado.get("ativo") else paleta["painel"]
        borda = paleta["borda"]
    else:
        cor = TEMA["fundo_rival"] if rival else TEMA["fundo"]
        if estado.get("ativo"):
            cor = TEMA["fundo_selecionado"]
        elif not mon.vivo() and "ps" not in estado:
            cor = TEMA["fundo_desmaiado"]
        borda = TEMA["borda_rival"] if rival else TEMA["borda"]
    g.painel(surf, rect, cor, borda, TEMA["raio"])
    if rival:
        g.retangulo(surf, TEMA["acento_rival"], (rect.x, rect.y + 8, 5, rect.h - 16),
                    border_top_right_radius=3, border_bottom_right_radius=3)


@corpo("pokebola")
def corpo_pokebola(surf, rect, x, y, mon, cfg, estado):
    tam = cfg.get("tam", 58)
    imagem = g.sprite_pokebola(
        tam, estado.get("ativo", False) or estado.get("hovered", False)
    )
    g.colar(surf, imagem, "center", (x + tam / 2, y + tam / 2))


@corpo("sprite")
def corpo_sprite(surf, rect, x, y, mon, cfg, estado):
    g.colar(surf, g.sprite(mon, False, cfg.get("tam", 54)), "topleft", (x, y))


@corpo("nome")
def corpo_nome(surf, rect, x, y, mon, cfg, estado):
    paleta = estado.get("paleta", {})
    g.texto(
        surf, mon.nome, cfg.get("tamanho", 22),
        paleta.get("texto", TEMA["texto"]), (x, y),
        cfg.get("negrito", True), cfg.get("sombra", False),
    )


@corpo("nivel")
def corpo_nivel(surf, rect, x, y, mon, cfg, estado):
    paleta = estado.get("paleta", {})
    g.texto(
        surf, f"Nv. {NIVEL}", cfg.get("tamanho", 16),
        paleta.get("borda", TEMA["texto_fraco"]), (x, y),
        cfg.get("negrito", True), cfg.get("sombra", False),
    )


@corpo("status")
def corpo_status(surf, rect, x, y, mon, cfg, estado):
    status = "fainted" if not mon.vivo() else mon.status
    if status:
        imagem = g.sprite_status(status, cfg.get("largura", 28))
        if imagem is not None:
            g.colar(surf, imagem, "topleft", (x, y))


@corpo("tipos")
def corpo_tipos(surf, rect, x, y, mon, cfg, estado):
    largura, espaco = cfg.get("largura", 68), cfg.get("espaco", 6)
    altura = cfg.get("altura", 16)
    for i, t in enumerate(filter(None, (mon.Tipo1, mon.Tipo2))):
        icone = g.sprite_tipo(t, largura, altura)
        g.colar(surf, icone, "topleft", (x + i * (largura + espaco), y))


@corpo("ps")
def corpo_ps(surf, rect, x, y, mon, cfg, estado):
    largura = cfg.get("largura", 200)
    if largura < 0:  # negativo = vai até essa distância da borda direita
        largura = rect.right + largura - x
    cor = estado.get("paleta", {}).get("borda", TEMA["rotulo_ps"])
    g.texto(surf, "PS", 13, cor, (x, y), True, False)
    g.barra_hp(surf, x + 26, y + 1, largura - 26, estado.get("ps", mon.HP) / mon.HPtotal)


@corpo("ps_numeros")
def corpo_ps_numeros(surf, rect, x, y, mon, cfg, estado):
    ps = int(round(estado.get("ps", mon.HP)))
    cor = estado.get("paleta", {}).get("texto", TEMA["texto"])
    g.texto(
        surf, f"{ps} / {mon.HPtotal}", cfg.get("tamanho", 15),
        cor, (x, y), True, False, right=cfg.get("right", True),
    )


@corpo("ps_porcentagem")
def corpo_ps_porcentagem(surf, rect, x, y, mon, cfg, estado):
    ps = max(0.0, min(mon.HPtotal, estado.get("ps", mon.HP)))
    porcentagem = int(round(ps / mon.HPtotal * 100))
    g.texto(surf, f"{porcentagem}%", cfg.get("tamanho", 13), TEMA["texto_fraco"], (x, y), True, False)


@corpo("bolas")
def corpo_bolas(surf, rect, x, y, mon, cfg, estado):
    equipe = estado.get("equipe", [])
    tam = cfg.get("tam", cfg.get("raio", 6) * 2)
    espaco = cfg.get("espaco", 18)
    for i in range(6):
        pokemon = equipe[i] if i < len(equipe) else None
        if pokemon is None:
            estado_pokebola = "vazia"
        elif not pokemon.vivo():
            estado_pokebola = "morta"
        elif pokemon.status:
            estado_pokebola = "status"
        else:
            estado_pokebola = "viva"
        imagem = g.sprite_pokebola_estado(estado_pokebola, tam)
        g.colar(surf, imagem, "center", (x + i * espaco, y))


@corpo("estagios")
def corpo_estagios(surf, rect, x, y, mon, cfg, estado):
    rotulos = {
        "attack": "ATK",
        "defense": "DEF",
        "special_attack": "ATK.E",
        "special_defense": "DEF.E",
        "speed": "VEL",
        "accuracy": "PRE",
        "evasion": "EVA",
    }
    estagios = getattr(mon, "estagios", {})
    ativos = [(chave, estagios.get(chave, 0)) for chave in rotulos
              if estagios.get(chave, 0) != 0]
    if not ativos:
        return

    largura_aba = 44
    altura_aba = 24
    espacamento = 4
    for indice, (chave, nivel) in enumerate(ativos):
        aba_x = x + indice * (largura_aba + espacamento)
        cor = TEMA["aumento"] if nivel > 0 else TEMA["reducao"]
        multiplicador = (
            (nivel + 2) / 2 if nivel >= 0 else 2 / (abs(nivel) + 2)
        )
        valor = f"{multiplicador:.2f}".rstrip("0").rstrip(".")
        g.retangulo(
            surf,
            cor,
            (aba_x, y, largura_aba, altura_aba),
            border_radius=5,
        )
        g.texto(
            surf,
            rotulos[chave],
            8,
            (255, 255, 255),
            (aba_x + largura_aba // 2, y + 7),
            True,
            False,
            True,
        )
        g.texto(
            surf,
            f"x{valor}",
            9,
            (255, 255, 255),
            (aba_x + largura_aba // 2, y + 17),
            True,
            False,
            True,
        )


@corpo("em_campo")
def corpo_em_campo(surf, rect, x, y, mon, cfg, estado):
    if estado.get("em_campo"):
        cor = estado.get("paleta", {}).get("borda", TEMA["texto_fraco"])
        g.texto(surf, "Em campo", 13, cor, (x, y), True, False)


@corpo("stats")
def corpo_stats(surf, rect, x, y, mon, cfg, estado):
    paleta = estado.get("paleta", {})
    cor_texto = paleta.get("texto", TEMA["texto"])
    cor_secundaria = paleta.get(
        "texto_secundario", paleta.get("borda", TEMA["texto_fraco"])
    )
    cor_barra = paleta.get("acento", TEMA["barra_stat"])
    stats = (("PS", mon.PS), ("Atq", mon.Ataque), ("Def", mon.Defesa),
             ("AtE", mon.Ataque_Especial), ("DfE", mon.Defesa_Especial),
             ("Vel", mon.Velocidade))
    for i, (rotulo, valor) in enumerate(stats):
        ly = y + i * 11
        g.texto(surf, rotulo, 10, cor_secundaria, (x, ly - 2), True, False)
        g.retangulo(surf, (215, 215, 225), (x + 28, ly + 2, 76, 6), border_radius=3)
        g.retangulo(surf, cor_barra, (x + 28, ly + 2, max(3, min(76, valor * 76 // 160)), 6),
                    border_radius=3)
        g.texto(surf, str(valor), 10, cor_texto, (x + 110, ly - 2), False, False)
