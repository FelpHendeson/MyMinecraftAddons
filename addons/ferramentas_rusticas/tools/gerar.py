#!/usr/bin/env python3
"""Gera todos os arquivos das Ferramentas Rústicas a partir de modelos.py.

Uso (na raiz do repositório):
    python3 addons/ferramentas_rusticas/tools/gerar.py

Gera: textura de materiais, geometrias (.geo.json), animações, attachables,
itens, receitas, ícones (32x32), textos e imagens de prévia em docs/previews/.
Depois rode o build normal:
    node shared/tools/build_addon.js ferramentas_rusticas
"""
import json
import os
import random
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modelos import MODELOS  # noqa: E402
import render  # noqa: E402

NS = "rusticas"
AQUI = os.path.dirname(os.path.abspath(__file__))
ADDON = os.path.dirname(AQUI)
BP = os.path.join(ADDON, "packs", "behavior_pack")
RP = os.path.join(ADDON, "packs", "resource_pack")
PREV = os.path.join(ADDON, "docs", "previews")

# Ponto da mão (pivot do osso rightItem do jogador), em coordenadas Bedrock.
GRIP_BED = [-6, 15, 1]

# Posição da ferramenta na mão (valores Bedrock, aplicados no osso "ferramenta").
ANIM_TERCEIRA = {"rotation": [60, 0, 0], "position": [0, 0, 0], "scale": 0.9}
ANIM_PRIMEIRA = {"rotation": [110, 0, 0], "position": [0, 0, 0], "scale": 0.85}

# --------------------------------------------------------------- materiais
REGIOES = {
    "madeira_clara": (0, 0),
    "madeira_escura": (16, 0),
    "pedra": (32, 0),
    "pedra_escura": (48, 0),
    "barbante": (0, 16),
    "couro": (16, 16),
}


def gerar_textura():
    rnd = random.Random(42)
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    px = img.load()

    def madeira(ox, oy, base, veio):
        colunas = [rnd.random() for _ in range(16)]
        for x in range(16):
            for y in range(16):
                t = 0.92 + 0.1 * colunas[x] + rnd.uniform(-0.03, 0.03)
                cor = base
                if colunas[x] < 0.18 or (x % 5 == 2 and rnd.random() < 0.8):
                    cor = veio
                if rnd.random() < 0.03:
                    cor = veio
                px[ox + x, oy + y] = tuple(min(255, int(ch * t)) for ch in cor) + (255,)

    def pedra(ox, oy, base, escuro, claro):
        for x in range(16):
            for y in range(16):
                r = rnd.random()
                cor = base
                if r < 0.22:
                    cor = escuro
                elif r < 0.36:
                    cor = claro
                t = rnd.uniform(0.94, 1.06)
                px[ox + x, oy + y] = tuple(min(255, int(ch * t)) for ch in cor) + (255,)

    madeira(0, 0, (188, 152, 98), (150, 116, 68))
    madeira(16, 0, (110, 78, 48), (82, 56, 33))
    pedra(32, 0, (128, 128, 126), (96, 96, 96), (158, 158, 154))
    pedra(48, 0, (82, 82, 90), (58, 58, 66), (118, 118, 126))
    # barbante: listras diagonais
    for x in range(16):
        for y in range(16):
            cor = (226, 216, 186) if (x + y) % 3 else (184, 170, 134)
            px[0 + x, 16 + y] = cor + (255,)
    # couro: liso com costura
    for x in range(16):
        for y in range(16):
            t = rnd.uniform(0.92, 1.05)
            cor = (124, 74, 42) if (x + 2 * y) % 7 else (92, 52, 28)
            px[16 + x, 16 + y] = tuple(int(ch * t) for ch in cor) + (255,)
    return img


# --------------------------------------------------------------- geometria
def face_uv(mat, w, h, rnd):
    ox, oy = REGIOES[mat]
    w = max(w, 0.25)
    h = max(h, 0.25)
    du = rnd.randint(0, int(max(0, 16 - w)))
    dv = rnd.randint(0, int(max(0, 16 - h)))
    return {"uv": [ox + du, oy + dv], "uv_size": [w, h]}


def cubo_bedrock(cubo, rnd):
    """Converte um cubo local (Blockbench, ferramenta de pé) para Bedrock.

    Local -> mundo Blockbench: girado 180 graus em Y (x -> -x, z -> -z) e movido para a mão.
    Mundo Blockbench -> Bedrock: X espelhado.
    Resultado: bed_x = x_local + grip_x, bed_z = grip_z - z_local.
    """
    fx, fy, fz = cubo["from"]
    sx, sy, sz = cubo["size"]
    origem = [GRIP_BED[0] + fx, GRIP_BED[1] + fy, GRIP_BED[2] - (fz + sz)]
    m = cubo["mat"]
    uv = {
        "north": face_uv(m, sx, sy, rnd),
        "south": face_uv(m, sx, sy, rnd),
        "east": face_uv(m, sz, sy, rnd),
        "west": face_uv(m, sz, sy, rnd),
        "up": face_uv(m, sx, sz, rnd),
        "down": face_uv(m, sx, sz, rnd),
    }
    return {"origin": [round(v, 4) for v in origem], "size": [sx, sy, sz], "uv": uv}


ESQUELETO = [
    {"name": "root", "pivot": [0, 0, 0]},
    {"name": "waist", "parent": "root", "pivot": [0, 12, 0]},
    {"name": "body", "parent": "waist", "pivot": [0, 24, 0]},
    {"name": "head", "parent": "body", "pivot": [0, 24, 0]},
    {"name": "leftArm", "parent": "body", "pivot": [5, 22, 0]},
    {"name": "leftItem", "parent": "leftArm", "pivot": [6, 15, 1]},
    {"name": "rightArm", "parent": "body", "pivot": [-5, 22, 0]},
    {"name": "rightItem", "parent": "rightArm", "pivot": [-6, 15, 1]},
    {"name": "leftLeg", "parent": "root", "pivot": [1.9, 12, 0]},
    {"name": "rightLeg", "parent": "root", "pivot": [-1.9, 12, 0]},
]


def geometria(nome, cubos):
    rnd = random.Random(nome)
    ferramenta = {
        "name": "ferramenta",
        "parent": "rightItem",
        "pivot": list(GRIP_BED),
        "cubes": [cubo_bedrock(c, rnd) for c in cubos],
    }
    return {
        "format_version": "1.16.0",
        "minecraft:geometry": [
            {
                "description": {
                    "identifier": f"geometry.{NS}.{nome}",
                    "texture_width": 64,
                    "texture_height": 64,
                    "visible_bounds_width": 4,
                    "visible_bounds_height": 4.5,
                    "visible_bounds_offset": [0, 1, 0],
                },
                "bones": [dict(b) for b in ESQUELETO] + [ferramenta],
            }
        ],
    }


def animacoes():
    return {
        "format_version": "1.8.0",
        "animations": {
            f"animation.{NS}.ferramenta.primeira_pessoa": {
                "loop": True,
                "bones": {"ferramenta": dict(ANIM_PRIMEIRA)},
            },
            f"animation.{NS}.ferramenta.terceira_pessoa": {
                "loop": True,
                "bones": {"ferramenta": dict(ANIM_TERCEIRA)},
            },
        },
    }


def attachable(nome):
    return {
        "format_version": "1.10.0",
        "minecraft:attachable": {
            "description": {
                "identifier": f"{NS}:{nome}",
                "materials": {"default": "entity_alphatest", "enchanted": "entity_alphatest_glint"},
                "textures": {
                    "default": f"textures/entity/{NS}/materiais",
                    "enchanted": "textures/misc/enchanted_item_glint",
                },
                "geometry": {"default": f"geometry.{NS}.{nome}"},
                "animations": {
                    "primeira_pessoa": f"animation.{NS}.ferramenta.primeira_pessoa",
                    "terceira_pessoa": f"animation.{NS}.ferramenta.terceira_pessoa",
                },
                "scripts": {
                    "animate": [
                        {"primeira_pessoa": "c.is_first_person"},
                        {"terceira_pessoa": "!c.is_first_person"},
                    ]
                },
                "render_controllers": ["controller.render.item_default"],
            }
        },
    }


# --------------------------------------------------------------- comportamento
FERRAMENTAS = {
    # tipo: (rotulo, tag vanilla, tags de bloco destrutível, dano madeira, dano pedra, slot de encantamento)
    "espada": ("Espada", "minecraft:is_sword", ["minecraft:is_sword_item_destructible"], 4, 5, "sword"),
    "picareta": ("Picareta", "minecraft:is_pickaxe", ["minecraft:is_pickaxe_item_destructible"], 2, 3, "pickaxe"),
    "machado": ("Machado", "minecraft:is_axe", ["minecraft:is_axe_item_destructible"], 3, 4, "axe"),
    "pa": ("Pá", "minecraft:is_shovel", ["minecraft:is_shovel_item_destructible"], 1, 2, "shovel"),
    "enxada": ("Enxada", "minecraft:is_hoe", ["minecraft:is_hoe_item_destructible"], 0, 1, "hoe"),
}
MATERIAIS = {
    # material: (rotulo, tier tag, durabilidade, velocidade, encantabilidade, item de reparo, ingrediente)
    "madeira": ("de Madeira", "minecraft:wooden_tier", 59, 2, 15, [f"minecraft:{m}_planks" for m in (
                    "oak", "spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove", "cherry", "bamboo",
                    "crimson", "warped", "pale_oak")],
                {"tag": "minecraft:planks"}),
    "pedra": ("de Pedra", "minecraft:stone_tier", 131, 4, 5, ["minecraft:cobblestone", "minecraft:cobbled_deepslate", "minecraft:blackstone"],
              {"tag": "minecraft:stone_tool_materials"}),
}
# Receitas: M = material, G = graveto, B = barbante (linha). O barbante diferencia das receitas vanilla.
PADROES = {
    "espada": [" M ", " M ", "BG "],
    "picareta": ["MMM", "BG ", " G "],
    "machado": ["MM ", "MG ", "BG "],
    "pa": [" M ", "BG ", " G "],
    "enxada": ["MM ", "BG ", " G "],
}


def nome_item(tipo, material):
    return f"{tipo}_de_{material}"


def item_json(tipo, material):
    rot, tag_tipo, tags_bloco, dano_m, dano_p, slot = FERRAMENTAS[tipo]
    mrot, tier, dur, vel, enc, reparo, _ = MATERIAIS[material]
    nome = nome_item(tipo, material)
    dano = dano_m if material == "madeira" else dano_p
    velocidade = vel * (1.5 if tipo == "espada" else 1)
    consulta = "q.any_tag(" + ", ".join(f"'{t}'" for t in tags_bloco) + ")"
    comps = {
        "minecraft:icon": f"{NS}_{nome}",
        "minecraft:max_stack_size": 1,
        "minecraft:hand_equipped": True,
        "minecraft:durability": {"max_durability": dur},
        "minecraft:damage": dano,
        "minecraft:enchantable": {"slot": slot, "value": enc},
        "minecraft:repairable": {
            "repair_items": [{
                "items": reparo,
                "repair_amount": "context.other->q.remaining_durability + 0.12 * context.other->q.max_durability",
            }]
        },
        "minecraft:digger": {
            "use_efficiency": True,
            "destroy_speeds": [{"block": {"tags": consulta}, "speed": velocidade}],
        },
        "minecraft:tags": {"tags": ["minecraft:is_tool", tag_tipo, tier]},
        f"{NS}:ferramenta": {},
    }
    if tipo == "espada":
        comps["minecraft:can_destroy_in_creative"] = False
    return {
        "format_version": "1.21.10",
        "minecraft:item": {
            "description": {"identifier": f"{NS}:{nome}", "menu_category": {"category": "equipment", "group": f"minecraft:itemGroup.name.{ {'espada': 'sword', 'picareta': 'pickaxe', 'machado': 'axe', 'pa': 'shovel', 'enxada': 'hoe'}[tipo] }"}},
            "components": comps,
        },
    }


def receita_json(tipo, material):
    nome = nome_item(tipo, material)
    return {
        "format_version": "1.20.10",
        "minecraft:recipe_shaped": {
            "description": {"identifier": f"{NS}:{nome}"},
            "tags": ["crafting_table"],
            "pattern": PADROES[tipo],
            "key": {
                "M": MATERIAIS[material][6],
                "G": {"item": "minecraft:stick"},
                "B": {"item": "minecraft:string"},
            },
            "unlock": [{"item": "minecraft:string"}],
            "result": {"item": f"{NS}:{nome}", "count": 1},
        },
    }


# --------------------------------------------------------------- imagens
def textura_np(img):
    return np.asarray(img).astype(float) / 255


def quads_ferramenta(nome, anim, tex):
    geo = geometria(nome, MODELOS[nome])
    return render.geo_quads(geo, {"ferramenta": anim}, tex, only_bones={"ferramenta"})


def icone(nome, tex, tamanho=32):
    quads = quads_ferramenta(nome, {"rotation": [45, 0, 0]}, tex)
    pts = np.concatenate([q[0] for q in quads])
    centro = (pts.min(0) + pts.max(0)) / 2
    view = render.look_at(centro + np.array([40, 6, 6]), centro)
    cam = (view @ np.c_[pts, np.ones(len(pts))].T).T
    ext = max(np.ptp(cam[:, 0]), np.ptp(cam[:, 1]))
    escala = (tamanho - 3) / ext
    img = render.render(quads, view, (tamanho, tamanho), ortho_scale=escala, light=(0.6, 0.8, 0.3))
    # contorno escuro de 1px para leitura no inventário
    a = np.asarray(img).copy()
    alpha = a[..., 3] > 0
    viz = np.zeros_like(alpha)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        viz |= np.roll(np.roll(alpha, dx, 1), dy, 0)
    borda = viz & ~alpha
    a[borda] = (30, 22, 16, 255)
    return Image.fromarray(a, "RGBA")


def salvar_json(caminho, dados):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)
        f.write("\n")


def main():
    tex_img = gerar_textura()
    os.makedirs(os.path.join(RP, "textures", "entity", NS), exist_ok=True)
    tex_img.save(os.path.join(RP, "textures", "entity", NS, "materiais.png"))
    tex = textura_np(tex_img)

    salvar_json(os.path.join(RP, "animations", f"{NS}_ferramentas.animation.json"), animacoes())

    item_texture = {"resource_pack_name": "Ferramentas Rusticas RP", "texture_name": "atlas.items", "texture_data": {}}
    lang_pt, lang_en = [], []
    for material in MATERIAIS:
        for tipo in FERRAMENTAS:
            nome = nome_item(tipo, material)
            salvar_json(os.path.join(RP, "models", "entity", NS, f"{nome}.geo.json"), geometria(nome, MODELOS[nome]))
            salvar_json(os.path.join(RP, "attachables", f"{nome}.attachable.json"), attachable(nome))
            salvar_json(os.path.join(BP, "items", f"{nome}.json"), item_json(tipo, material))
            salvar_json(os.path.join(BP, "recipes", f"{nome}.json"), receita_json(tipo, material))
            caminho_icone = os.path.join(RP, "textures", "items", NS, f"{nome}.png")
            os.makedirs(os.path.dirname(caminho_icone), exist_ok=True)
            icone(nome, tex).save(caminho_icone)
            item_texture["texture_data"][f"{NS}_{nome}"] = {"textures": f"textures/items/{NS}/{nome}"}
            rotulo = f"{FERRAMENTAS[tipo][0]} {MATERIAIS[material][0]} Rústica"
            lang_pt.append(f"item.{NS}:{nome}={rotulo}")
            en_tipo = {"espada": "Sword", "picareta": "Pickaxe", "machado": "Axe", "pa": "Shovel", "enxada": "Hoe"}[tipo]
            en_mat = {"madeira": "Wooden", "pedra": "Stone"}[material]
            lang_en.append(f"item.{NS}:{nome}=Rustic {en_mat} {en_tipo}")
    salvar_json(os.path.join(RP, "textures", "item_texture.json"), item_texture)
    os.makedirs(os.path.join(RP, "texts"), exist_ok=True)
    cab_pt = ["pack.name=Ferramentas Rústicas RP", "pack.description=Ferramentas 3D de madeira e pedra."]
    cab_en = ["pack.name=Rustic Tools RP", "pack.description=3D wooden and stone tools."]
    with open(os.path.join(RP, "texts", "pt_BR.lang"), "w", encoding="utf-8") as f:
        f.write("\n".join(cab_pt + lang_pt) + "\n")
    with open(os.path.join(RP, "texts", "en_US.lang"), "w", encoding="utf-8") as f:
        f.write("\n".join(cab_en + lang_en) + "\n")
    salvar_json(os.path.join(RP, "texts", "languages.json"), ["pt_BR", "en_US"])

    if "--sem-previa" not in sys.argv:
        import previa
        previa.gerar_previas(tex)
    print("Arquivos gerados em", ADDON)


if __name__ == "__main__":
    main()
