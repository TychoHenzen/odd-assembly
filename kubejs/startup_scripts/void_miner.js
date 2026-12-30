// The EV void miner (docs/ROADMAP.md, sections 4 and 5).
// check_pack: ignore
GTCEuStartupEvents.registry('gtceu:recipe_type', event => {
  event.create('void_miner')
    .setEUIO('in')
    .setMaxIOSize(0, 4, 0, 0)
    .setSound(GTSoundEntries.MACERATOR)
})
// check_pack: end

// check_pack: ignore
function voidMinerLimitedAbility(ability) {
  return Predicates.abilities(ability)
    .setMinGlobalLimited(1).setMaxGlobalLimited(2)
}

GTCEuStartupEvents.registry('gtceu:machine', event => {
  event.create('void_miner', 'multiblock')
    .langValue('Tier-One Void Miner')
    .rotationState(RotationState.NON_Y_AXIS)
    .recipeType('void_miner')
    .appearanceBlock(GTBlocks.CASING_STAINLESS_CLEAN)
    .pattern(definition => FactoryBlockPattern.start()
      .aisle('CCCCC', 'CCCCC', 'CCCCC', 'CCCCC', 'CCCCC')
      .aisle('CCCCC', 'CCCCC', 'CCCCC', 'CCCCC', 'CCCCC')
      .aisle('CCCCC', 'CCCCC', 'CCCCC', 'CCCCC', 'CCCCC')
      .aisle('CCCCC', 'CCCCC', 'CCCCC', 'CCCCC', 'CCCCC')
      .aisle('CCCCC', 'CCCCC', 'CCSCC', 'CCGCC', 'CCCCC')
      .where('S', Predicates.controller(Predicates.blocks(definition.get())))
      .where('G',
        Predicates.blocks(GTBlocks.CASING_STAINLESS_STEEL_GEARBOX.get()))
      .where('C', Predicates.blocks(GTBlocks.CASING_STAINLESS_CLEAN.get())
        .setMinGlobalLimited(100)
        .or(voidMinerLimitedAbility(PartAbility.EXPORT_ITEMS))
        .or(voidMinerLimitedAbility(PartAbility.INPUT_ENERGY))
        .or(Predicates.abilities(PartAbility.MAINTENANCE).setExactLimit(1)))
      .build())
    // check_pack: ignore
    .workableCasingModel(
      'gtceu:block/casings/solid/machine_casing_clean_stainless_steel',
      'gtceu:block/multiblock/large_miner')
    // check_pack: end
})
