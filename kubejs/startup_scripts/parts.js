// The parts that the pack's own gates make (docs/ROADMAP.md, section 7). The recipes are in
// server_scripts/compact_crafting.js and server_scripts/create.js.
StartupEvents.registry('item', event => {
  event.create('odd:miniaturized_frame')
    .displayName('Miniaturized Frame')
    // check_pack: ignore
    .parentModel('odd:block/miniaturized_frame')
    // check_pack: end

  // One mechanism for each voltage tier. Create's own item for a half finished part shows
  // how far the assembly is. The tint tells the tiers apart.
  const mechanism = (tier, tint) => {
    event.create(`odd:${tier}_mechanism`)
      .displayName(`${tier.toUpperCase()} Mechanism`)
      // check_pack: ignore
      .texture('create:item/precision_mechanism')
      // check_pack: end
      .color(0, tint)
    // check_pack: types
    event.create(`odd:incomplete_${tier}_mechanism`, 'create:sequenced_assembly')
      // check_pack: ignore
      .displayName(`Incomplete ${tier.toUpperCase()} Mechanism`)
      .texture('create:item/incomplete_precision_mechanism')
      // check_pack: end
      .color(0, tint)
  }
  mechanism('lv', 0xA0A0A8)
  mechanism('mv', 0x8CC8FF)
})
