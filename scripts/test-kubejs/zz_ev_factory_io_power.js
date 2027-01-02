// Test-only ordinary HV packet injection through the real native hatch.
global.oddEvFactoryFixturePower = (() => {
  const Energy = Java.loadClass('com.gregtechceu.gtceu.api.capability.IEnergyContainer')
  const Direction = Java.loadClass('net.minecraft.core.Direction')
  function require(ok, message) { global.oddEvFactorySite.require(ok, message) }
  function supplyPower(server) {
    var machine = global.oddEvFactorySite.energyHatch(server)
    require(machine !== null, 'Missing energy hatch')
    var traits = machine.getTraits().iterator()
    var container = null
    while (traits.hasNext()) {
      var trait = traits.next()
      if (trait instanceof Energy) container = trait
    }
    require(container !== null && container.inputsEnergy(Direction.EAST), 'Native HV energy input absent')
    // Test-only power source injects one normal HV packet through the hatch.
    container.acceptEnergyFromNetwork(Direction.EAST, 512, 1)
  }
  return supplyPower
})()
