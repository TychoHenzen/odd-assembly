// Test-only supply for the pinned GT cleanroom's native 5x5x5 minimum shell.
// 89 X cells: 87 plain casings, one energy hatch and one maintenance hatch.
// Eight F filters and the actual crafted controller occupy the roof interior.
global.oddEvCleanroomSupply = (() => {
  const bill = [
    ['gtceu:plascrete', 87], ['gtceu:filter_casing', 8],
    ['gtceu:lv_energy_input_hatch', 1], ['gtceu:maintenance_hatch', 1]
  ]
  function supply(fake) {
    var supplyCraft = global.oddEvCraft, supplyInv = supplyCraft.inventory(fake)
    for (var billIndex = 0; billIndex < bill.length; ++billIndex) {
      var material = bill[billIndex]
      for (var unitIndex = 0; unitIndex < material[1]; ++unitIndex) {
        var stack = Item.of(material[0])
        var added = supplyCraft.call(supplyInv, ['add', 'm_36054_'], [stack])
        supplyCraft.require(added && supplyCraft.empty(stack),
          `No space for cleanroom supply ${material[0]}`)
      }
    }
  }
  return supply
})()
