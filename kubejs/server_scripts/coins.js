// The coins of the shop (docs/ROADMAP.md, section 11). startup_scripts/coins.js makes the
// items, and config/lightmanscurrency/MasterCoinList.json sets that ten coins of one tier are
// worth one coin of the next.
//
// Making a coin must cost about as much as the ten smaller coins that it changes into.
// Otherwise everybody would mint the cheapest one. scripts/quests/gen_quests.py works the
// costs out from these recipes and fails when they drift apart.

// Plates used, coins made, and the voltage tier of the forming press.
// ASSUMPTION: the bronze coin runs at ULV power, because GregTech has no steam forming press.
// Steam players get their coins from quests.
// ASSUMPTION: the coins above stainless steel get their real numbers with the milestone of
// their tier, because their metals are out of reach before that.
// The stainless steel coin takes 14 plates, so that minting it costs what ten
// aluminium coins cost (a plate is worth about 10, an aluminium coin about 14).
const COIN_RECIPES = {
  bronze: [1, 4, 7],
  steel: [3, 2, 30],
  aluminium: [4, 1, 120],
  stainless_steel: [14, 1, 480],
  titanium: [42, 1, 1920],
  tungsten_steel: [16, 1, 7680],
  rhodium_plated_palladium: [16, 1, 30720],
  naquadah_alloy: [16, 1, 122880],
  darmstadtium: [16, 1, 491520],
  neutronium: [16, 1, 1966080]
}

// The mod's own coins, which are not part of the chain.
const OLD_COINS = ['copper', 'iron', 'gold', 'emerald', 'diamond', 'netherite']

ServerEvents.recipes(event => {
  event.shaped('odd:coin_mold', ['F', 'M'], { F: '#gtceu:tools/crafting_files', M: 'gtceu:empty_mold' })

  Object.keys(COIN_RECIPES).forEach(metal => {
    const numbers = COIN_RECIPES[metal]
    event.recipes.gtceu.forming_press(`odd:${metal}_coin`)
      .itemInputs(`${numbers[0]}x #forge:plates/${metal}`)
      .notConsumable('odd:coin_mold')
      .itemOutputs(`${numbers[1]}x odd:${metal}_coin`)
      .duration(100)
      .EUt(numbers[2])
  })

  // check_pack: types
  event.remove({ type: 'lightmanscurrency:coin_mint' })
  // check_pack: end
  OLD_COINS.forEach(coin => {
    event.remove({ output: `lightmanscurrency:coinpile_${coin}` })
    event.remove({ output: `lightmanscurrency:coinblock_${coin}` })
    event.remove({ output: `lightmanscurrency:coin_${coin}` })
  })
})

ServerEvents.tags('item', event => {
  // check_pack: tags
  const hidden = 'c:hidden_from_recipe_viewers'
  // check_pack: end
  OLD_COINS.forEach(coin => event.add(hidden, [`lightmanscurrency:coin_${coin}`,
    `lightmanscurrency:coinpile_${coin}`, `lightmanscurrency:coinblock_${coin}`]))
  event.add(hidden, 'lightmanscurrency:coinmint')
})
