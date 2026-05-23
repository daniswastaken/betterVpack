import { world, system, ItemStack } from "@minecraft/server";

world.afterEvents.playerSpawn.subscribe((eventdata) => {
    const player = eventdata.player;
    const initialSpawn = eventdata.initialSpawn;

    if (initialSpawn) {
        if (!player.hasTag("has_starterpack")) {
            
            system.run(() => {
                const container = player.getComponent("inventory").container;
                
                const items = [
                    "minecraft:wooden_sword",
                    "minecraft:wooden_pickaxe",
                    "minecraft:wooden_axe"
                ];

                if (container) {
                    for (let i of items) {
                        container.addItem(new ItemStack(i, 1));
                    }

                    container.addItem(new ItemStack("minecraft:bread", 16));

                    player.sendMessage("§b[StarterPack] §awelcome! take your starter pack :>");
                    player.playSound("random.levelup");
                    player.addTag("has_starterpack");
                }
            });
        }
    }
});