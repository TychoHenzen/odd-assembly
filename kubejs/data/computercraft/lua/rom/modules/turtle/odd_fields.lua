-- The miniaturization fields. scripts/gen_fields.py writes this file, so change it there.
-- Each layer has its rows from z- to z+ and each row its blocks from x- to x+.
return {
  miniaturized_frame = {
    catalyst = "minecraft:ender_pearl",
    product = "odd:miniaturized_frame",
    blocks = {
      W = "gtceu:steel_frame",
      X = "minecraft:redstone_block",
    },
    layers = {
      { "WWW", "WWW", "WWW" },
      { "WWW", "WXW", "WWW" },
      { "WWW", "WWW", "WWW" },
    },
  },
  cupronickel_coil = {
    catalyst = "gtceu:tin_alloy_ingot",
    product = "gtceu:cupronickel_coil_block",
    blocks = {
      W = "odd:cupronickel_winding",
      B = "gtceu:bronze_frame",
      F = "gtceu:firebricks",
    },
    layers = {
      { "BWB", "WFW", "BWB" },
      { "W-W", "-F-", "W-W" },
      { "BWB", "WFW", "BWB" },
    },
  },
  kanthal_coil = {
    catalyst = "minecraft:copper_ingot",
    product = "gtceu:kanthal_coil_block",
    blocks = {
      W = "odd:kanthal_winding",
      B = "gtceu:aluminium_frame",
      F = "gtceu:firebricks",
    },
    layers = {
      { "BWB", "WFW", "BWB" },
      { "W-W", "-F-", "W-W" },
      { "BWB", "WFW", "BWB" },
    },
  },
  forge_core = {
    catalyst = "gtceu:lv_electric_piston",
    product = "odd:forge_core",
    blocks = {
      H = "gtceu:mv_machine_hull",
      X = "odd:wiring_harness",
      L = "odd:clad_steel",
      C = "gtceu:steel_frame",
      P = "gtceu:steel_gearbox",
    },
    layers = {
      { "C-C", "-L-", "C-C" },
      { "PHP", "HXH", "PHP" },
      { "C-C", "-L-", "C-C" },
    },
  },
  thermal_core = {
    catalyst = "minecraft:blaze_powder",
    product = "odd:thermal_core",
    blocks = {
      H = "gtceu:mv_machine_hull",
      X = "odd:wiring_harness",
      L = "odd:clad_steel",
      C = "gtceu:firebricks",
      P = "gtceu:cupronickel_coil_block",
    },
    layers = {
      { "C-C", "-L-", "C-C" },
      { "PHP", "HXH", "PHP" },
      { "C-C", "-L-", "C-C" },
    },
  },
  reaction_core = {
    catalyst = "bloodmagic:blankslate",
    product = "odd:reaction_core",
    blocks = {
      H = "gtceu:mv_machine_hull",
      X = "odd:wiring_harness",
      L = "create:fluid_tank",
      C = "botania:mana_glass",
      P = "gtceu:solid_machine_casing",
    },
    layers = {
      { "C-C", "-L-", "C-C" },
      { "PHP", "HXH", "PHP" },
      { "C-C", "-L-", "C-C" },
    },
  },
  logic_core = {
    catalyst = "ae2:charged_certus_quartz_crystal",
    product = "odd:logic_core",
    blocks = {
      H = "gtceu:mv_machine_hull",
      X = "odd:wiring_harness",
      L = "minecraft:redstone_block",
      C = "ae2:quartz_glass",
      P = "computercraft:computer_normal",
    },
    layers = {
      { "C-C", "-L-", "C-C" },
      { "PHP", "HXH", "PHP" },
      { "C-C", "-L-", "C-C" },
    },
  },
  machine_tiny = {
    catalyst = "odd:pocket_anchor",
    product = "compactmachines:machine_tiny",
    blocks = {
      W = "compactmachines:wall",
      X = "minecraft:copper_block",
    },
    layers = {
      { "WWW", "WWW", "WWW" },
      { "WWW", "WXW", "WWW" },
      { "WWW", "WWW", "WWW" },
    },
  },
  machine_small = {
    catalyst = "odd:pocket_anchor",
    product = "compactmachines:machine_small",
    blocks = {
      W = "compactmachines:wall",
      X = "minecraft:iron_block",
    },
    layers = {
      { "WWW", "WWW", "WWW" },
      { "WWW", "WXW", "WWW" },
      { "WWW", "WWW", "WWW" },
    },
  },
  machine_normal = {
    catalyst = "odd:pocket_anchor",
    product = "compactmachines:machine_normal",
    blocks = {
      W = "compactmachines:wall",
      X = "minecraft:gold_block",
    },
    layers = {
      { "WWW", "WWW", "WWW" },
      { "WWW", "WXW", "WWW" },
      { "WWW", "WWW", "WWW" },
    },
  },
  machine_large = {
    catalyst = "odd:pocket_anchor",
    product = "compactmachines:machine_large",
    blocks = {
      W = "compactmachines:wall",
      X = "gtceu:aluminium_block",
    },
    layers = {
      { "WWW", "WWW", "WWW" },
      { "WWW", "WXW", "WWW" },
      { "WWW", "WWW", "WWW" },
    },
  },
  machine_giant = {
    catalyst = "odd:pocket_anchor",
    product = "compactmachines:machine_giant",
    blocks = {
      W = "compactmachines:wall",
      X = "minecraft:diamond_block",
    },
    layers = {
      { "WWW", "WWW", "WWW" },
      { "WWW", "WXW", "WWW" },
      { "WWW", "WWW", "WWW" },
    },
  },
  machine_maximum = {
    catalyst = "odd:pocket_anchor",
    product = "compactmachines:machine_maximum",
    blocks = {
      W = "compactmachines:wall",
      X = "minecraft:netherite_block",
    },
    layers = {
      { "WWW", "WWW", "WWW" },
      { "WWW", "WXW", "WWW" },
      { "WWW", "WWW", "WWW" },
    },
  },
}
