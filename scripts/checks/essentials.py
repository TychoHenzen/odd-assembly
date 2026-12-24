"""Which tracked keys a player cannot make a key without."""
from collections import deque
from functools import reduce
from operator import and_


def reachable(slot, solver):
    return [option for option in slot.options if solver.reaches(option)]


def made_keys(rule):
    return [key for key, _ in rule.outputs]


def used_keys(rule):
    return {option for slot in rule[0] for option in slot}


def usable_rules(solver):
    """Returns (slots, made keys) for each rule whose every slot has an option that a player can reach."""
    found = []
    for rule in solver.rules:
        slots = [reachable(slot, solver) for slot in rule.slots]
        if all(slots):
            found.append((slots, made_keys(rule)))
    return found


def index_by(usable, pick):
    """Maps each key that pick finds in a rule to the numbers of the rules."""
    found = {}
    for number, rule in enumerate(usable):
        for key in pick(rule):
            found.setdefault(key, []).append(number)
    return found


class Essentials:
    """Maps every reachable key to a bit set (an int) of the tracked keys that it cannot be made without.

    `tracked` maps a key to its bit number. A key needs itself, so banning it takes it away. A key
    needs a tracked key when every rule that makes it is dead without that key, a rule is dead when
    one of its slots is, and a slot is dead when all of its options are. A start key that a player
    holds from the first minute needs only itself. It repeats downward from "everything", which
    gives the answer that a ban of each tracked key in turn would, without solving a hundred times.
    The amounts that the solver tracks are left out, because they only matter for a few finite supplies.
    """

    def __init__(self, solver, start, tracked):
        self.tracked = tracked
        self.everything = (1 << len(tracked)) - 1
        self.usable = usable_rules(solver)
        self.makers = index_by(self.usable, lambda rule: rule[1])
        self.users = index_by(self.usable, used_keys)
        self.masks = {key: self.everything for key in solver.supply}
        self.held = set(start) & set(self.masks)
        self.masks.update({key: self.own(key) for key in self.held})

    def own(self, key):
        if key not in self.tracked:
            return 0
        return 1 << self.tracked[key]

    def dead_without(self, number):
        """The tracked keys without which the rule is dead: some slot loses all of its options."""
        dead = 0
        for slot in self.usable[number][0]:
            dead |= reduce(and_, (self.masks[option] for option in slot), self.everything)
        return dead

    def recompute(self, key):
        needed = self.everything
        for number in self.makers.get(key, ()):
            needed &= self.dead_without(number)
        return needed | self.own(key)

    def affected(self, key):
        """The keys that rules using key make, except the ones a player holds from the start."""
        return {made for number in self.users.get(key, ()) for made in self.usable[number][1]} - self.held

    def settle(self, key):
        """Recomputes key, and returns the keys that need it again because its set changed."""
        mask = self.recompute(key)
        if mask == self.masks[key]:
            return set()
        self.masks[key] = mask
        return self.affected(key)

    def run(self):
        queue = deque(key for key in self.masks if key not in self.held)
        waiting = set(queue)
        while queue:
            key = queue.popleft()
            waiting.discard(key)
            for made in self.settle(key) - waiting:
                waiting.add(made)
                queue.append(made)
        return self.masks


def essentials(solver, start, tracked):
    return Essentials(solver, start, tracked).run()
