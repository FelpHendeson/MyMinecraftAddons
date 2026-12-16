"""Definição dos modelos 3D das Ferramentas Rústicas.

Cada modelo é uma lista de cubos no espaço LOCAL da ferramenta (unidades em pixels):
- eixo Y: ao longo do cabo (y = 0 é o ponto onde a mão segura; a ponta fica em +Y);
- eixo Z: largura da cabeça/lâmina (a lâmina, a ponta da picareta etc. ficam em +Z);
- eixo X: espessura (centralizada em x = 0).

c(cz, y0, sy, sz, sx, mat, cx=0) cria um cubo centrado em (cx, cz) nos eixos X/Z,
começando em y0 e com altura sy.
"""

MADEIRA = "madeira_clara"
MADEIRA_ESCURA = "madeira_escura"
PEDRA = "pedra"
PEDRA_ESCURA = "pedra_escura"
BARBANTE = "barbante"
COURO = "couro"


def c(cz, y0, sy, sz, sx, mat, cx=0.0):
    return {
        "from": [cx - sx / 2, y0, cz - sz / 2],
        "size": [sx, sy, sz],
        "mat": mat,
    }


def faixa(y0, espessura, mat=BARBANTE, sy=0.75, cz=0.0):
    """Amarração/faixa em volta do cabo."""
    return c(cz, y0, sy, espessura, espessura, mat)


def cabo(y0, y1, mat=MADEIRA_ESCURA, grossura=1.0):
    return c(0, y0, y1 - y0, grossura, grossura, mat)


MODELOS = {}

# ---------------------------------------------------------------- MADEIRA
# Espada de madeira: estilo bokken, lâmina larga e arredondada, guarda de tábua,
# cabo enrolado em couro e pomo redondo.
MODELOS["espada_de_madeira"] = [
    c(0, -4.5, 1.5, 2, 2, MADEIRA_ESCURA),          # pomo
    cabo(-3, 3, COURO, 1.5),                          # cabo com couro
    faixa(-1.2, 1.8, MADEIRA_ESCURA, 0.6),
    faixa(1.0, 1.8, MADEIRA_ESCURA, 0.6),
    c(0, 3, 1, 7, 2.5, MADEIRA_ESCURA),              # guarda de tábua
    c(0, 4, 11, 3, 1.25, MADEIRA),                    # lâmina
    c(0, 4, 10, 1, 1.6, MADEIRA_ESCURA),              # nervura central
    c(0.25, 15, 2, 2.5, 1.25, MADEIRA),               # ponta arredondada
    c(0.5, 17, 1, 1.5, 1.25, MADEIRA),
]

# Picareta de madeira: cabeça em arco (meia-lua) de madeira clara com cunha no topo.
MODELOS["picareta_de_madeira"] = [
    cabo(-4, 12, MADEIRA_ESCURA),
    c(0, 10.5, 2.5, 3, 2, MADEIRA),                   # bloco central
    c(0, 13, 0.75, 1, 1, MADEIRA_ESCURA),             # cunha
    c(2.75, 10, 2, 2.5, 1.5, MADEIRA),               # braço +Z
    c(-2.75, 10, 2, 2.5, 1.5, MADEIRA),              # braço -Z
    c(4.75, 9, 2, 1.5, 1.25, MADEIRA),
    c(-4.75, 9, 2, 1.5, 1.25, MADEIRA),
    c(6, 8, 1.5, 1, 1, MADEIRA),                     # pontas
    c(-6, 8, 1.5, 1, 1, MADEIRA),
    faixa(8.5, 1.4, COURO, 0.75),
]

# Machado de madeira: lâmina larga tipo "barba", talhada em uma peça só.
MODELOS["machado_de_madeira"] = [
    cabo(-4, 13, MADEIRA_ESCURA),
    c(1.5, 9, 4, 2.5, 2, MADEIRA),                   # corpo da cabeça
    c(3.5, 7.5, 6.5, 1.5, 1.25, MADEIRA),            # lâmina larga
    c(4.6, 7, 7.5, 0.75, 0.75, MADEIRA_ESCURA),      # fio
    c(-1, 10, 2, 1.5, 1.5, MADEIRA),                 # contrapeso
    c(0, 13, 0.75, 1.2, 1.2, MADEIRA_ESCURA),        # cunha
]

# Pá de madeira: remo arredondado com empunhadura em T no fim do cabo.
MODELOS["pa_de_madeira"] = [
    c(0, -5, 1, 4, 1.25, MADEIRA_ESCURA),            # empunhadura em T
    cabo(-4, 11, MADEIRA_ESCURA),
    c(0, 10, 1.5, 2, 1.25, MADEIRA),                 # pescoço
    c(0, 11.5, 5, 4, 1, MADEIRA),                    # remo
    c(0, 16.5, 1, 3, 1, MADEIRA),                    # borda arredondada
    c(0, 17.5, 0.75, 1.5, 1, MADEIRA),
]

# Enxada de madeira: ancinho curto com três dentes.
MODELOS["enxada_de_madeira"] = [
    cabo(-4, 13, MADEIRA_ESCURA),
    c(2, 11.5, 1.5, 6, 1.5, MADEIRA),                # travessa
    c(-1.25, 11.5, 1.5, 1, 1.25, MADEIRA),           # topo atrás
    c(0.75, 9.5, 2, 1, 1, MADEIRA),                  # dentes
    c(2.75, 9.5, 2, 1, 1, MADEIRA),
    c(4.5, 9.5, 2, 1, 1, MADEIRA),
    faixa(10.5, 1.4, COURO, 0.75),
]

# ---------------------------------------------------------------- PEDRA
# Espada de pedra: lâmina de sílex lascada em forma de folha, amarrada com barbante.
MODELOS["espada_de_pedra"] = [
    c(0, -4, 1, 1.5, 1.5, PEDRA),                    # pomo de pedra
    cabo(-3, 4, MADEIRA_ESCURA, 1.25),
    faixa(-1.5, 1.6, BARBANTE),
    faixa(0.25, 1.6, BARBANTE),
    faixa(2.0, 1.6, BARBANTE),
    c(0, 4, 2, 2.5, 1.75, PEDRA),                    # base da lâmina
    faixa(4.4, 2.0, BARBANTE, 0.6, 0),
    c(0.25, 6, 3, 3.5, 1.5, PEDRA),
    c(-0.25, 9, 3, 4, 1.5, PEDRA),
    c(0.25, 12, 2.5, 3.25, 1.25, PEDRA),
    c(0, 14.5, 2, 2.25, 1.25, PEDRA),
    c(0.25, 16.5, 1.25, 1.25, 1, PEDRA),
    c(0, 6, 9, 1, 1.75, PEDRA_ESCURA),               # gume/nervura
]

# Picareta de pedra: martelo-picareta assimétrico (bico de um lado, martelo do outro).
MODELOS["picareta_de_pedra"] = [
    cabo(-4, 12, MADEIRA_ESCURA, 1.25),
    c(0, 9.5, 3, 3, 2.25, PEDRA),                    # núcleo
    faixa(9.0, 2.6, BARBANTE, 0.6),
    faixa(12.0, 2.6, BARBANTE, 0.6),
    c(3, 10, 2, 3, 1.75, PEDRA),                     # bico
    c(5, 9.5, 1.75, 1.5, 1.5, PEDRA),
    c(6.25, 9, 1.25, 1.25, 1.25, PEDRA_ESCURA),
    c(-2.75, 9.25, 3.5, 2.5, 2.5, PEDRA),            # martelo
    c(-4.25, 9.5, 3, 0.75, 2.25, PEDRA_ESCURA),
]

# Machado de pedra: cunha triangular de pedra amarrada com barbante cruzado.
MODELOS["machado_de_pedra"] = [
    cabo(-4, 13.5, MADEIRA_ESCURA, 1.25),
    c(1.5, 9, 4, 2.5, 2, PEDRA),                     # corpo
    c(3.25, 8, 6, 1.5, 1.5, PEDRA),                  # lâmina
    c(4.25, 7.5, 7, 0.75, 1, PEDRA_ESCURA),          # fio
    faixa(8.25, 1.8, BARBANTE, 0.75),
    faixa(13.0, 1.8, BARBANTE, 0.6),
    c(0, 9, 4, 1.6, 1.6, BARBANTE),                  # amarração atrás do cabo
    c(-1.25, 10, 2, 1, 1.5, PEDRA),                  # talão
]

# Pá de pedra: pá pontuda de pedra lascada, presa com barbante.
MODELOS["pa_de_pedra"] = [
    cabo(-4, 11, MADEIRA_ESCURA, 1.25),
    faixa(9.5, 1.7, BARBANTE, 1.0),
    c(0, 10.5, 1.5, 2.5, 1.5, PEDRA),
    c(0, 12, 3.5, 4, 1.25, PEDRA),                   # pá
    c(0, 15.5, 1.5, 2.75, 1.25, PEDRA),
    c(0, 17, 1.25, 1.5, 1.25, PEDRA_ESCURA),         # ponta
    c(0, 12, 4, 1, 1.5, PEDRA_ESCURA),               # sulco central
]

# Enxada de pedra: lâmina de pedra caída para baixo, amarrada no topo do cabo.
MODELOS["enxada_de_pedra"] = [
    cabo(-4, 13, MADEIRA_ESCURA, 1.25),
    c(1.25, 11.5, 2, 3.5, 2, PEDRA),                 # encaixe
    faixa(11.0, 1.8, BARBANTE, 0.6),
    faixa(13.0, 1.8, BARBANTE, 0.5),
    c(3.75, 9, 4.5, 1.75, 1.5, PEDRA),               # lâmina descendo
    c(4.25, 8, 1, 1.5, 1.25, PEDRA_ESCURA),          # fio
]
