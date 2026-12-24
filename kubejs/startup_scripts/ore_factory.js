// The ore factory, the HV source of titanium, tungsten and certus quartz
// (docs/ROADMAP.md, section 5). A GregTech multiblock turns the compressed
// crushed stones of the sieving line into raw ores. The idea of an ore factory
// multiblock comes from Star Technology's scripts, which are under this
// license:
//
// MIT License
//
// Copyright (c) 2023 trulyno
//
// Permission is hereby granted, free of charge, to any person obtaining a copy
// of this software and associated documentation files (the "Software"), to deal
// in the Software without restriction, including without limitation the rights
// to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
// copies of the Software, and to permit persons to whom the Software is
// furnished to do so, subject to the following conditions:
//
// The above copyright notice and this permission notice shall be included in
// all copies or substantial portions of the Software.
//
// THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
// IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
// FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
// AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
// LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
// OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
// SOFTWARE.

// The recipes are in server_scripts/ore_factory.js.
// check_pack: ignore
GTCEuStartupEvents.registry('gtceu:recipe_type', event => {
  // Item inputs, item outputs, fluid inputs, fluid outputs.
  event.create('ore_factory')
    .setEUIO('in')
    .setMaxIOSize(1, 3, 0, 0)
    .setSound(GTSoundEntries.MACERATOR)
})

GTCEuStartupEvents.registry('gtceu:machine', event => {
  // A 3 by 3 by 3 cube of stainless steel casing around a stainless steel
  // gearbox. It runs at HV, so an energy hatch below HV cannot start a recipe.
  event.create('ore_factory', 'multiblock')
    .langValue('Ore Factory')
    .rotationState(RotationState.NON_Y_AXIS)
    .recipeType('ore_factory')
    .appearanceBlock(GTBlocks.CASING_STAINLESS_CLEAN)
    .pattern(definition => FactoryBlockPattern.start()
      .aisle('CCC', 'CCC', 'CCC')
      .aisle('CCC', 'CGC', 'CCC')
      .aisle('CCC', 'CSC', 'CCC')
      .where('S', Predicates.controller(Predicates.blocks(definition.get())))
      .where('G', Predicates.blocks(
        GTBlocks.CASING_STAINLESS_STEEL_GEARBOX.get()))
      .where('C', Predicates.blocks(GTBlocks.CASING_STAINLESS_CLEAN.get())
        .setMinGlobalLimited(14)
        .or(Predicates.abilities(PartAbility.IMPORT_ITEMS)
          .setMinGlobalLimited(1).setMaxGlobalLimited(2))
        .or(Predicates.abilities(PartAbility.EXPORT_ITEMS)
          .setMinGlobalLimited(1).setMaxGlobalLimited(2))
        .or(Predicates.abilities(PartAbility.INPUT_ENERGY)
          .setMinGlobalLimited(1).setMaxGlobalLimited(2))
        .or(Predicates.abilities(PartAbility.MAINTENANCE).setExactLimit(1)))
      .build())
    .workableCasingModel(
      'gtceu:block/casings/solid/machine_casing_clean_stainless_steel',
      'gtceu:block/multiblock/large_miner')
})
// check_pack: end
