"""Tipagens Pokémon (tabela da 6ª geração em diante, com 18 tipos)."""

# Para cada tipo ATACANTE: (super efetivo, pouco efetivo, sem efeito).
# O que não aparece vale 1x, então não precisamos escrever as 324 combinações.
_RELACOES = {
    "Normal":   ("",                              "Rock Steel",                               "Ghost"),
    "Fire":     ("Grass Ice Bug Steel",           "Fire Water Rock Dragon",                   ""),
    "Water":    ("Fire Ground Rock",              "Water Grass Dragon",                       ""),
    "Electric": ("Water Flying",                  "Electric Grass Dragon",                    "Ground"),
    "Grass":    ("Water Ground Rock",             "Fire Grass Poison Flying Bug Dragon Steel", ""),
    "Ice":      ("Grass Ground Flying Dragon",    "Fire Water Ice Steel",                     ""),
    "Fighting": ("Normal Ice Rock Dark Steel",    "Poison Flying Psychic Bug Fairy",          "Ghost"),
    "Poison":   ("Grass Fairy",                   "Poison Ground Rock Ghost",                 "Steel"),
    "Ground":   ("Fire Electric Poison Rock Steel", "Grass Bug",                              "Flying"),
    "Flying":   ("Grass Fighting Bug",            "Electric Rock Steel",                      ""),
    "Psychic":  ("Fighting Poison",               "Psychic Steel",                            "Dark"),
    "Bug":      ("Grass Psychic Dark",            "Fire Fighting Poison Flying Ghost Steel Fairy", ""),
    "Rock":     ("Fire Ice Flying Bug",           "Fighting Ground Steel",                    ""),
    "Ghost":    ("Psychic Ghost",                 "Dark",                                     "Normal"),
    "Dragon":   ("Dragon",                        "Steel",                                    "Fairy"),
    "Dark":     ("Psychic Ghost",                 "Fighting Dark Fairy",                      ""),
    "Steel":    ("Ice Rock Fairy",                "Fire Water Electric Steel",                ""),
    "Fairy":    ("Fighting Dragon Dark",          "Fire Poison Steel",                        ""),
}

# Monta uma única vez: TABELA[atacante][defensor] -> multiplicador
TABELA = {
    atacante: {
        defensor: multiplicador
        for grupo, multiplicador in zip(grupos, (2.0, 0.5, 0.0))
        for defensor in grupo.split()
    }
    for atacante, grupos in _RELACOES.items()
}

# Permite usar também os nomes em português (como em batalha2.py).
_PORTUGUES = {
    "fogo": "Fire", "água": "Water", "agua": "Water", "elétrico": "Electric",
    "eletrico": "Electric", "grama": "Grass", "planta": "Grass", "gelo": "Ice",
    "lutador": "Fighting", "venenoso": "Poison", "veneno": "Poison",
    "terra": "Ground", "terrestre": "Ground", "voador": "Flying",
    "psíquico": "Psychic", "psiquico": "Psychic", "inseto": "Bug",
    "pedra": "Rock", "fantasma": "Ghost", "dragão": "Dragon", "dragao": "Dragon",
    "sombrio": "Dark", "noturno": "Dark", "aço": "Steel", "aco": "Steel",
    "metálico": "Steel", "fada": "Fairy",
}


def normalizar(tipo):
    """'fogo', 'FIRE' e ' Fire ' viram 'Fire'. None continua None."""
    if tipo is None:
        return None
    chave = tipo.strip().lower()
    nome = _PORTUGUES.get(chave, chave.capitalize())
    if nome not in TABELA:
        # Melhor avisar do que causar dano neutro por um erro de digitação.
        raise ValueError(f"Tipo desconhecido: {tipo!r}")
    return nome


def _tipos_de(pokemon):
    return [normalizar(t) for t in (pokemon.Tipo1, pokemon.Tipo2) if t]


def efetividade(tipo_golpe, defensor):
    """0, 0.25, 0.5, 1, 2 ou 4. Com dois tipos, os valores se multiplicam."""
    ataque = normalizar(tipo_golpe)
    total = 1.0
    for tipo in _tipos_de(defensor):
        total *= TABELA[ataque].get(tipo, 1.0)
    return total


def modificador_de_dano(movimento, atacante, defensor):
    """Retorna (modificador_total, efetividade).

    modificador_total = efetividade x STAB
    STAB: bônus de 1.5x quando o golpe é do mesmo tipo de quem ataca.
    """
    # Struggle não tem tipo: sempre neutro e sem STAB.
    if movimento.nome == "Struggle":
        return 1.0, 1.0

    stab = 1.5 if normalizar(movimento.tipo) in _tipos_de(atacante) else 1.0
    efeito = efetividade(movimento.tipo, defensor)
    return efeito * stab, efeito


def mensagem_efetividade(efeito):
    if efeito == 0:
        return "Não teve efeito..."
    if efeito > 1:
        return "É super efetivo!"
    if efeito < 1:
        return "Não é muito efetivo..."
    return ""


def fraquezas(pokemon):
    """Dicionário {tipo atacante: multiplicador} só com o que causa mais de 1x."""
    return {t: m for t in TABELA if (m := efetividade(t, pokemon)) > 1}
