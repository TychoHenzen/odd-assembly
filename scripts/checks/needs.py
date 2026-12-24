"""Checks that every quest opens after the quests whose items a player cannot do it without.

A quest B needs a quest A when A asks for an item or fluid without which no recipe or action
that the pack check knows can make what B asks for. B then has to come after A: A is one of
the quests that B waits for, directly or through other quests, in any chapter.

- A quest that is optional (a challenge or a route) is never the A, because a required
  quest that waits for one would become required.
- When several quests ask for the same thing, B has to come after one of them.
- When A needs B in turn, directly or through other quests, no order can satisfy both, so the
  player makes the first batch another way and neither has to wait for the other.
- The shop chapters are left out. Their quests ask for coins that the quests themselves pay
  out, so they never teach anything that a recipe needs. #21 owns their dependencies.
"""
from collections import deque
from functools import reduce
from operator import or_

# The chapter group whose chapters are the shops, by its title in chapter_groups.snbt.
SHOP_GROUP = "Shop"
NO_QUEST = frozenset()


def essentials(rules, solver, start, tracked):
    """Maps every reachable key to a bit set (an int) of the tracked keys that it cannot be made without.

    `tracked` maps a key to its bit number. A key needs itself, so banning it takes it away. A key
    needs a tracked key when every rule that makes it is dead without that key, a rule is dead when
    one of its slots is, and a slot is dead when all of its options are. A start key that a player
    holds from the first minute needs only itself. It repeats downward from "everything", which
    gives the answer that a ban of each tracked key in turn would, without solving a hundred times.
    The amounts that the solver tracks are left out, because they only matter for a few finite supplies.
    """
    everything = (1 << len(tracked)) - 1
    makers, users, usable = {}, {}, []
    for rule in rules:
        slots = [[option for option in slot.options if solver.reaches(option)] for slot in rule.slots]
        if all(slots):
            index = len(usable)
            usable.append((slots, [key for key, _ in rule.outputs]))
            for key, _ in rule.outputs:
                makers.setdefault(key, []).append(index)
            for option in {option for slot in slots for option in slot}:
                users.setdefault(option, []).append(index)

    def own(key):
        return 1 << tracked[key] if key in tracked else 0

    masks = {key: everything for key in solver.supply}
    held = {key for key in start if key in masks}
    for key in held:
        masks[key] = own(key)

    def recompute(key):
        needed = everything
        for index in makers.get(key, ()):
            dead = 0
            for slot in usable[index][0]:
                alive = everything
                for option in slot:
                    alive &= masks[option]
                dead |= alive
            needed &= dead
        return needed | own(key)

    queue = deque(key for key in masks if key not in held)
    waiting = set(queue)
    while queue:
        key = queue.popleft()
        waiting.discard(key)
        changed = recompute(key)
        if changed != masks[key]:
            masks[key] = changed
            for index in users.get(key, ()):
                for made in usable[index][1]:
                    if made not in held and made not in waiting:
                        waiting.add(made)
                        queue.append(made)
    return masks


class Quest:
    """What the check needs to know about one quest of the book."""

    def __init__(self, data, quest, chapter):
        self.id = quest["id"]
        self.where = f"{data.get('title', data['filename'])} / {quest.get('title', quest['id'])}"
        self.chapter = chapter
        self.optional = bool(quest.get("optional"))
        self.after = list(quest.get("dependencies", ()))
        self.any_of = quest.get("dependency_requirement") == "one_completed"
        self.keys = [key for kind, key in (_asked(task) for task in quest.get("tasks", ())) if kind]


def _asked(task):
    """Returns ("item", key) or ("fluid", key) for a task that asks for something, and (None, None) otherwise."""
    if task.get("type") == "item":
        item = task["item"]
        return "item", item["id"] if isinstance(item, dict) else item
    if task.get("type") == "fluid":
        return "fluid", "fluid:" + task["fluid"]
    return None, None


def read_book(quests):
    """Returns {quest ID: Quest} for every quest outside the shops, in the order of the book."""
    shops = {group["id"] for data in quests.values() for group in data.get("chapter_groups", ())
             if group["title"] == SHOP_GROUP}
    book = {}
    for data in sorted(quests.values(), key=lambda data: data.get("order_index", 0)):
        if data.get("group") not in shops:
            for quest in data.get("quests", ()):
                book[quest["id"]] = Quest(data, quest, data["id"])
    return book


def waits_for(book):
    """Maps each quest ID to the IDs of the quests that are certainly done before it opens. A quest that
    opens after any one of its prerequisites only certainly waits for what all of them wait for."""
    known = {}

    def visit(name, path):
        if name in known:
            return known[name]
        if name in path:
            return NO_QUEST
        routes = [{other} | visit(other, path | {name}) for other in book[name].after if other in book]
        if not routes:
            found = NO_QUEST
        elif book[name].any_of:
            found = frozenset.intersection(*map(frozenset, routes))
        else:
            found = frozenset.union(*map(frozenset, routes))
        known[name] = found
        return found

    for name in book:
        visit(name, frozenset())
    return known


def components(graph):
    """Maps each node to the number of its strongly connected component: the nodes that reach each other."""
    index, low, stack, found = {}, {}, [], {}

    def visit(node):
        index[node] = low[node] = len(index)
        stack.append(node)
        for other in graph[node]:
            if other not in index:
                visit(other)
                low[node] = min(low[node], low[other])
            elif other not in found:
                low[node] = min(low[node], index[other])
        if low[node] == index[node]:
            number = len({*found.values()})
            while True:
                other = stack.pop()
                found[other] = number
                if other == node:
                    break

    for node in graph:
        if node not in index:
            visit(node)
    return found


def missing_prerequisites(book, masks, tracked):
    """Yields (quest, key, askers) for each thing that a quest cannot do without, where none of the quests
    that ask for it is certainly done before the quest, and none of them waits for the quest in turn."""
    askers = {}
    for quest in book.values():
        for key in quest.keys:
            if not quest.optional and key in tracked:
                askers.setdefault(key, []).append(quest.id)
    # Each quest with the bit set of the tracked keys that it cannot be done without. What the quest asks
    # for itself is left out, because the player has it when the quest is done.
    cannot = {quest.id: reduce(or_, (masks.get(key, 0) for key in quest.keys), 0)
              & ~reduce(or_, (1 << tracked[key] for key in quest.keys if key in tracked), 0) for quest in book.values()}
    wanted = {name: [key for key in askers if cannot[name] >> tracked[key] & 1] for name in book}
    first = components({name: [other for key in keys for other in askers[key] if other != name]
                        for name, keys in wanted.items()})
    before = waits_for(book)
    for quest in book.values():
        for key in wanted[quest.id]:
            others = [other for other in askers[key] if other != quest.id]
            if others and not before[quest.id].intersection(others) \
                    and all(first[other] != first[quest.id] for other in others):
                yield quest, key, [book[other] for other in others]


def order_problems(quests, solver, rules, start):
    """One line per thing that a quest cannot do without and that no quest it waits for asks for."""
    book = read_book(quests)
    tracked = {}
    for quest in book.values():
        for key in quest.keys:
            if solver.reaches(key):
                tracked.setdefault(key, len(tracked))
    masks = essentials(rules, solver, start, tracked)
    for quest, key, askers in missing_prerequisites(book, masks, tracked):
        names = " or ".join(asker.where for asker in askers[:3]) + (" or others" if len(askers) > 3 else "")
        yield (f"the quest {quest.where} cannot be done without {key}, which {names} asks for, "
               f"and it does not come after {'that quest' if len(askers) == 1 else 'any of them'}")
