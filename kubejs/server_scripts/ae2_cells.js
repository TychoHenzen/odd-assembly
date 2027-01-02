// One cell size per voltage tier. 1k and 4k both belong to MV.
const CELL_EU_PER_TICK = { mv: 120, hv: 480, ev: 1920, iv: 7680, luv: 30720, zpm: 122880, uv: 491520, uhv: 1966080 }

ServerEvents.recipes(event => {
  const cell = (item, tier, inputs) => {
    event.remove({ output: item })
    event.recipes.gtceu.assembler(`odd:${item.split(':')[1]}`)
      .itemInputs(inputs)
      .inputFluids('gtceu:soldering_alloy 144')
      .itemOutputs(item)
      .duration(400)
      .EUt(CELL_EU_PER_TICK[tier])
  }
  cell('ae2:cell_component_1k', 'mv',
    ['2x ae2:logic_processor', '#gtceu:circuits/lv', '4x #forge:plates/certus_quartz'])
  let smaller = 'ae2:cell_component_1k'
  const bigger = (item, tier, chip) => {
    cell(item, tier, [`3x ${smaller}`, chip, `#gtceu:circuits/${tier}`])
    smaller = item
  }
  bigger('ae2:cell_component_4k', 'mv', 'ae2:calculation_processor')
  bigger('ae2:cell_component_16k', 'hv', 'ae2:calculation_processor')
  bigger('ae2:cell_component_64k', 'ev', 'ae2:calculation_processor')
  smaller = 'ae2:cell_component_256k' // IV is finished in ae2_iv.js.
  bigger('megacells:cell_component_1m', 'luv', 'megacells:accumulation_processor')
  bigger('megacells:cell_component_4m', 'zpm', 'megacells:accumulation_processor')
  bigger('megacells:cell_component_16m', 'uv', 'megacells:accumulation_processor')
  bigger('megacells:cell_component_64m', 'uhv', 'megacells:accumulation_processor')
  // ASSUMPTION: GregTech has no recipes past UHV in this pack yet, so the last cell only
  // takes two circuits of the tier before it. The endgame milestone sets its real cost.
  cell('megacells:cell_component_256m', 'uhv',
    ['3x megacells:cell_component_64m', 'megacells:accumulation_processor', '2x #gtceu:circuits/uhv'])
})
