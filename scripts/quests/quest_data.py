"""The functions that chapter modules in scripts/quests/chapters/ build quests with.

A chapter module sets TITLE, ICON and QUESTS, and may set GROUP to a key from
GROUPS in chapters/__init__.py. Its file name is the chapter's key.

A chapter reads from left to right, so a quest has a larger x than the quests it needs. A
chapter that sets DIRECTION = "down" reads from top to bottom, with a larger y instead. The
generator also refuses overlapping icons, a line under a quest and two shown lines that
cross. layout.py holds the rules. A quest with hide_lines=True shows the lines to its
prerequisites only when the player points at it, which is the one way to keep a chapter whose
prerequisites cannot all be drawn without a crossing.
"""


def item(item_id, count=1, consume=False):
    """A task to have items. With consume=True the quest takes them."""
    return {"type": "item", "item": item_id, "count": count, "consume": consume}


def check():
    """A task the player ticks by hand."""
    return {"type": "checkmark"}


def fluid(fluid_id, amount=1000):
    """A task to hand in a fluid, in millibuckets."""
    return {"type": "fluid", "fluid": fluid_id, "amount": amount}


def reward(item_id, count=1, team=False):
    """A reward that gives items. With team=True a team gets it once, and otherwise every
    member of the team does."""
    return {"type": "item", "item": item_id, "count": count, "team": team}


def command(text):
    """A reward that runs a command with operator rights, for example
    "/give {p} minecraft:dirt". FTB Quests replaces {p} with the player's name."""
    return {"type": "command", "command": text}


# The shape of a quest tells the player what kind of quest it is.
GATE = "gear"  # the tier stops here until it is done
CHALLENGE = "hexagon"  # an automation problem with more than one good answer
ROUTE = "diamond"  # one of several ways to the same goal
SHAPES = {"circle", "square", "rsquare", "diamond", "pentagon", "hexagon", "octagon", "heart", "gear"}


def quest(key, title, x, y, tasks, text=(), after=(), rewards=(), icon=None,
          repeat=False, cooldown=0, hidden=False, subtitle=None, shape=None, size=None,
          optional=False, any_of=False, choice=(), hide_lines=False):
    """One quest. text is a paragraph or a list of them. after lists the quests that
    must be done first, as "key" in the same chapter or "chapter/key" in another. With
    any_of=True one of them is enough, which is how the book offers several routes.
    A repeat quest can be done again, after cooldown seconds. A hidden quest stays
    out of sight until its dependencies are done. An optional quest does not count for the
    completion of its chapter. choice lists rewards of which the player picks one.
    hide_lines=True leaves out the lines to the quests before it until the player points at the
    quest. Use it only where those lines cannot be drawn without crossing others.

    The key and the order of tasks and rewards decide the IDs, which hold every
    player's progress. Keep keys as they are, and add new tasks at the end.
    """
    return {
        "key": key, "title": title, "x": x, "y": y,
        "tasks": [tasks] if isinstance(tasks, dict) else list(tasks),
        "text": [text] if isinstance(text, str) else list(text),
        "after": [after] if isinstance(after, str) else list(after),
        "rewards": [rewards] if isinstance(rewards, dict) else list(rewards),
        "icon": icon, "repeat": repeat, "cooldown": cooldown, "hidden": hidden,
        "subtitle": subtitle, "shape": shape, "size": size, "optional": optional, "any_of": any_of,
        "choice": list(choice), "hide_lines": hide_lines,
    }


def challenge(key, title, x, y, tasks, **more):
    """An optional quest about automating something."""
    return quest(key, title, x, y, tasks, **{"shape": CHALLENGE, "optional": True, **more})


def route(key, title, x, y, tasks, **more):
    """One of several ways to a goal, which some later quest joins with any_of."""
    return quest(key, title, x, y, tasks, **{"shape": ROUTE, "optional": True, **more})


def gate(key, title, x, y, tasks, **more):
    """A quest that a whole tier waits for."""
    return quest(key, title, x, y, tasks, **{"shape": GATE, "size": 1.5, **more})
