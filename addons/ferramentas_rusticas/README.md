# Ferramentas Rústicas

Addon para Minecraft Bedrock com **ferramentas 3D** de madeira e de pedra. Em vez do PNG achatado na mão, cada ferramenta tem um modelo 3D próprio (attachable), e as versões de madeira e de pedra têm **formatos diferentes**.

São itens novos (namespace `rusticas`); as ferramentas vanilla continuam iguais.

![Modelos](docs/previews/modelos.png)

## Itens

| Item | Formato de madeira | Formato de pedra |
| --- | --- | --- |
| Espada | Estilo bokken: lâmina larga arredondada, guarda de tábua, cabo de couro e pomo | Lâmina de sílex lascada em forma de folha, amarrada com barbante |
| Picareta | Cabeça em meia-lua de madeira com cunha | Martelo-picareta assimétrico (bico de um lado, martelo do outro) |
| Machado | Lâmina larga tipo "barba", talhada em uma peça | Cunha de pedra amarrada com barbante |
| Pá | Remo arredondado com empunhadura em T | Pá pontuda de pedra lascada |
| Enxada | Ancinho curto com três dentes | Lâmina de pedra caída para baixo |

Estatísticas iguais às vanilla do mesmo material: madeira 59 de durabilidade e velocidade 2; pedra 131 de durabilidade e velocidade 4. Podem ser encantadas e reparadas na bigorna (tábuas / pedregulho).

## Receitas (bancada)

Todas usam **barbante (linha)** amarrando o cabo, o que diferencia das receitas vanilla. `M` = tábuas (madeira) ou pedregulho/pedregulho de ardósia/pedra-negra (pedra), `G` = graveto, `B` = linha.

```
Espada     Picareta   Machado    Pá         Enxada
 . M .      M M M      M M .      . M .      M M .
 . M .      B G .      M G .      B G .      B G .
 B G .      . G .      B G .      . G .      . G .
```

## Comportamento

- Quebrar blocos gasta durabilidade (script). Bater em mobs o próprio jogo já desconta.
- Enxada ara terra/grama, pá faz caminho de terra e machado descasca troncos (script).
- Picareta tem as tags `minecraft:is_pickaxe` + tier, para minérios dropar como na vanilla.

## Estrutura

- `packs/behavior_pack/`: itens, receitas e `scripts/main.js`.
- `packs/resource_pack/`: geometrias (`models/entity/rusticas/`), attachables, animações de posição na mão, textura de materiais e ícones.
- `tools/`: gerador em Python. Os modelos ficam em `tools/modelos.py` (lista de cubos); `tools/gerar.py` gera todos os JSON, a textura, os ícones e as prévias.
- `docs/previews/`: imagens de prévia geradas pelo renderizador próprio (`tools/render.py`).

## Como alterar e gerar

```
pip install numpy pillow
python3 addons/ferramentas_rusticas/tools/gerar.py
node shared/tools/build_addon.js ferramentas_rusticas
```

O `.mcaddon` sai em `dist/`. A posição da ferramenta na mão fica em `ANIM_PRIMEIRA` e `ANIM_TERCEIRA` dentro de `tools/gerar.py`.
