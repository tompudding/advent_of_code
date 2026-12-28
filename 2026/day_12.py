import sys
import functools
import heapq


@functools.total_ordering
class Point(complex):
    def __lt__(self, other):
        return self.imag < other.imag and self.real < other.real


class Directions:
    UP = Point(0, -1)
    DOWN = Point(0, 1)
    LEFT = Point(-1, 0)
    RIGHT = Point(1, 0)

    # For Readability
    TOP = UP
    BOTTOM = DOWN

    orthogonal = [UP, DOWN, LEFT, RIGHT]
    mirror = {UP: DOWN, LEFT: RIGHT, DOWN: UP, RIGHT: LEFT}


class Layout:
    def __init__(self, rows):
        self.rows = [line.strip() for line in rows.splitlines()]
        self.grid = {}

        for y, row in enumerate(self.rows):
            for x, char in enumerate(row):
                self.grid[Point(x, y)] = char
        self.width = len(self.rows[0])
        self.height = len(self.rows)
        self.edge = {}

        for y in range(self.height):
            try:
                self.edge[Point(0, y)].add(Directions.LEFT)
            except KeyError:
                self.edge[Point(0, y)] = {Directions.LEFT}

            try:
                self.edge[Point(self.width - 1, y)].add(Directions.RIGHT)
            except KeyError:
                self.edge[Point(self.width - 1, y)] = {Directions.RIGHT}

        for x in range(self.width):
            try:
                self.edge[Point(x, 0)].add(Directions.TOP)
            except KeyError:
                self.edge[Point(x, 0)] = {Directions.TOP}

            try:
                self.edge[Point(x, self.height - 1)].add(Directions.BOTTOM)
            except KeyError:
                self.edge[Point(x, self.height - 1)] = {Directions.BOTTOM}

        # Both our dimensions must be odd for us to have a midpoint
        assert self.width & self.height & 1
        self.midpoints = {
            Directions.LEFT: Point(0, self.height // 2),
            Directions.TOP: Point(self.width // 2, 0),
            Directions.RIGHT: Point(self.width - 1, self.height // 2),
            Directions.BOTTOM: Point(self.width // 2, self.height - 1),
        }
        self.midpoint_sides = {v: k for k, v in self.midpoints.items()}


class MundaneLayout(Layout):
    def __init__(self, rows):
        super().__init__(rows)
        self.reachable = {p for p, c in self.grid.items() if c == "."}
        self.paths = {d: {} for d in Directions.orthogonal}
        self.solved = False
        self.solve()

    def solve(self, rooms=None, level=0):
        # Then we can just fine which two edges connect in the mundane map and how many steps they are
        if self.solved:
            return

        start_edge = (
            [(Directions.LEFT, Point(0, y)) for y in range(self.height)]
            + [(Directions.BOTTOM, Point(x, self.height - 1)) for x in range(self.width)]
            + [(Directions.RIGHT, Point(self.width - 1, y)) for y in range(self.height)]
            + [(Directions.TOP, Point(x, 0)) for x in range(self.width)]
        )

        for start_side, start_point in start_edge:
            if start_point not in self.reachable:
                continue
            frontier = []
            start = start_point
            cost_so_far = {start: 0}
            heapq.heappush(frontier, (0, start))

            while frontier:
                s, pos = heapq.heappop(frontier)

                try:
                    end_sides = self.edge[pos]
                    if start_side not in end_sides and pos != start_point:
                        assert len(end_sides) == 1
                        end_side = next(iter(end_sides))
                        next_side = Directions.mirror[end_side]
                        self.paths[start_side][next_side] = cost_so_far[pos] + 1
                except KeyError:
                    pass

                for next_pos in (q for n in Directions.orthogonal if (q := Point(pos + n)) in self.reachable):
                    new_cost = cost_so_far[pos] + 1

                    if next_pos not in cost_so_far or new_cost < cost_so_far[next_pos]:
                        cost_so_far[next_pos] = new_cost
                        priority = new_cost
                        heapq.heappush(frontier, (priority, next_pos))

        self.solved = True


class Room:
    def __init__(self, name, recursive, mundane):
        self.name = name
        self.recursive = Layout(recursive)
        self.mundane = MundaneLayout(mundane)
        self.paths = {0: self.mundane.paths}

        self.width = self.mundane.width
        self.height = self.mundane.height
        self.edge = self.mundane.edge

        # This is going to be a list of dictionaries
        self.r_reachable = []
        self.solved = {0}

    def solve(self, rooms, level):
        if level in self.solved:
            return
        self.paths[level] = {d: {} for d in Directions.orthogonal}

        # For a test, we'll try every point along the edge, but I'm assuming only the midpoints will actually link
        start_edge = (
            [(Directions.LEFT, Point(0, y)) for y in range(self.height)]
            + [(Directions.BOTTOM, Point(x, self.height - 1)) for x in range(self.width)]
            + [(Directions.RIGHT, Point(self.width - 1, y)) for y in range(self.height)]
            + [(Directions.TOP, Point(x, 0)) for x in range(self.width)]
        )
        for start_side, start_point in start_edge:
            frontier = []
            start = (start_side, start_point)
            cost_so_far = {start: 0}
            heapq.heappush(frontier, (0, start))

            while frontier:
                s, (entry_side, pos) = heapq.heappop(frontier)

                # Check if we've reached an end
                if pos.real < 0 or pos.real >= self.width or pos.imag < 0 or pos.imag >= self.height:
                    if (
                        (pos.real == -1 and entry_side == Directions.RIGHT and start_side != Directions.LEFT)
                        or (
                            pos.real == self.width
                            and entry_side == Directions.LEFT
                            and start_side != Directions.RIGHT
                        )
                        or (
                            pos.imag == -1
                            and entry_side == Directions.BOTTOM
                            and start_side != Directions.TOP
                        )
                        or (
                            pos.imag == self.height
                            and entry_side == Directions.TOP
                            and start_side != Directions.BOTTOM
                        )
                    ):
                        # This only works if the midpoints are the only places that connect, otherwise the
                        # solution space is too big. So check that
                        assert start_point in self.mundane.midpoint_sides
                        self.paths[level][start_side][entry_side] = cost_so_far[(entry_side, pos)]
                    continue

                lower_room = rooms[self.recursive.grid[pos]]
                lower_room.solve(rooms, level - 1)

                try:

                    for (next_side, cost) in lower_room.paths[level - 1][entry_side].items():
                        new_cost = cost_so_far[entry_side, pos] + cost
                        next_pos = Point(pos + Directions.mirror[next_side])

                        if (next_side, next_pos) not in cost_so_far or new_cost < cost_so_far[
                            (next_side, next_pos)
                        ]:
                            cost_so_far[(next_side, next_pos)] = new_cost
                            priority = new_cost
                            heapq.heappush(frontier, (priority, (next_side, next_pos)))
                except KeyError:
                    pass
        self.solved.add(level)


with open(sys.argv[1]) as file:
    data = file.read().split("\n\n")

rooms = {}
for pos in range(0, len(data), 3):
    name, recursive, mundane = data[pos : pos + 3]
    name = name.split()[1].strip(":").strip('"')
    room = Room(name, recursive, mundane)
    rooms[room.name] = room

# 9 levels of solving gives us the right answer not 8. 1 expansion is not considered recursive, so 8 recursive
# expansions is 9 expansions overall
levels = 9
for level in range(1, levels + 1):
    for room in rooms.values():
        room.solve(rooms, level)

# Then we just need the best path in Room T from left to right
print(rooms["T"].paths[levels][Directions.LEFT][Directions.LEFT] - 1)
