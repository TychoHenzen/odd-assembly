"""Miniaturization field test stations."""
import fixture_layout as placement
from gen_fields import FIELDS

PROXY = 'compactcrafting:match_proxy{{field:{{center:{{X:{x},Y:101,Z:{z}}}}}}}'
SKIPPED_FIELDS = ("miniaturized_frame", "machine_small", "machine_normal", "machine_large", "machine_giant",
                  "machine_maximum")
# Each field site takes 16 blocks from x 4032, so the area of the group grows with every new field.
FIELD_NAMES = [name for name in FIELDS if name not in SKIPPED_FIELDS]
FIELDS_LAST_X = 4032 + 16 * len(FIELD_NAMES) - 1


def field_site(sites, center, job):
    """One field with its middle at x 101 z."""
    x, z = center
    name, batches = job
    field = FIELDS[name]
    size = len(field["layers"])
    radius = size + 1
    height = 103 + size // 2
    projector = {3: "small", 5: "medium"}[size]
    half = size // 2
    floor = 100 - half
    sites.add(f"fill {x - half} {floor} {z - half} {x + half} {floor} {z + half} minecraft:stone")
    sites.add(f"setblock {x} 101 {z - radius} compactcrafting:field_projector[facing=south,field=inactive]",
              f"setblock {x} 101 {z + radius} compactcrafting:field_projector[facing=north,field=inactive]",
              f"setblock {x - radius} 101 {z} compactcrafting:field_projector[facing=east,field=inactive]",
              f"setblock {x + radius} 101 {z} compactcrafting:field_projector[facing=west,field={projector}]")
    marks = "".join(row for layer in field["layers"] for row in layer)
    supplies = [("minecraft:coal", 16 * batches), (field["catalyst"], 4 * batches)]
    supplies += [(block, marks.count(mark) * batches) for mark, block in field["blocks"].items()]
    sites.chest(x, height, z + 1, supplies)
    sites.chest(x, height, z - 1, [])
    sites.turtle(x, height, z, [f"field {name} {batches}"])
    sites.add(f"item replace block {x} {height} {z} container.15 with {PROXY.format(x=x, z=z)} 1")
    product, count = field["output"]
    sites.expect(x, height, z - 1, (product, count * batches))


def fields(sites):
    placement.clear(sites, (4032, FIELDS_LAST_X), (96, 106, 97))
    for index, name in enumerate(FIELD_NAMES):
        field_site(sites, (4040 + 16 * index, 4008), (name, {"ev_motor_core": 2}.get(name, 1)))
