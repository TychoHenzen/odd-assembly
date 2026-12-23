// One coin for each GregTech tier (docs/ROADMAP.md, section 11). Lightman's Currency reads
// their order and exchange rate from config/lightmanscurrency/MasterCoinList.json, and
// server_scripts/coins.js has the recipes.
StartupEvents.registry('item', event => {
  // All coins share one texture, and the tint tells the metals apart.
  const coin = (metal, name, tint) => event.create(`odd:${metal}_coin`)
    .displayName(`${name} Coin`)
    // check_pack: ignore
    .texture('lightmanscurrency:item/coin_iron')
    // check_pack: end
    .color(0, tint)
  coin('bronze', 'Bronze', 0xE08040)
  coin('steel', 'Steel', 0x909098)
  coin('aluminium', 'Aluminium', 0x80C8F0)
  coin('stainless_steel', 'Stainless Steel', 0xD0D0E8)
  coin('titanium', 'Titanium', 0xDCA0F0)
  coin('tungsten_steel', 'Tungstensteel', 0x6070B0)
  coin('rhodium_plated_palladium', 'Rhodium-Plated Palladium', 0xF0B0B0)
  coin('naquadah_alloy', 'Naquadah Alloy', 0x508850)
  coin('darmstadtium', 'Darmstadtium', 0x78A078)
  coin('neutronium', 'Neutronium', 0xF8F8F8)
  event.create('odd:coin_mold')
    .displayName('Coin Mold')
    // check_pack: ignore
    .texture('gtceu:item/ingot_casting_mold')
    // check_pack: end
    .color(0, 0xF0D080)
})
