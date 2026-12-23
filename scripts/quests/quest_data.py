"""The functions that chapter modules in scripts/quests/chapters/ build quests with.

A chapter module sets TITLE, ICON and QUESTS, and may set GROUP to a key from
GROUPS in chapters/__init__.py. Its file name is the chapter's key.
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


def quest(key, title, x, y, tasks, text=(), after=(), rewards=(), icon=None,
          repeat=False, cooldown=0, hidden=False):
    """One quest. text is a paragraph or a list of them. after lists the quests that
    must be done first, as "key" in the same chapter or "chapter/key" in another.
    A repeat quest can be done again, after cooldown seconds. A hidden quest stays
    out of sight until its dependencies are done.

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
    }
