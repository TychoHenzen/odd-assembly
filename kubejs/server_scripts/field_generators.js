// Field generators (docs/ROADMAP.md, section 7.1). A field generator should
// come from a field, so every recipe for the HV one and for each higher one
// takes an odd:field_core on top of what GregTech asks. The cores come from a
// miniaturization field (scripts/gen_fields.py), and the catalyst of that field
// comes from combination crafting (combination_crafting.js).
//
// scripts/checks/field_core.py reads the exported recipes after a boot and
// fails when a recipe for one of these machines has no core.

// ASSUMPTION: GregTech ships field generators up to UV, and the pack has none
// above it. A tier that has no recipe makes the filters below match nothing,
// so a longer list would do no harm.
const FIELD_GENERATOR_TIERS = ['hv', 'ev', 'iv', 'luv', 'zpm', 'uv']

ServerEvents.recipes(event => {
  // check_pack: ignore
  // gtceu:sized is an ingredient type of GregTech's recipe JSON, not a recipe
  // type.
  const core = Java.loadClass('com.google.gson.JsonParser')
    .parseString(JSON.stringify({
      content: {
        type: 'gtceu:sized',
        count: 1,
        ingredient: { item: 'odd:field_core' }
      }
    }))
  // check_pack: end

  FIELD_GENERATOR_TIERS.forEach(tier => {
    // The hand recipe fills all nine cells of the grid, so a core has no cell
    // left to take. The assembler of the tier makes the machine.
    event.remove({ id: `gtceu:shaped/field_generator_${tier}` })
    // The assembler makes the HV, EV and IV machines, and the assembly line
    // the three above.
    ;['assembler', 'assembly_line'].forEach(type => {
      const id = `gtceu:${type}/field_generator_${tier}`
      event.forEachRecipe({ id: id }, recipe => {
        // ASSUMPTION: Rhino cannot pick between add(String) and
        // add(JsonElement), so the overload is named.
        const items = recipe.json.getAsJsonObject('inputs')
          .getAsJsonArray('item')
        items['add(com.google.gson.JsonElement)'](core.deepCopy())
        recipe.save()
      })
    })
  })
})
