"""Imagens de prévia (docs/previews/) geradas com o renderizador próprio."""
import copy
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

try:
    FONTE = ImageFont.truetype("DejaVuSans.ttf", 13)
except OSError:
    FONTE = ImageFont.load_default()

import gerar
import render

CORPO = [
    ("head", [-4, 24, -4], [8, 8, 8], (198, 150, 118)),
    ("body", [-4, 12, -2], [8, 12, 4], (46, 124, 168)),
    ("leftArm", [4, 12, -2], [4, 12, 4], (198, 150, 118)),
    ("rightArm", [-8, 12, -2], [4, 12, 4], (198, 150, 118)),
    ("leftLeg", [-0.1, 0, -2], [4, 12, 4], (54, 56, 138)),
    ("rightLeg", [-3.9, 0, -2], [4, 12, 4], (54, 56, 138)),
]
GUIA_PRIMEIRA = {"rightarm": {"rotation": [95, -45, 115], "position": [13.5, -10, 12]},
                 "rightitem": {"position": [0, 0, -1]}}
BRACO_TERCEIRA = {"rightarm": {"rotation": [-18, 0, 0]}}
FUNDO = (0.86, 0.9, 0.95, 1)


def solido(rgb):
    t = np.zeros((2, 2, 4))
    t[..., :3] = np.array(rgb) / 255
    t[..., 3] = 1
    return t


def quads_jogador(anims, apenas=None):
    quads = []
    for nome, origem, tam, cor in CORPO:
        if apenas and nome not in apenas:
            continue
        ossos = copy.deepcopy(gerar.ESQUELETO)
        for b in ossos:
            if b["name"] == nome:
                b["cubes"] = [{"origin": origem, "size": tam,
                               "uv": {f: {"uv": [0, 0], "uv_size": [2, 2]}
                                      for f in ("north", "south", "east", "west", "up", "down")}}]
        geo = {"minecraft:geometry": [{"description": {"texture_width": 2, "texture_height": 2}, "bones": ossos}]}
        quads += render.geo_quads(geo, anims, solido(cor), only_bones={nome.lower()})
    return quads


def rotular(img, texto):
    d = ImageDraw.Draw(img)
    d.text((8, img.size[1] - 18), texto, fill=(30, 30, 30, 255), font=FONTE)
    return img


def folha(imagens, colunas, titulo):
    w, h = imagens[0].size
    linhas = (len(imagens) + colunas - 1) // colunas
    out = Image.new("RGBA", (w * colunas, h * linhas + 28), (235, 238, 242, 255))
    ImageDraw.Draw(out).text((10, 8), titulo, fill=(20, 20, 20, 255), font=FONTE)
    for i, im in enumerate(imagens):
        out.paste(im, ((i % colunas) * w, 28 + (i // colunas) * h), im)
    return out


def gerar_previas(tex):
    os.makedirs(gerar.PREV, exist_ok=True)
    nomes = [gerar.nome_item(t, m) for m in gerar.MATERIAIS for t in gerar.FERRAMENTAS]
    rotulos = {}
    for m in gerar.MATERIAIS:
        for t in gerar.FERRAMENTAS:
            rotulos[gerar.nome_item(t, m)] = f"{gerar.FERRAMENTAS[t][0]} {gerar.MATERIAIS[m][0]}"

    # 1) Modelos isolados em 3/4
    modelos = []
    for n in nomes:
        q = gerar.quads_ferramenta(n, {"rotation": [45, 0, 0]}, tex)
        pts = np.concatenate([x[0] for x in q])
        c = (pts.min(0) + pts.max(0)) / 2
        view = render.look_at(c + np.array([40, 14, 22]), c)
        img = render.render(q, view, (260, 260), ortho_scale=8.5, bg=FUNDO, ss=2, light=(0.6, 0.8, 0.3))
        modelos.append(rotular(img, rotulos[n]))
    folha(modelos, 5, "Ferramentas Rústicas - modelos 3D (linha de cima: madeira, linha de baixo: pedra)").save(
        os.path.join(gerar.PREV, "modelos.png"))

    # 2) Terceira pessoa
    terceira = []
    for n in nomes:
        anims = dict(BRACO_TERCEIRA)
        anims["ferramenta"] = gerar.ANIM_TERCEIRA
        q = quads_jogador(anims) + gerar.quads_ferramenta(n, gerar.ANIM_TERCEIRA, tex)
        # a ferramenta precisa da pose do braço também
        geo = gerar.geometria(n, gerar.MODELOS[n])
        q = quads_jogador(anims) + render.geo_quads(geo, anims, tex, only_bones={"ferramenta"})
        view = render.look_at((-34, 26, -30), (0, 17, -3))
        img = render.render(q, view, (260, 300), fov=42, bg=FUNDO, ss=2)
        terceira.append(rotular(img, rotulos[n]))
    folha(terceira, 5, "Terceira pessoa (estimativa da pose do jogador)").save(
        os.path.join(gerar.PREV, "terceira_pessoa.png"))

    # 3) Primeira pessoa
    primeira = []
    for n in nomes:
        anims = dict(GUIA_PRIMEIRA)
        anims["ferramenta"] = gerar.ANIM_PRIMEIRA
        geo = gerar.geometria(n, gerar.MODELOS[n])
        q = quads_jogador(anims, apenas={"rightArm"}) + render.geo_quads(geo, anims, tex, only_bones={"ferramenta"})
        view = render.look_at((0, 26, 0), (0, 24, 10))
        img = render.render(q, view, (320, 180), fov=70, bg=(0.6, 0.75, 0.95, 1), ss=2)
        primeira.append(rotular(img, rotulos[n]))
    folha(primeira, 5, "Primeira pessoa (estimativa da câmera do jogo)").save(
        os.path.join(gerar.PREV, "primeira_pessoa.png"))

    # 4) Ícones ampliados
    icones = []
    for n in nomes:
        ic = gerar.icone(n, tex).resize((128, 128), Image.NEAREST)
        fundo = Image.new("RGBA", (150, 160), (139, 139, 139, 255))
        fundo.paste(ic, (11, 6), ic)
        icones.append(fundo)
    gerar.icone("picareta_de_pedra", tex).resize((128, 128), Image.NEAREST).save(
        os.path.join(gerar.ADDON, "packs", "resource_pack", "pack_icon.png"))
    gerar.icone("espada_de_madeira", tex).resize((128, 128), Image.NEAREST).save(
        os.path.join(gerar.ADDON, "packs", "behavior_pack", "pack_icon.png"))
    folha(icones, 5, "Ícones do inventário (32x32, ampliados 4x)").save(os.path.join(gerar.PREV, "icones.png"))
