"""Finds everything a player can reach, and explains why something is or is not."""
import heapq
from collections import deque

ENDLESS = float("inf")
# A finite supply that grows past this comes from a loop that makes more than it uses.
PLENTY = 100_000
# Stands for an ingredient whose tag is empty, or a machine that does not exist.
NO_OPTION = "@nothing that exists"


class Solver:
    """Repeats over the rules until nothing new appears.

    supply holds how much of each key a player can have. Most things are endless,
    because their sources renew. For the few that are not, such as the ten obsidian
    in the starting chest, it holds the most that a single line of recipes can make.
    It does not track two recipes competing for the same finite supply.
    """

    def __init__(self, rules, start, banned=(), unlikely=lambda key: False):
        self.rules = rules
        self.banned = set(banned)
        # Says which keys missing_for should not suggest, because the pack never gives them.
        self.unlikely = unlikely
        self.supply = {}
        # For each key, the rule that first made it and the option chosen for each slot.
        self.source = {}
        self.rank = {}
        self.users = {}
        self.makers = {}
        self._gaps = {}
        self._grants = None
        for index, rule in enumerate(rules):
            for option in {option for slot in rule.slots for option in slot.options}:
                self.users.setdefault(option, []).append(index)
            for key, _ in rule.outputs:
                self.makers.setdefault(key, []).append(index)
        self._solve(start)

    def _solve(self, start):
        # Solve without the finite supplies first, so that the recorded chains only
        # lean on the starting chest where nothing renewable leads to the same thing.
        self._spread({key: amount for key, amount in start.items() if amount == ENDLESS},
                     [index for index, rule in enumerate(self.rules) if not rule.slots])
        self._spread(start)

    def _spread(self, gains, due=()):
        """Adds supplies and applies every rule they set off, until nothing changes."""
        queue = deque(due)
        waiting = set(queue)

        def gain(key, amount, source):
            if key in self.banned or amount <= self.supply.get(key, 0):
                return
            self.supply[key] = ENDLESS if amount > PLENTY else amount
            self.source.setdefault(key, source)
            self.rank.setdefault(key, len(self.rank))
            for user in self.users.get(key, ()):
                if user not in waiting:
                    waiting.add(user)
                    queue.append(user)

        for key, amount in gains.items():
            gain(key, amount, None)
        while queue:
            index = queue.popleft()
            waiting.discard(index)
            rule = self.rules[index]
            choice = [self._best(slot) for slot in rule.slots]
            if None in choice:
                continue
            # Dividing endless by a number with // gives nan, so leave endless supplies out.
            runs = min((self.supply[key] // slot.amount for key, slot in zip(choice, rule.slots)
                        if slot.consumed and self.supply[key] != ENDLESS), default=ENDLESS)
            for key, amount in rule.outputs:
                gain(key, runs * amount, (rule, choice))

    def _follows_from(self, key):
        """Everything that would become reachable if a player had this key."""
        saved = self.supply, self.source, self.rank
        self.supply, self.source, self.rank = map(dict, saved)
        self._spread({key: ENDLESS})
        gained = self.supply.keys() - saved[0].keys()
        self.supply, self.source, self.rank = saved
        return gained

    def _best(self, slot):
        """The option with the largest supply, or None when none is enough. Among
        equals it takes the one that was reached first, which keeps chains short."""
        best = max(slot.options, key=lambda option: (self.supply.get(option, 0), -self.rank.get(option, 0)),
                   default=None)
        return best if self.supply.get(best, 0) >= slot.amount else None

    def reaches(self, key):
        return key in self.supply

    def chain(self, key):
        """The steps that lead to a key, as (made key, rule or None, used keys), in an order that works."""
        steps, seen, stack = [], set(), [(key, False)]
        while stack:
            current, ready = stack.pop()
            source = self.source[current]
            used = source[1] if source else []
            if ready:
                steps.append((current, source[0] if source else None, used))
            elif current not in seen:
                seen.add(current)
                stack.append((current, True))
                stack.extend((other, False) for other in reversed(used))
        return steps

    def missing_for(self, key):
        """Explains an unreachable key as (nearest, roots). nearest holds the missing
        ingredients of its easiest recipe. roots holds the things that would unlock it
        if a player had them, which are mostly things that no recipe makes at all."""
        if self._grants is None:
            self._grants = self._cheapest_grants()
        nearest, roots = self._explain(key, self._grants)
        # A thing that only follows from the key, such as its nuggets, is no way to get it.
        circular = self._follows_from(key)
        if circular.intersection(roots):
            nearest, roots = self._explain(key, self._cheapest_grants(circular))
        return nearest, roots

    def _explain(self, key, best):
        rule = best[key][1] if key in best else None
        if rule is None and self.makers.get(key):
            rule = min((self.rules[index] for index in self.makers[key]),
                       key=lambda r: (r.recycling, self._cost(r, best)))
        if rule is None:
            return [], [key]
        nearest = self._missing_options(rule, best)
        roots, stack, seen = [], list(nearest), set(nearest)
        while stack:
            current = stack.pop()
            made_by = best[current][1] if current in best else None
            if made_by is None:
                roots.append(current)
                continue
            for option in self._missing_options(made_by, best):
                if option not in seen:
                    seen.add(option)
                    stack.append(option)
        return nearest, sorted(roots)

    def _missing_options(self, rule, best):
        """The easiest option for each slot of a rule that the player cannot fill."""
        return list(dict.fromkeys(
            min(slot.options, key=lambda option: best[option][0]) if slot.options else NO_OPTION
            for slot in self._unfilled(rule)))

    def _unfilled(self, rule):
        if id(rule) not in self._gaps:
            self._gaps[id(rule)] = [slot for slot in rule.slots if self._best(slot) is None]
        return self._gaps[id(rule)]

    def _cost(self, rule, best):
        return 1 + sum(min((best[option][0] for option in slot.options), default=ENDLESS)
                       for slot in self._unfilled(rule))

    def _cheapest_grants(self, circular=frozenset()):
        """For each unreachable key, the cheapest way to get it as (cost, rule). Having no
        rule means handing the key over. That costs more for things that have recipes,
        so the answer names what is really missing rather than a step on the way."""
        best = {}
        for key in {key for rule in self.rules for slot in rule.slots for key in slot.options} | set(self.makers):
            if key in circular or self.unlikely(key):
                cost = 10 ** 9
            elif key in self.banned or not self.makers.get(key):
                cost = 1000
            else:
                cost = 10 ** 9 if key.startswith("@") else 5000
            best[key] = (cost, None)
        heap = [(cost, key) for key, (cost, _) in best.items()]
        heapq.heapify(heap)
        while heap:
            cost, key = heapq.heappop(heap)
            if cost > best[key][0]:
                continue
            for index in self.users.get(key, ()):
                rule = self.rules[index]
                if rule.recycling:
                    continue
                total = self._cost(rule, best)
                for made, _ in rule.outputs:
                    if made not in self.supply and made not in self.banned and total < best[made][0]:
                        best[made] = (total, rule)
                        heapq.heappush(heap, (total, made))
        return best
