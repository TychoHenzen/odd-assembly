"""Map the test-only logical sites into separate stories above the starter chunk."""

import re

# Logical x start, number of 16-block stories, first Y offset, story spacing.
# Fields: nine centers 101..197, Basic: y211..236, World: y244..306.
STORIES = {"fields": (4032, 9, 0, 12), "basic": (4000, 2, 112, 14), "world": (4032, 4, 146, 16)}
POINT = re.compile(r"(?<![\w.:+-])(4\d{3}(?:\.\d+)?) (-?\d+(?:\.\d+)?) (4\d{3}(?:\.\d+)?)(?![\w.])")
PROXY = re.compile(r"X:(4\d{3}),Y:(-?\d+),Z:(4\d{3})")
SELECTOR = re.compile(r"x=(4\d{3}),y=(-?\d+),z=(4\d{3})")
AREA = "0 0 15 15"


def story(group, x):
    start, count, _, _ = STORIES[group]
    index = (int(float(x)) - start) // 16
    if not 0 <= index < count:
        raise ValueError(f"{group} has no fixture story for x={x}")
    return index


def point(group, coords):
    """Keep the relative position within a logical chunk; use its own Y story."""
    x, y, z = coords
    start, _, offset, spacing = STORIES[group]
    index = story(group, x)
    at = float(x) - start - 16 * index, float(y) + offset + spacing * index, float(z) - 4000
    if not (0 <= at[0] < 16 and 96 <= at[1] <= 319 and 0 <= at[2] < 16):
        raise ValueError(f"{group} fixture outside its allowed starter space: {at}")
    return tuple(f"{value:g}" for value in at)


def command_stories(group, line):
    return {story(group, match[1]) for pattern in (POINT, PROXY, SELECTOR) for match in pattern.finditer(line)}


def command(group, line):
    """Only the test datapack's known absolute coordinates, never the compact room."""
    if line.lstrip().startswith("#") or line.startswith("execute in compactmachines:"):
        return line
    stories = command_stories(group, line)
    if len(stories) > 1:
        raise ValueError(f"{group} fixture crosses stories: {line}")
    line = POINT.sub(lambda match: " ".join(point(group, match.groups())), line)
    line = PROXY.sub(lambda match: "X:{},Y:{},Z:{}".format(*point(group, match.groups())), line)
    return SELECTOR.sub(lambda match: "x={},y={},z={}".format(*point(group, match.groups())), line)


def commands(group, lines):
    return "\n".join(command(group, line) for text in lines for line in text.splitlines())


def chest(group, entry):
    if entry["inside"]:
        return entry
    return dict(entry, at=" ".join(point(group, entry["at"].split())))


def ground(group, entry):
    return dict(entry, at=" ".join(point(group, entry["at"].split())))


def clear(sites, span, heights):
    """Clear each 16x16 story independently (also stays under vanilla fill limit)."""
    first, last = span
    bottom, top, floor = heights
    for x in range(first, last + 1, 16):
        sites.add(f"fill {x} {bottom} 4000 {x + 15} {top} 4015 minecraft:air",
                  f"fill {x} {floor} 4000 {x + 15} {floor} 4015 minecraft:stone")
    sites.add("kill @e[type=minecraft:item]")


def auxiliary(path):
    """These scheduled/copied functions use the original Basic and World logical sites."""
    result = []
    for line in path.read_text().splitlines():
        match = POINT.search(line)
        group = "basic"
        if match and int(float(match[1])) >= 4032:
            group = "world"
        result.append(command(group, line))
    return "\n".join(result) + "\n"
