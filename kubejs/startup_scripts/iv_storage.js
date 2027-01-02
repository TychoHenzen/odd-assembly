// The timed Ender Crafter gate for IV storage (docs/ROADMAP.md, section 7.2).
StartupEvents.registry('item', event => {
  event.create('odd:iv_storage_substrate')
    .displayName('IV Storage Substrate')
    // check_pack: ignore
    .texture('odd:item/iv_storage_substrate')
    // check_pack: end
})
