"""Recipe types grouped by the crafting form that owns them."""

# Each form is the set of recipe types that belong to it.
FORMS = {
    "hammer": {"exnihilosequentia:crushing"},
    "crook": {"exnihilosequentia:harvest"},
    "crucible": {"exnihilosequentia:melting"},
    "composting": {"exnihilosequentia:compost"},
    "barrel solidifying": {"exnihilosequentia:solidifying"},
    "falling anvil": {"lychee:block_crushing"},
    "charger": {"ae2:charger"},
    "crafts in water": {"ae2:transform"},
    "entropy manipulator": {"ae2:entropy"},
    "bender": {"gtceu:bender"},
    "wiremill": {"gtceu:wiremill"},
    "extruder": {"gtceu:extruder"},
    "crushing wheels and millstone": {"create:crushing", "create:milling"},
    "mechanical press and basin compacting": {"create:compacting", "create:pressing"},
    "mechanical mixer": {"create:mixing"},
    "alchemy table": {"bloodmagic:alchemytable"},
    "alchemy array": {"bloodmagic:array"},
    "reaction chamber": {"bloodmagic:arc"},
    "botania brewery": {"botania:brew"},
    "botania marimorphosis": {"botania:marimorphosis"},
    "brewery": {"gtceu:brewery"},
    "fermenter": {"gtceu:fermenter"},
    "gas collector": {"gtceu:gas_collector"},
    "air scrubber": {"gtceu:air_scrubber"},
}
