// Test worlds are disposable, but their saved spawn origin is authoritative.
// This read-only command refuses to build fixtures on a different island.
ServerEvents.commandRegistry(event => {
  const command = event.commands.literal('odd_test_origin')
    .requires(source => source.hasPermission(2)).executes(context => {
      const server = context.source.server, data = server.persistentData
      const xKey = 'odd_spawn_boundary_center_x'
      const zKey = 'odd_spawn_boundary_center_z'
      if (!!data.contains(xKey) !== !!data.contains(zKey)) return 0
      let x, z
      if (data.contains(xKey)) {
        x = data.getInt(xKey)
        z = data.getInt(zKey)
      } else {
        const sky = Java.loadClass(
          'de.melanx.skyblockbuilder.data.SkyblockSavedData')
        const spawn = sky.get(server.overworld()).getSpawn()
        const center = spawn.getIsland().getCenter()
        x = Math.floor(center.x / 16)
        z = Math.floor(center.z / 16)
      }
      if (x !== 0 || z !== 0) {
        console.error(`ODD_TURTLE_ORIGIN refused starter chunk ${x},${z}`)
        return 0
      }
      console.info('ODD_TURTLE_ORIGIN verified starter chunk 0,0')
      return 1
    })
  event.register(command)
})
