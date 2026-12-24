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
from functools import reduce
from operator import or_

from .essentials import essentials
from .graph import components
from .questbook import read_book, waits_for


def bits(keys, tracked):
    return reduce(or_, (1 << tracked[key] for key in keys if key in tracked), 0)


def askers_of(book, tracked):
    """Maps each tracked key to the IDs of the required quests that ask for it."""
    found = {}
    for quest in book.values():
        for key in quest.wants(tracked):
            found.setdefault(key, []).append(quest.id)
    return found


class Order:
    """What the quests of a book need from each other."""

    def __init__(self, book, masks, tracked):
        self.book, self.masks, self.tracked = book, masks, tracked
        self.askers = askers_of(book, tracked)
        self.wanted = {quest.id: self.lacks(quest) for quest in book.values()}
        self.first = components({name: self.wait_targets(name) for name in self.wanted})
        self.before = waits_for(book)

    def wait_targets(self, name):
        """The quests that this quest would have to wait for, because they ask for what it cannot do without."""
        return [other for key in self.wanted[name] for other in self.others(name, key)]

    def lacks(self, quest):
        """The asked-for keys that quest cannot be done without. What it asks for itself is left out."""
        needed = reduce(or_, (self.masks.get(key, 0) for key in quest.keys), 0) & ~bits(quest.keys, self.tracked)
        return [key for key in self.askers if needed >> self.tracked[key] & 1]

    def others(self, name, key):
        return [other for other in self.askers[key] if other != name]

    def unmet(self, quest, key):
        """The quests that ask for key, when none of them is certainly done before quest and none of them
        waits for quest in turn. Otherwise an empty list."""
        others = self.others(quest.id, key)
        if self.before[quest.id].intersection(others):
            return []
        if any(self.first[other] == self.first[quest.id] for other in others):
            return []
        return [self.book[other] for other in others]

    def problems(self):
        """Yields (quest, key, askers) for each key that a quest cannot do without and no quest before it asks for."""
        for quest in self.book.values():
            for key in self.wanted[quest.id]:
                askers = self.unmet(quest, key)
                if askers:
                    yield quest, key, askers


def describe(quest, key, askers):
    names = " or ".join(asker.where for asker in askers[:3])
    if len(askers) > 3:
        names += " or others"
    after = "that quest"
    if len(askers) > 1:
        after = "any of them"
    return (f"the quest {quest.where} cannot be done without {key}, which {names} asks for, "
            f"and it does not come after {after}")


def tracked_keys(book, solver):
    """Maps each key that a quest asks for and a player can reach to its bit number."""
    tracked = {}
    for quest in book.values():
        for key in filter(solver.reaches, quest.keys):
            tracked.setdefault(key, len(tracked))
    return tracked


def order_problems(quests, solver, start):
    """One line per thing that a quest cannot do without and that no quest it waits for asks for."""
    book = read_book(quests)
    tracked = tracked_keys(book, solver)
    masks = essentials(solver, start, tracked)
    return [describe(*found) for found in Order(book, masks, tracked).problems()]
