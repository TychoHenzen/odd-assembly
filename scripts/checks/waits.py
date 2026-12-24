"""Which quests are certainly done before a quest opens."""

NO_QUEST = frozenset()


class Waits:
    """Maps each quest ID to the IDs of the quests that are certainly done before it opens. A quest that
    opens after any one of its prerequisites only certainly waits for what all of them wait for."""

    def __init__(self, book):
        self.book = book
        self.known = {}
        for name in book:
            self.visit(name, frozenset())

    def visit(self, name, path):
        if name in self.known:
            return self.known[name]
        if name in path:
            return NO_QUEST
        self.known[name] = self.combine(self.book[name], self.routes(name, path))
        return self.known[name]

    def routes(self, name, path):
        """One set per prerequisite: the prerequisite and what it waits for in turn."""
        return [{other} | self.visit(other, path | {name}) for other in self.book[name].after if other in self.book]

    @staticmethod
    def combine(quest, routes):
        if not routes:
            return NO_QUEST
        if quest.any_of:
            return frozenset.intersection(*map(frozenset, routes))
        return frozenset.union(*map(frozenset, routes))


def waits_for(book):
    return Waits(book).known
