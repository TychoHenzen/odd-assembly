// Parts made in the steam and pyrolyse machines.
StartupEvents.registry('item', event => {
  event.create('odd:coke_oven_coke')
    .displayName('Coke Oven Coke')
    // check_pack: ignore
    .texture('gtceu:item/coke_gem')
    // check_pack: end
  event.create('odd:crushed_rock')
    .displayName('Crushed Rock')
    // check_pack: ignore
    .texture('gtceu:item/stone_dust')
    // check_pack: end
  event.create('odd:forged_steel_plate')
    .displayName('Forged Steel Plate')
    // check_pack: ignore
    .texture('gtceu:item/steel_plate')
    // check_pack: end
  event.create('odd:pyrolyse_oven_liner')
    .displayName('Pyrolyse Oven Liner')
    // check_pack: ignore
    .texture('gtceu:item/iron_plate')
    // check_pack: end
})
