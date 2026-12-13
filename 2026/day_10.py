import sys

# from utils import Point2D as Point
import heapq
import collections
import math
import functools


@functools.total_ordering
class Point(complex):
    def __lt__(self, other):
        return self.imag < other.imag and self.real < other.real


class Directions:
    UP = Point(0, -1)
    DOWN = Point(0, 1)
    LEFT = Point(-1, 0)
    RIGHT = Point(1, 0)

    orthogonal = [UP, DOWN, LEFT, RIGHT]


class Region:
    def __init__(self, lines):
        self.grid = set()
        self.robots = set()
        self.shelters = set()

        for y, row in enumerate(lines.split("\n")):
            for x, char in enumerate(row.strip()):
                p = Point(x, y)
                match char:
                    case "@":
                        self.robots.add(p)
                    case ".":
                        self.grid.add(p)
                    case "S":
                        self.shelters.add(p)

        self.reachable = self.grid | self.shelters | self.robots
        self.find_shortest_part_one()

    def find_shortest_part_one(self):
        # Flood fill out from each robot
        self.part_one_costs = []
        self.cost_so_far = {}
        # self.costs = {}
        for shelter in self.shelters:
            frontier = []

            start = shelter
            heapq.heappush(frontier, (0, start))
            self.cost_so_far[start] = 0

            while frontier:
                s, pos = heapq.heappop(frontier)

                if pos in self.robots:
                    # Got it!
                    self.part_one_costs.append(self.cost_so_far[pos])

                for next_pos in {q for n in Directions.orthogonal if (q := Point(pos + n)) in self.reachable}:
                    new_cost = self.cost_so_far[pos] + 1

                    if next_pos not in self.cost_so_far or new_cost <= self.cost_so_far[next_pos]:
                        self.cost_so_far[next_pos] = new_cost
                        priority = new_cost
                        heapq.heappush(frontier, (priority, next_pos))

    def heuristic(self, robot_positions):
        return max(self.cost_so_far[robot] for robot in robot_positions)

    def find_shortest_part_two(self):
        # Flood fill out from each robot

        frontier = []

        start = tuple(self.robots)
        heapq.heappush(frontier, (0, start))
        cost_so_far = {start: 0}

        while frontier:
            s, robot_positions = heapq.heappop(frontier)

            if all(pos in self.shelters for pos in robot_positions):
                # Got it!
                return cost_so_far[robot_positions]

            for n in Directions.orthogonal:
                new_positions = tuple(
                    new_robot_pos if (new_robot_pos := Point(robot_pos + n)) in self.reachable else robot_pos
                    for robot_pos in robot_positions
                )

                new_cost = cost_so_far[robot_positions] + 1

                if new_positions not in cost_so_far or new_cost < cost_so_far[new_positions]:
                    cost_so_far[new_positions] = new_cost
                    priority = new_cost + self.heuristic(new_positions)
                    heapq.heappush(frontier, (priority, new_positions))
        raise ValueError("Not found")

    def part_one_cost(self):
        return sum(self.part_one_costs)


with open(sys.argv[1]) as file:
    regions = [Region(chunk) for chunk in file.read().split("\n\n")]

# Part 1
print(math.prod(region.part_one_cost() for region in regions))
print(math.prod(region.find_shortest_part_two() for region in regions))
