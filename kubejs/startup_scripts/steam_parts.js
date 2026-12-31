// Parts made in the steam and pyrolyse machines.
StartupEvents.registry('item', event => {
  event.create('odd:coke_oven_coke')
    .displayName('Coke Oven Coke')
    // check_pack: ignore
    .texture('odd:item/coke_oven_coke')
    // check_pack: end
  event.create('odd:crushed_rock')
    .displayName('Crushed Rock')
    // check_pack: ignore
    .texture('odd:item/crushed_rock')
    // check_pack: end
  event.create('odd:forged_steel_plate')
    .displayName('Forged Steel Plate')
    // check_pack: ignore
    .texture('odd:item/forged_steel_plate')
    // check_pack: end
  event.create('odd:pyrolyse_oven_liner')
    .displayName('Pyrolyse Oven Liner')
    // check_pack: ignore
    .texture('odd:item/pyrolyse_oven_liner')
    // check_pack: end
})
