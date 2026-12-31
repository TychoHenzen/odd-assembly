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
      L = "odd:packed_core_lid",
      C = "odd:canned_core_corner",
      P = "gtceu:steel_gearbox",
    },
    layers = {
      { "CLC", "LLL", "CLC" },
      { "PHP", "HXH", "PHP" },
      { "CLC", "LLL", "CLC" },
    },
  },
  thermal_core = {
    catalyst = "minecraft:blaze_powder",
    product = "odd:thermal_core",
    blocks = {
      H = "gtceu:mv_machine_hull",
      X = "odd:wiring_harness",
      L = "odd:packed_core_lid",
      C = "odd:canned_core_corner",
      P = "gtceu:cupronickel_coil_block",
    },
    layers = {
      { "CLC", "LLL", "CLC" },
      { "PHP", "HXH", "PHP" },
      { "CLC", "LLL", "CLC" },
    },
  },
  reaction_core = {
    catalyst = "bloodmagic:blankslate",
    product = "odd:reaction_core",
    blocks = {
      H = "gtceu:mv_machine_hull",
      X = "odd:wiring_harness",
      L = "odd:packed_core_lid",
      C = "odd:canned_core_corner",
      P = "gtceu:solid_machine_casing",
    },
    layers = {
      { "CLC", "LLL", "CLC" },
      { "PHP", "HXH", "PHP" },
      { "CLC", "LLL", "CLC" },
    },
  },
  logic_core = {
    catalyst = "ae2:charged_certus_quartz_crystal",
    product = "odd:logic_core",
    blocks = {
      H = "gtceu:mv_machine_hull",
      X = "odd:wiring_harness",
      L = "odd:packed_core_lid",
      C = "odd:canned_core_corner",
      P = "computercraft:computer_normal",
    },
    layers = {
      { "CLC", "LLL", "CLC" },
      { "PHP", "HXH", "PHP" },
      { "CLC", "LLL", "CLC" },
    },
  },
  field_core = {
    catalyst = "odd:field_catalyst",
    product = "odd:field_core",
    blocks = {
      M = "botania:manasteel_block",
      H = "gtceu:hv_machine_hull",
      E = "gtceu:hv_machine_casing",
      X = "odd:wiring_harness",
    },
    layers = {
      { "MMM", "MHM", "MMM" },
      { "HEH", "EXE", "HEH" },
      { "MMM", "MHM", "MMM" },
    },
  },
  ev_motor_core = {
    catalyst = "odd:field_catalyst",
    product = "odd:ev_motor_core",
    blocks = {
      T = "gtceu:titanium_frame",
      H = "gtceu:ev_machine_hull",
      X = "odd:wiring_harness",
    },
    layers = {
      { "TTT-T", "T---T", "T---T", "T---T", "TTTTT" },
      { "T---T", "-HHH-", "H---H", "-HHH-", "T---T" },
      { "T---T", "H---H", "H-X-H", "H---H", "T---T" },
      { "T---T", "-HHH-", "H---H", "-HHH-", "T---T" },
      { "TTTTT", "T---T", "T---T", "T---T", "TTTTT" },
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
