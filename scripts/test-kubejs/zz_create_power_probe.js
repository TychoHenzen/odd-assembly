// Verification-only: actual GT steam turbine -> tin cable -> C&A motor -> Create press.
(() => {
const Pos = Java.loadClass('net.minecraft.core.BlockPos');
const Dir = Java.loadClass('net.minecraft.core.Direction');
const Machine = Java.loadClass('com.gregtechceu.gtceu.api.machine.MetaMachine');
const Tag = Java.loadClass('net.minecraft.nbt.CompoundTag');
const FluidStack = Java.loadClass('net.minecraftforge.fluids.FluidStack');
const Action = Java.loadClass('net.minecraftforge.fluids.capability.IFluidHandler$FluidAction');
const points = {source: [66,100,66], cable: [67,100,66], motor: [68,100,66],
    press: [69,100,66], depot: [69,98,66]};
const state = {phase: 'idle', ticks: 0, motor: null, press: null, depot: null, source: null};
const id = stack => String(stack.id);
const count = stack => Number(stack.getClass().getMethod('m_41613_', []).invoke(stack, []));
const held = () => state.depot.getHeldItem();
const energy = () => Number(state.motor.getEnergyStorage().getEnergyStored());
const motorSpeed = () => Math.abs(Number(state.motor.getGeneratedSpeed()));
const pressSpeed = () => Math.abs(Number(state.press.getSpeed()));
const steam = () => Number(state.source.importFluids.getFluidInTank(0).getAmount());
function must(ok, message) { if (!ok) throw new Error(message); }
function at(server, name) {
    const point = points[name];
    return server.overworld().getBlock(point[0], point[1], point[2]);
}
function set(server, name, block) {
    server.runCommandSilent('execute in minecraft:overworld run setblock ' + points[name].join(' ') + ' ' + block);
    must(String(at(server,name).id) === block.split('[')[0], 'cannot place ' + name + ' ' + block);
}
function stage(server) {
    set(server,'source','gtceu:lv_steam_turbine');
    set(server,'motor','createaddition:electric_motor[facing=east]');
    set(server,'press','create:mechanical_press[facing=east]');
    set(server,'depot','create:depot');
    set(server,'cable','gtceu:tin_single_cable');
    state.source = Machine.getMachine(server.overworld(), new Pos(66,100,66));
    state.source.setFrontFacing(Dir.EAST);
    must(String(state.source.getFrontFacing()) === String(Dir.EAST), 'turbine front not facing cable');
    const cable = at(server,'cable').getEntity();
    cable.setConnection(Dir.WEST,true,false);
    cable.setConnection(Dir.EAST,true,false);
    must(Number(cable.getNumConnections()) === 2, 'cable must join only turbine and motor');
    state.motor = at(server,'motor').getEntity();
    state.press = at(server,'press').getEntity();
    state.depot = at(server,'depot').getEntity();
    must(state.motor.setRPM(32), 'motor rejected 32 rpm');
    state.depot.setHeldItem(Item.of('minecraft:iron_ingot'));
    must(id(held()) === 'minecraft:iron_ingot' && count(held()) === 1, 'depot input not seeded');
    state.phase = 'unpowered'; state.ticks = 0;
}
function fillSteam() {
    // Forge 47.4.32's static loader chooses the exact Fluid,int constructor internally.
    const tank = state.source.importFluids;
    const amount = Math.min(16000, Number(tank.getTankCapacity(0)));
    must(amount >= 6400, 'unexpected steam input capacity=' + amount);
    const tag = new Tag();
    tag.putString('FluidName','gtceu:steam'); tag.putInt('Amount',amount);
    const steamStack = FluidStack.loadFluidStackFromNBT(tag);
    must(Number(steamStack.getAmount()) === amount, 'Forge did not resolve actual steam');
    must(tank.isFluidValid(0,steamStack), 'turbine rejects steam as a valid fuel');
    const inserted = Number(tank.fill(steamStack, Action.EXECUTE));
    console.info('ODD_CREATE_POWER TRACE steam input capacity=' + amount + ' capability=' + tank.getCapabilityIO() + ' inserted=' + inserted + ' stored=' + steam());
    // This fixture supplies actual fuel, not electricity; fluid pipe IO is not under test.
    if (steam() < 6400) tank.setFluidInTank(0,steamStack);
    must(steam() >= 6400 && steam() <= amount, 'actual turbine fuel not seeded, stored=' + steam());
    return steam();
}
function tick(server) {
    state.ticks++;
    if (state.phase === 'loading') { if (state.ticks >= 20) stage(server); return; }
    if (state.phase === 'unpowered') {
        must(motorSpeed() === 0 && pressSpeed() === 0 && energy() === 0, 'pre-fuel machine moving or charged');
        must(id(held()) === 'minecraft:iron_ingot', 'unpowered input changed');
        if (state.ticks < 40) return;
        console.info('ODD_CREATE_POWER PASS no-starter-power');
        state.initialSteam = fillSteam(); state.phase = 'powered'; state.ticks = 0; return;
    }
    if (state.phase === 'powered') {
        if (motorSpeed() > 0 && pressSpeed() > 0 && energy() > 0) {
            state.observed = [motorSpeed(), pressSpeed(), energy()];
        }
        if (id(held()) !== 'gtceu:iron_plate') return;
        must(count(held()) === 1 && state.observed && steam() < state.initialSteam, 'output without measured steam/rotation');
        console.info('ODD_CREATE_POWER PASS steam-cable-motor-press observed=' + state.observed.join('/') + ' steam=' + steam());
        fillSteam(); set(server,'cable','minecraft:air'); state.phase = 'drain'; state.ticks = 0; return;
    }
    if (state.phase === 'drain') {
        if (motorSpeed() !== 0 || pressSpeed() !== 0) return;
        must(steam() > 0 && String(at(server,'cable').id) === 'minecraft:air', 'source absent after disconnect');
        state.depot.setHeldItem(Item.of('minecraft:iron_ingot'));
        state.phase = 'disconnected'; state.ticks = 0; return;
    }
    must(motorSpeed() === 0 && pressSpeed() === 0 && id(held()) === 'minecraft:iron_ingot' && count(held()) === 1, 'disconnected press moved or processed');
    if (state.ticks >= 100) {
        must(steam() > 0 && String(at(server,'cable').id) === 'minecraft:air', 'source or cable changed during disconnected control');
        console.info('ODD_CREATE_POWER PASS disconnected-stops-load'); state.phase = 'done';
    }
}
ServerEvents.commandRegistry(event => {
    event.register(event.commands.literal('odd_test_create_power').requires(source => source.hasPermission(2)).executes(context => {
        const server = context.source.server;
        if (state.phase !== 'idle') return 0;
        server.runCommandSilent('execute in minecraft:overworld run forceload add 64 64');
        state.phase = 'loading'; state.ticks = 0; state.deadline = Date.now() + 150000; return 1;
    }));
});
ServerEvents.tick(event => {
    if (['idle','done','failed'].includes(state.phase)) return;
    try {
        must(state.ticks < 1000 && Date.now() < state.deadline, 'timeout ' + state.phase + ' rpm=' + (state.motor ? motorSpeed() : 'unplaced') + ' press=' + (state.press ? pressSpeed() : 'unplaced') + ' held=' + (state.depot ? id(held()) : 'unplaced'));
        tick(event.server);
    } catch (error) { console.error('ODD_CREATE_POWER FAILED ' + state.phase + ' ' + error); state.phase = 'failed'; }
});
})();
