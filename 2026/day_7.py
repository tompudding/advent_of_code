import sys
from utils import Point2D as Point
import numpy as np
import math


class Position:
    def __init__(self, node, coords):
        self.node = node
        self.coords = coords
        self.nodes = [node]

    def resolve(self, data):
        data[self.node] = self.coords
        return True

    def process(self, nodes, equation, dimension):
        equation[nodes[self.node]] = 1
        return self.coords[dimension]


class Offset:
    def __init__(self, node, source, offset):
        self.node = node
        self.source = source
        self.offset = offset
        self.nodes = [node, source]

    def resolve(self, data):
        try:
            data[self.node] = data[self.source] + self.offset
            return True
        except KeyError:
            return False

    def process(self, nodes, equation, dimension):
        equation[nodes[self.node]] = 1
        equation[nodes[self.source]] = -1
        return self.offset[dimension]


class Between:
    def __init__(self, node, a, b):
        self.node = node
        self.sources = [a, b]
        self.nodes = [node, a, b]

    def resolve(self, data):
        try:
            diff = data[self.sources[0]] - data[self.sources[1]]
        except KeyError:
            return False
        if diff.x & 1 or diff.y & 1:
            raise ValueError(f"Weird {diff=}")

        data[self.node] = data[self.sources[1]] + diff // 2
        return True

    def process(self, nodes, equation, dimension):
        equation[nodes[self.sources[0]]] = 1
        equation[nodes[self.sources[1]]] = 1
        equation[nodes[self.node]] = -2
        return 0


class Betwixt:
    """This says a is between node and b"""

    def __init__(self, node, a, b):
        self.node = node
        self.betwixt = a
        self.other = b
        self.nodes = [node, a, b]

    def resolve(self, data):
        try:
            betwixt = data[self.betwixt]
            other = data[self.other]
        except KeyError:
            return False

        diff = betwixt - other
        data[self.node] = other + diff * 2
        return True


def rule_factory(line):
    target_node, rest = line.split(None, maxsplit=1)
    if " is at " in line:
        coords = line.split(" is at ")[1]
        yield Position(target_node, Point(*(int(v) for v in coords.split(","))))
        return

    elif " from " in line:
        coords, source_node = rest.split(" from ")
        offset = Point(*(int(v.strip("+")) for v in coords.split()[1].split(",")))
        yield Offset(target_node, source_node, offset)
        # yield Offset(source_node, target_node, offset * -1)
        return

    elif " between " in line:
        a, b = line.split(" between ")[1].split(" and ")
        yield Between(target_node, a, b)
        # yield Betwixt(a, target_node, b)
        # yield Betwixt(b, target_node, a)
        return

    raise ValueError(f"Unknown rule : {line}")


data = {}
rules = []
with open(sys.argv[1]) as file:
    for line in file:
        rules.extend(list(rule_factory(line.strip())))

trial = 0
unresolved = rules

while "SHOVEL" not in data:
    unresolved = [rule for rule in unresolved if rule.node not in data]
    if all(False == rule.resolve(data) for rule in unresolved):
        raise ValueError(f"No successful resolves {trial=}")
    trial += 1

# That doesn't work for part 2 whomp whomp. Let's put a full system of linear equations into numpy
nodes = set()
for rule in rules:
    nodes |= set(rule.nodes)
nodes = {node: i for i, node in enumerate(nodes)}

answer = [0, 0]
for dimension in 0, 1:
    equations = np.array([[0 for i in range(len(nodes))] for i in range(len(nodes))])
    results = np.array([0 for i in range(len(nodes))])

    for i, rule in enumerate(rules):
        results[i] = rule.process(nodes, equations[i], dimension)

    x = np.linalg.lstsq(equations, results)
    target = nodes["X"]
    answer[dimension] = int(round(x[0][target]))

print(",".join(str(d) for d in answer))
