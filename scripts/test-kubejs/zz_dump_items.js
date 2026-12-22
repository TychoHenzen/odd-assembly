// priority: -100000
// Test-server only (not in the pack). Writes registries, tags and GregTech
// machine data to kubejs/exported/ for scripts/check_pack.py and gen_quests.py.

const ExportRegistries = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries')

function exportTags(registry) {
  const tags = {}
  registry.getTags().forEach(pair => {
    const members = []
    pair.getSecond().forEach(holder => members.push(String(registry.getKey(holder.value()))))
    tags[String(pair.getFirst().location())] = members
  })
  return tags
}

function exportIds(registry) {
  const ids = []
  registry.keySet().forEach(id => ids.push(String(id)))
  return ids
}

// Lists the blocks of each preview a multiblock has. GregTech keeps the full list
// of alternatives per position in a protected field, so the previews are all that a
// script can read. check_pack.py accepts any tier of the hatches and coils in them.
function exportStructures(definition) {
  const shapes = {}
  definition.getMatchingShapes().forEach(shape => {
    const blocks = {}
    shape.getBlocks().forEach(layer => layer.forEach(row => row.forEach(info => {
      if (info != null) blocks[String(info.getBlockState().getBlock().getId())] = true
    })))
    const ids = Object.keys(blocks).filter(id => id != 'minecraft:air').sort()
    shapes[ids.join()] = ids
  })
  return Object.keys(shapes).map(key => shapes[key])
}

ServerEvents.loaded(event => {
  JsonIO.write('kubejs/exported/item_ids.json', { ids: Item.getTypeList() })
  // Blocks whose item has another ID, such as redstone_wire, which redstone places.
  const blockItems = {}
  ExportRegistries.BLOCK.keySet().forEach(id => {
    const item = String(ExportRegistries.ITEM.getKey(ExportRegistries.BLOCK.get(id).asItem()))
    if (item != 'minecraft:air' && item != String(id)) blockItems[String(id)] = item
  })
  JsonIO.write('kubejs/exported/block_ids.json', { ids: exportIds(ExportRegistries.BLOCK), items: blockItems })
  // Every recipe type, including those whose recipes a script removed completely.
  JsonIO.write('kubejs/exported/recipe_type_ids.json', { ids: exportIds(ExportRegistries.RECIPE_SERIALIZER) })
  const buckets = {}
  ExportRegistries.FLUID.keySet().forEach(id => {
    const bucket = String(ExportRegistries.ITEM.getKey(ExportRegistries.FLUID.get(id).getBucket()))
    if (bucket != 'minecraft:air') buckets[String(id)] = bucket
  })
  JsonIO.write('kubejs/exported/fluid_ids.json', { ids: exportIds(ExportRegistries.FLUID), buckets: buckets })
  JsonIO.write('kubejs/exported/item_tags.json', { tags: exportTags(ExportRegistries.ITEM) })
  JsonIO.write('kubejs/exported/fluid_tags.json', { tags: exportTags(ExportRegistries.FLUID) })
  JsonIO.write('kubejs/exported/block_tags.json', { tags: exportTags(ExportRegistries.BLOCK) })

  const machines = []
  GTRegistries.MACHINES.values().forEach(definition => {
    const types = []
    const recipeTypes = definition.getRecipeTypes()
    if (recipeTypes != null) recipeTypes.forEach(type => { if (type != null) types.push(String(type.registryName)) })
    // A machine drops the outputs past its limit, for example a steam macerator's byproducts.
    const limits = {}
    definition.getRecipeOutputLimits().forEach((capability, limit) => { limits[String(capability.name)] = limit })
    const multiblock = definition.getMatchingShapes !== undefined
    machines.push({
      id: String(definition.getId()),
      tier: definition.getTier(),
      recipe_types: types,
      output_limits: limits,
      multiblock: multiblock,
      generator: multiblock && definition.isGenerator(),
      structures: multiblock ? exportStructures(definition) : []
    })
  })
  const types = []
  GTRegistries.RECIPE_TYPES.values().forEach(type => {
    const proxies = []
    type.getProxyRecipes().keySet().forEach(proxy => proxies.push(String(ExportRegistries.RECIPE_TYPE.getKey(proxy))))
    types.push({ id: String(type.registryName), group: String(type.group), proxies: proxies })
  })
  const coils = []
  GTCEuAPI.HEATING_COILS.forEach((coil, block) => {
    coils.push({ id: String(block.get().getId()), temperature: coil.getCoilTemperature() })
  })
  // What a fluid drilling rig can find under a chunk. GregTech picks one vein by weight
  // for every 8 by 8 chunks, and a rule such as "deserts only" can raise a weight of 0.
  const veins = []
  GTRegistries.BEDROCK_FLUID_DEFINITIONS.values().forEach(vein => {
    const dimensions = []
    vein.getDimensionFilter().forEach(key => dimensions.push(String(key.location())))
    veins.push({
      fluid: String(ExportRegistries.FLUID.getKey(vein.getStoredFluid().get())),
      weight: vein.getWeight(),
      dimensions: dimensions
    })
  })
  JsonIO.write('kubejs/exported/gt_machines.json', { machines: machines, recipe_types: types, coils: coils, fluid_veins: veins })
})
