"""Graph helpers for the pack check."""


class _Components:
    """Tarjan's algorithm for the strongly connected components of a graph."""

    def __init__(self, graph):
        self.graph = graph
        self.index, self.low, self.stack, self.found = {}, {}, [], {}

    def run(self):
        for node in self.graph:
            if node not in self.index:
                self.visit(node)
        return self.found

    def visit(self, node):
        self.index[node] = self.low[node] = len(self.index)
        self.stack.append(node)
        for other in self.graph[node]:
            self.low[node] = min(self.low[node], self.lowest_through(node, other))
        if self.low[node] == self.index[node]:
            self.close(node)

    def lowest_through(self, node, other):
        """The lowest index that node can see through the edge to other."""
        if other not in self.index:
            self.visit(other)
            return self.low[other]
        if other in self.found:
            return self.low[node]
        return self.index[other]

    def close(self, node):
        number = len({*self.found.values()})
        other = None
        while other != node:
            other = self.stack.pop()
            self.found[other] = number


def components(graph):
    """Maps each node to the number of its strongly connected component: the nodes that reach each other."""
    return _Components(graph).run()
