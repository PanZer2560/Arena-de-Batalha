"""
Tela de sumário: sprite de frente à direita e hexágono de status à esquerda.

`g` é o módulo do jogo (funções de desenho), como no hud.py.
"""
import math

import pygame

# Sentido horário a partir do topo, na mesma ordem dos jogos
STATS = (
    ("PS", "PS"), ("Ataque", "Ataque"), ("Defesa", "Defesa"),
    ("Velocidade", "Velocidade"), ("Def. Esp.", "Defesa_Especial"),
    ("Atq. Esp.", "Ataque_Especial"),
)
STAT_MAXIMO = 160          # valor que encosta na borda do hexágono
CENTRO, RAIO = (267, 246), 105

# Setas para trocar de Pokémon sem sair da tela
SETA_CIMA = pygame.Rect(526, 76, 26, 20)
SETA_BAIXO = pygame.Rect(526, 98, 26, 20)

_sprites = {}


def _vertices(g, raios):
    cx, cy = CENTRO
    pontos = []
    for i, r in enumerate(raios):
        ang = math.radians(-90 + 60 * i)
        pontos.append((g.px(cx + r * math.cos(ang)), g.px(cy + r * math.sin(ang))))
    return pontos


def _hexagono(g, surf, mon, tema):
    centro = (g.px(CENTRO[0]), g.px(CENTRO[1]))
    contorno = _vertices(g, [RAIO] * 6)
    pygame.draw.polygon(surf, tema["painel"], contorno)
    for ponto in contorno:
        pygame.draw.line(surf, tema["destaque"], centro, ponto, g.px(2))

    raios = [RAIO * max(8, min(STAT_MAXIMO, getattr(mon, a))) / STAT_MAXIMO
             for _, a in STATS]
    valores = _vertices(g, raios)
    camada = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
    pygame.draw.polygon(camada, (*tema["acento"], 150), valores)
    surf.blit(camada, (0, 0))
    pygame.draw.polygon(surf, tema["acento"], valores, g.px(2))
    pygame.draw.polygon(surf, tema["borda"], contorno, g.px(5))

    cx, cy = CENTRO
    posicoes = ((cx, cy - 136), (cx + 147, cy - 58), (cx + 147, cy + 58),
                (cx, cy + 122), (cx - 147, cy + 58), (cx - 147, cy - 58))
    for (rotulo, atributo), (x, y) in zip(STATS, posicoes):
        valor = (f"{mon.HP}/{mon.HPtotal}" if atributo == "PS"
                 else str(getattr(mon, atributo)))
        g.texto(surf, rotulo, 16, tema["texto"], (x, y), True, False, True)
        g.texto(surf, valor, 16, tema["texto"], (x, y + 21), False, False, True)


def _golpes(g, surf, mon, tema):
    caixa = pygame.Rect(32, 428, 470, 140)
    g.painel(surf, caixa, tema["painel"], tema["borda"], 14)
    g.retangulo(surf, tema["destaque"], (40, 436, 454, 26), border_radius=7)
    g.texto(surf, "Golpes", 15, tema["texto"], (267, 449), True, False, True)
    for i, m in enumerate(mon.moveset[:4]):
        x, y = 46 + (i % 2) * 228, 468 + (i // 2) * 47
        g.texto(surf, g.limitar_texto(m.nome, 15, 214, True), 15,
                tema["texto"], (x, y), True, False)
        g.colar(surf, g.sprite_tipo(m.tipo, 62, 16), "topleft", (x, y + 23))
        pp = "∞" if m.pp is None else f"{m.pp}/{m.pp_max}"
        g.texto(surf, f"PP {pp}", 13, tema["texto"], (x + 72, y + 22), False, False)


def _sprite_frente(g, mon, largura, altura):
    """Sprite de frente (pelo número da Pokédex) ajustado à área."""
    chave = (mon.Pokedex, largura, altura)
    if chave not in _sprites:
        img = g.sprite(mon, False, 240)  # sprites/front/<pokedex>.png
        recorte = img.get_bounding_rect()  # ignora a margem transparente
        if recorte.width and recorte.height:
            img = img.subsurface(recorte)
        w, h = img.get_size()
        k = min(g.px(largura) / w, g.px(altura) / h)
        _sprites[chave] = pygame.transform.scale(
            img, (max(1, round(w * k)), max(1, round(h * k))))
    return _sprites[chave]


def _lado_direito(g, surf, mon, tema):
    barra = pygame.Rect(516, 72, 412, 50)
    g.painel(surf, barra, tema["destaque"], tema["borda"], 12)
    x = SETA_CIMA.centerx
    g.poligono(surf, tema["acento"], [(x - 10, 92), (x + 10, 92), (x, 80)])
    g.poligono(surf, tema["acento"], [(x - 10, 102), (x + 10, 102), (x, 114)])

    estado = "morta" if not mon.vivo() else "status" if mon.status else "viva"
    g.colar(surf, g.sprite_pokebola_estado(estado, 24), "center", (574, 97))
    g.texto(surf, mon.nome, 24, tema["texto"], (594, 80), True, False)
    g.texto(surf, "Nv. 80", 18, tema["texto"], (912, 85), True, False, right=True)

    g.texto(surf, f"Nº {mon.Pokedex:03d}", 16, tema["texto"], (524, 132), True, False)
    for i, tipo in enumerate(filter(None, (mon.Tipo1, mon.Tipo2))):
        g.colar(surf, g.sprite_tipo(tipo, 80, 20), "topleft", (600 + i * 88, 134))

    status = "fainted" if not mon.vivo() else mon.status
    if status:
        imagem = g.sprite_status(status, 40)
        if imagem is not None:
            g.colar(surf, imagem, "topright", (920, 134))

    # plataforma e sprite apoiado nela
    g.elipse(surf, tema["borda"], (572, 500, 300, 62))
    g.elipse(surf, tema["destaque"], (582, 503, 280, 50))
    g.colar(surf, _sprite_frente(g, mon, 360, 340), "midbottom", (722, 532))


def desenhar(g, surf, mon, tema):
    g.painel(surf, pygame.Rect(32, 72, 470, 348), tema["painel"], tema["borda"], 14)
    _hexagono(g, surf, mon, tema)
    _golpes(g, surf, mon, tema)
    _lado_direito(g, surf, mon, tema)
