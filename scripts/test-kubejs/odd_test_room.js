// The command "odd_test_room" makes a large Compact Machines room without a player, for the
// group "world" of test-turtles.ps1. The mod deletes every item outside of a room. A world
// gets one room only, and the mod always puts the first one in the same place.
ServerEvents.commandRegistry(event => {
  event.register(event.commands.literal('odd_test_room').requires(source => source.hasPermission(2)).executes(context => {
    const server = context.source.server
    if (!server.persistentData.contains('odd_test_room')) {
      const room = Java.loadClass('dev.compactmods.machines.room.Rooms').createNew(
        server, Java.loadClass('dev.compactmods.machines.api.room.RoomSize').LARGE,
        Java.loadClass('java.util.UUID').randomUUID())
      server.persistentData.putString('odd_test_room', String(room))
    }
    console.info(`odd_test_room is at ${server.persistentData.getString('odd_test_room')}`)
    return 1
  }))
})
