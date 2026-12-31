// Read-only diagnostic of the exact native recipe, actual grid and menu result.
global.oddEvDiagnostic = (() => {
  function craft() { return global.oddEvCraft }
  function describe(descStack) {
    var descCraft = craft()
    return descCraft.empty(descStack) ? 'EMPTY' :
      `${descCraft.id(descStack)}*${descCraft.count(descStack)}`
  }
  function liveRecipe(lookupSpec) {
    var lookupCraft = craft(), lookupLevel = lookupSpec.level
    var Resource = Java.loadClass('net.minecraft.resources.ResourceLocation')
    var lookupName = lookupSpec.target.split(':')[1]
    var lookupId = new Resource(`odd:extended_crafting/ev_${lookupName}`)
    var manager = lookupCraft.call(lookupLevel,
      ['getRecipeManager', 'm_7465_'], [])
    var hit = lookupCraft.call(manager, ['byKey', 'm_44043_'], [lookupId])
    lookupCraft.require(hit.isPresent(), `Missing native recipe ${lookupId}`)
    return { manager: manager, recipe: hit.get() }
  }
  function grid(gSpec, gStage) {
    var gMismatch = [], gRow = []
    for (var gi = 0; gi < 49; ++gi) {
      var actual = describe(gSpec.handler.getStackInSlot(gi))
      var expected = gi < gStage ? `${gSpec.items[gi]}*1` : 'EMPTY'
      if (actual !== expected) gMismatch.push(gi)
      gRow.push(`${gi}:${expected}>${actual}`)
      if ((gi + 1) % 7 === 0) {
        console.info(`ODD_EV_DIAG GRID ${gStage} ${gRow.join(' ')}`)
        gRow = []
      }
    }
    console.info(`ODD_EV_DIAG ${gStage} gridMismatch=` +
      gMismatch.join(','))
  }
  function nativeMatch(mRecipe, mHandler, mStage) {
    var mCraft = craft(), mMismatch = []
    var ingredients = mCraft.call(mRecipe, ['getIngredients', 'm_7527_'], [])
    mCraft.require(ingredients.size() === 49,
      'Live recipe input count is not 49')
    for (var mi = 0; mi < 49; ++mi) {
      if (!ingredients.get(mi).test(mHandler.getStackInSlot(mi))) {
        mMismatch.push(mi)
      }
    }
    console.info(`ODD_EV_DIAG ${mStage} ingredientMismatch=` +
      mMismatch.join(','))
    var matched = mRecipe.matches(mHandler)
    console.info(`ODD_EV_DIAG ${mStage} nativeMatches=${matched}`)
  }
  function inspect(iSpec, iMenu, iStage) {
    var iCraft = craft(), live = liveRecipe(iSpec)
    var recipe = live.recipe
    nativeMatch(recipe, iSpec.handler, iStage)
    var width = recipe.getWidth(), height = recipe.getHeight()
    var tier = recipe.getTier()
    console.info(`ODD_EV_DIAG ${iSpec.target} ${iStage} tier=${tier} ` +
      `${width}x${height}`)
    var iSlot = iCraft.call(iMenu, ['getSlot', 'm_38853_'], [1])
    var container = iSlot.container || iSlot.f_40218_
    var type = iCraft.call(recipe, ['getType', 'm_6671_'], [])
    var found = iCraft.call(live.manager, ['getRecipeFor', 'm_44015_'],
      [type, container, iSpec.level])
    var selected = found.isPresent() ?
      String(iCraft.call(found.get(), ['getId', 'm_6423_'], [])) : 'NONE'
    console.info(`ODD_EV_DIAG ${iStage} selected=${selected}`)
  }
  function menu(uSpec, uStage) {
    var Menu = Java.loadClass(
      'com.blakebr0.extendedcrafting.container.EliteTableContainer')
    var inv = craft().inventory(uSpec.player)
    function newMenu() { return Menu.create(0, inv, uSpec.handler, uSpec.at) }
    var uMenu = newMenu()
    var uCraft = craft(), outputSlot, output
    try {
      outputSlot = uCraft.call(uMenu, ['getSlot', 'm_38853_'], [0])
      output = describe(uCraft.call(outputSlot, ['getItem', 'm_7993_'], []))
      console.info(`ODD_EV_DIAG ${uSpec.target} ${uStage} output=${output}`)
      grid(uSpec, uStage)
      inspect(uSpec, uMenu, uStage)
    } catch (uError) {
      // Fail CI if diagnostics break; still run the original assertions.
      console.error(`ODD_EV_DIAG ${uStage} instrumentation failed: ${uError}`)
    }
    return uMenu
  }
  return { menu: menu }
})()
