import { BlockPermutation, EquipmentSlot, GameMode, system } from "@minecraft/server";

// Comportamento vanilla que as ferramentas customizadas não ganham sozinhas:
// gasto de durabilidade ao quebrar blocos (bater em mobs o jogo já desconta sozinho), arar terra (enxada), fazer caminho (pá) e descascar tronco (machado).

const TIPO_POR_ITEM = (typeId) => typeId.split(":")[1].split("_de_")[0];

const PARA_TERRA_ARADA = new Set(["minecraft:grass_block", "minecraft:dirt", "minecraft:dirt_path"]);
const PARA_TERRA = new Set(["minecraft:coarse_dirt", "minecraft:rooted_dirt"]);
const PARA_CAMINHO = new Set([
  "minecraft:grass_block",
  "minecraft:dirt",
  "minecraft:coarse_dirt",
  "minecraft:podzol",
  "minecraft:mycelium",
  "minecraft:rooted_dirt"
]);

function emCriativo(player) {
  try {
    return player.getGameMode() === GameMode.Creative;
  } catch {
    return false;
  }
}

function tocarSom(dimension, som, local) {
  try {
    dimension.playSound(som, local);
  } catch {
    // som inexistente nesta versão: ignora
  }
}

function gastarDurabilidade(player, quantidade) {
  if (!player || player.typeId !== "minecraft:player" || emCriativo(player)) {
    return;
  }

  const equipamento = player.getComponent("minecraft:equippable");
  const item = equipamento?.getEquipment(EquipmentSlot.Mainhand);
  const durabilidade = item?.getComponent("minecraft:durability");

  if (!durabilidade) {
    return;
  }

  let inquebravel = 0;
  try {
    inquebravel = item.getComponent("minecraft:enchantable")?.getEnchantment("unbreaking")?.level ?? 0;
  } catch {
    inquebravel = 0;
  }

  let dano = 0;
  for (let i = 0; i < quantidade; i += 1) {
    if (Math.random() * 100 < durabilidade.getDamageChance(inquebravel)) {
      dano += 1;
    }
  }

  if (dano === 0) {
    return;
  }

  if (durabilidade.damage + dano >= durabilidade.maxDurability) {
    equipamento.setEquipment(EquipmentSlot.Mainhand, undefined);
    tocarSom(player.dimension, "random.break", player.location);
    return;
  }

  durabilidade.damage += dano;
  equipamento.setEquipment(EquipmentSlot.Mainhand, item);
}

function blocoAcimaLivre(block) {
  try {
    const acima = block.above();
    return !acima || acima.isAir;
  } catch {
    return false;
  }
}

function usarEnxada(block, player) {
  if (!blocoAcimaLivre(block)) {
    return false;
  }

  if (PARA_TERRA_ARADA.has(block.typeId)) {
    block.setType("minecraft:farmland");
  } else if (PARA_TERRA.has(block.typeId)) {
    block.setType("minecraft:dirt");
  } else {
    return false;
  }

  tocarSom(player.dimension, "use.gravel", block.location);
  return true;
}

function usarPa(block, player) {
  if (!PARA_CAMINHO.has(block.typeId) || !blocoAcimaLivre(block)) {
    return false;
  }

  block.setType("minecraft:dirt_path");
  tocarSom(player.dimension, "use.grass", block.location);
  return true;
}

function idDescascado(typeId) {
  const [ns, nome] = typeId.split(":");
  if (ns !== "minecraft" || nome.startsWith("stripped_")) {
    return undefined;
  }

  if (nome === "bamboo_block" || /_(log|wood|stem|hyphae)$/.test(nome)) {
    return `minecraft:stripped_${nome}`;
  }

  return undefined;
}

function usarMachado(block, player) {
  const novoId = idDescascado(block.typeId);
  if (!novoId) {
    return false;
  }

  try {
    const eixo = block.permutation.getState("pillar_axis");
    const estados = eixo === undefined ? {} : { pillar_axis: eixo };
    block.setPermutation(BlockPermutation.resolve(novoId, estados));
  } catch {
    return false;
  }

  tocarSom(player.dimension, "use.wood", block.location);
  return true;
}

system.beforeEvents.startup.subscribe((event) => {
  event.itemComponentRegistry.registerCustomComponent("rusticas:ferramenta", {
    onMineBlock({ source, itemStack }) {
      if (!itemStack) {
        return;
      }

      // Espada gasta 2 ao quebrar bloco, como no vanilla.
      gastarDurabilidade(source, TIPO_POR_ITEM(itemStack.typeId) === "espada" ? 2 : 1);
    },

    onUseOn({ source, block, itemStack }) {
      if (!source || source.typeId !== "minecraft:player" || !block || !itemStack) {
        return;
      }

      const tipo = TIPO_POR_ITEM(itemStack.typeId);
      let usou = false;

      if (tipo === "enxada") {
        usou = usarEnxada(block, source);
      } else if (tipo === "pa") {
        usou = usarPa(block, source);
      } else if (tipo === "machado") {
        usou = usarMachado(block, source);
      }

      if (usou) {
        gastarDurabilidade(source, 1);
      }
    }
  });
});
