// Read-only diagnostic of the exact native recipe, actual grid and menu result.
global.oddEvDiagnostic = (() => {
  function craft() { return global.oddEvCraft }
  function describe(stack) {
    const c = craft()
    return c.empty(stack) ? 'EMPTY' : `${c.id(stack)}*${c.count(stack)}`
  }
  function liveRecipe(spec) {
    const c = craft(), level = spec.level
    const Resource = Java.loadClass('net.minecraft.resources.ResourceLocation')
    const name = spec.target.split(':')[1]
    const id = new Resource(`odd:extended_crafting/ev_${name}`)
    const manager = c.call(level, ['getRecipeManager', 'm_7465_'], [])
    const hit = c.call(manager, ['byKey', 'm_44043_'], [id])
    c.require(hit.isPresent(), `Missing native recipe ${id}`)
    return { manager: manager, recipe: hit.get() }
  }
  function grid(spec, stage) {
    const mismatches = []
    let row = []
    for (let i = 0; i < 49; ++i) {
      const actual = describe(spec.handler.getStackInSlot(i))
      const expected = i < stage ? `${spec.items[i]}*1` : 'EMPTY'
      if (actual !== expected) mismatches.push(i)
      row.push(`${i}:${expected}>${actual}`)
      if ((i + 1) % 7 === 0) {
        console.info(`ODD_EV_DIAG GRID ${stage} ${row.join(' ')}`)
        row = []
      }
    }
    console.info(`ODD_EV_DIAG ${stage} gridMismatch=${mismatches.join(',')}`)
  }
  function nativeMatch(recipe, handler, stage) {
    const c = craft(), mismatches = []
    const ingredients = c.call(recipe, ['getIngredients', 'm_7527_'], [])
    c.require(ingredients.size() === 49, 'Live recipe input count is not 49')
    for (let i = 0; i < 49; ++i) {
      if (!ingredients.get(i).test(handler.getStackInSlot(i))) {
        mismatches.push(i)
      }
    }
    console.info(`ODD_EV_DIAG ${stage} ingredientMismatch=` +
      mismatches.join(','))
    const match = recipe.matches(handler)
    console.info(`ODD_EV_DIAG ${stage} nativeMatches=${match}`)
  }
  function inspect(spec, menu, stage) {
    const c = craft(), live = liveRecipe(spec), recipe = live.recipe
    nativeMatch(recipe, spec.handler, stage)
    const width = recipe.getWidth(), height = recipe.getHeight()
    const tier = recipe.getTier()
    console.info(`ODD_EV_DIAG ${spec.target} ${stage} tier=${tier} ` +
      `${width}x${height}`)
    const slot = c.call(menu, ['getSlot', 'm_38853_'], [1])
    const container = slot.container || slot.f_40218_
    const type = c.call(recipe, ['getType', 'm_6671_'], [])
    const found = c.call(live.manager, ['getRecipeFor', 'm_44015_'],
      [type, container, spec.level])
    const id = found.isPresent() ?
      String(c.call(found.get(), ['getId', 'm_6423_'], [])) : 'NONE'
    console.info(`ODD_EV_DIAG ${stage} selected=${id}`)
  }
  function menu(spec, stage) {
    const Menu = Java.loadClass(
      'com.blakebr0.extendedcrafting.container.EliteTableContainer')
    const inv = craft().inventory(spec.player)
    function newMenu() { return Menu.create(0, inv, spec.handler, spec.at) }
    const actual = newMenu()
    try {
      const c = craft(), slot = c.call(actual, ['getSlot', 'm_38853_'], [0])
      const output = describe(c.call(slot, ['getItem', 'm_7993_'], []))
      console.info(`ODD_EV_DIAG ${spec.target} ${stage} output=${output}`)
      grid(spec, stage)
      inspect(spec, actual, stage)
    } catch (error) {
      // Fail CI if diagnostics break; still run the original assertions.
      console.error(`ODD_EV_DIAG ${stage} instrumentation failed: ${error}`)
    }
    return actual
  }
  return { menu: menu }
})()
