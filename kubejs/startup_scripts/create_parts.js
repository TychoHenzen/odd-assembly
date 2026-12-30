StartupEvents.registry('item', event => {
  const part = (name, displayName) => event.create(`odd:${name}`)
    .displayName(displayName)
    // check_pack: ignore
    .texture(`odd:item/${name}`)
    // check_pack: end

  part('mv_grit', 'MV Mechanism Grit')
  part('mv_compacted_core', 'Compacted MV Mechanism Core')
  part('mv_pressed_core', 'Pressed MV Mechanism Core')
  part('mv_blended_core', 'Blended MV Mechanism Core')
  part('sawn_aluminium_rod', 'Sawn Aluminium Rod')
  part('deployed_board', 'Deployed Circuit Board')
  part('glue_bead', 'Glue Bead')
  part('haunted_silica', 'Haunted Silica')
})
