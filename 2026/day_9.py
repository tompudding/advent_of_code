import sys
from utils import Point2D as Point
import math


def rotate(n, val):
    return ((n << val) & 0xF) | (n >> (4 - val))


class GridLine:
    chars = "#╵╶└╷│┌├╴┘─┴┐┤┬┼"

    def __init__(self, val):
        self.val = val

    def mirror(self):
        out = 0
        for i in 1, 2, 4, 8:
            if self.val & i:
                out |= rotate(i, 2)
        return GridLine(out)

    def __str__(self):
        return self.chars[self.val]

    def __repr__(self):
        return str(self)

    def __or__(self, other):
        return GridLine(self.val | other.val)

    def __xor__(self, other):
        return GridLine(self.val ^ other.val)

    def __and__(self, other):
        return GridLine(self.val & other.val)

    def __hash__(self):
        return hash(self.val)

    def __bool__(self):
        return self.val != 0

    def __eq__(self, other):
        return self.val == other.val


class Directions:
    UP = Point(0, -1)
    DOWN = Point(0, 1)
    LEFT = Point(-1, 0)
    RIGHT = Point(1, 0)

    orthogonal = [UP, DOWN, LEFT, RIGHT]

    @staticmethod
    def neighbours(start):
        for dir in Directions.UP, Directions.DOWN, Directions.LEFT, Directions.RIGHT:
            yield start + dir

    def gridline(dir):
        return {
            Directions.LEFT: GridLines.LEFT,
            Directions.RIGHT: GridLines.RIGHT,
            Directions.UP: GridLines.UP,
            Directions.DOWN: GridLines.DOWN,
        }[dir]

    def dirs(dir):
        return {
            GridLines.LEFT: Directions.LEFT,
            GridLines.RIGHT: Directions.RIGHT,
            GridLines.UP: Directions.UP,
            GridLines.DOWN: Directions.DOWN,
        }[dir]


class GridLines:
    UP = GridLine(1 << 0)
    RIGHT = GridLine(1 << 1)
    DOWN = GridLine(1 << 2)
    LEFT = GridLine(1 << 3)

    translate = {
        "#": GridLine(0),
        "|": UP | DOWN,
        "-": RIGHT | LEFT,
        "F": DOWN | RIGHT,
        "7": DOWN | LEFT,
        "L": UP | RIGHT,
        "J": UP | LEFT,
    }

    @staticmethod
    def from_ascii(char):
        return GridLines.translate[char]

    @staticmethod
    def from_directions(directions):
        out = GridLine(0)

        for direction in directions:
            out |= Directions.gridline(direction)

        return out


class Grid:
    costs = {
        GridLines.UP | GridLines.DOWN: 2,
        GridLines.LEFT | GridLines.RIGHT: 3,
        GridLines.DOWN | GridLines.RIGHT: 5,
        GridLines.DOWN | GridLines.LEFT: 7,
        GridLines.UP | GridLines.RIGHT: 11,
        GridLines.UP | GridLines.LEFT: 13,
        GridLine(0): 0,
    }

    def __init__(self, lines):
        self.grid = {}
        self.width = len(lines[0].strip())
        self.height = len(lines)
        self.empty = set()
        self.impassable = set()
        for y, row in enumerate(lines):
            for x, char in enumerate(row.strip()):
                if char == ".":
                    self.empty.add(Point(x, y))
                    continue
                p = Point(x, y)
                if char == "#":
                    self.impassable.add(p)
                self.grid[p] = GridLines.from_ascii(char)

    def __str__(self):
        return "\n".join(
            "".join(str(self.grid.get(Point(x, y), ".")) for x in range(self.width))
            for y in range(self.height)
        )

    def connects(self, dir, target):
        # A is already in our grid, the questioin is does it connect to b?
        try:
            target_grid = self.grid[target]
        except KeyError:
            return False

        return 0 != (target_grid.mirror() & Directions.gridline(dir)).val

    def cost(self):
        total = 0
        for p, item in self.grid.items():
            position_factor = 1 + p.x * 1000 + p.y
            total += self.costs[item] * position_factor

        return total

    def fill_part_one(self):
        count = 0

        while self.empty:
            new_values = {}
            count += 1
            for p in self.empty:
                connects = {n for n in Directions.orthogonal if (q := p + n) if self.connects(n, q)}
                empty = {n for n in Directions.orthogonal if (q := p + n) in self.empty}

                if len(connects) == 2:
                    new_values[p] = GridLines.from_directions(connects)
                elif len(connects | empty) == 2:
                    new_values[p] = GridLines.from_directions(connects | empty)

            if not new_values:
                break

            self.grid |= new_values
            self.empty -= new_values.keys()

    def flood_fill_empty(self):
        # The idea is to start with an empty cell, and find all the empty ones connected to it. Do that until
        # we've looked at all empty cells, and we can gather them all into separate regions that we can DFS in
        empty = set(self.empty)
        self.regions = []

        while empty:
            seen = {empty.pop()}
            frontier = set(seen)

            while frontier:
                frontier = {
                    q for n in Directions.orthogonal for p in frontier if (q := p + n) if q in self.empty
                } - seen
                seen |= frontier

            self.regions.append(frozenset(seen))
            empty -= seen

    def path_length(self, grid, empty, start, choice):
        dir = [direction for direction in Directions.orthogonal if (Directions.gridline(direction) & choice)][
            0
        ]
        pos = start
        grid_item = choice
        length = 0
        while length < self.width * self.height - len(self.impassable):
            next_pos = pos + dir
            if next_pos == start:
                # This was a loop
                return length + 1
                good_choice = length == self.width * self.height - len(self.impassable)
                break
            if next_pos in empty:
                break
            try:
                dir = Directions.dirs(grid[next_pos] ^ Directions.gridline(dir).mirror())
            except KeyError:
                break
            length += 1
            # print(pos, "->", next_pos)
            pos = next_pos
            grid_item = grid[pos]

    def fill_region(self, region):
        # Let's take each empty from region, and try each of the possible choices for it, moving along to the
        # next position to fill in anything we can from that choice, and stopping if we reach a contradiction
        # (no choices available) or if we close a loop (it must be one large loop)

        def choices(grid, empty, item):
            for choice in GridLines.translate.values():
                if choice.val == 0:
                    continue
                good_choice = True
                for direction in Directions.orthogonal:
                    gridline = Directions.gridline(direction)
                    other = item + direction
                    if choice & gridline:
                        # That means this choice has a branch pointing in this direction, so it needs either
                        # within empty or pointing back at us
                        try:
                            good_choice = good_choice and (
                                other in empty or (grid[other] & gridline.mirror())
                            )
                        except KeyError:
                            # When we go out of bounds we pretend that the other thing is not pointing back at us
                            good_choice = False

                    else:
                        # If we're not pointing in that direction, it must either be empty or not be pointing back at us
                        try:
                            good_choice = good_choice and (
                                other in empty or not (grid[other] & gridline.mirror())
                            )
                        except KeyError:
                            pass

                    if not good_choice:
                        break

                if good_choice:
                    # OK it' looks like a good choice, but we need to check for closed loops. For each tile we
                    # just connected to, run along it and if it reaches us and is a length less than the grid
                    # size - impassable it's a closed loop

                    loop_length = self.path_length(grid, empty, item, choice)

                    # good_choice = length == self.width * self.height - len(self.impassable)
                    if loop_length is not None:
                        good_choice = loop_length == self.width * self.height - len(self.impassable)

                    if good_choice:
                        yield choice

        def fill_region_dfs(grid, empty, region):
            if not region:
                yield grid, empty
                return
            item = next(iter(region))

            for choice in choices(grid, empty, item):
                # print(f"Set {item=} to {choice=}")
                if len(region) == 1:
                    # On the last one we check for a full loop
                    loop_length = self.path_length(grid, empty, item, choice)

                    if loop_length and loop_length != self.width * self.height - len(self.impassable):
                        # print(f"NOPE bad loop {loop_length=} after setting {item=} to {choice=}")
                        return None
                yield from fill_region_dfs(grid | {item: choice}, empty - {item}, region - {item})
                # if result:
                #    return result
            # print(f"NOPE backtrack, no choices for {item=}")

        yield from fill_region_dfs(self.grid, self.empty, region)
        # if not result:
        #     raise ValueError("Gah")

        # print("Got a result!")
        # self.grid, self.empty = result

    def fill_regions(self):
        regions = sorted(self.regions, key=lambda x: len(x))

        new_regions = []
        phase = 1
        old_len = len(regions)

        while len(regions) == old_len:
            results = {}
            # print(f"New Phase {phase=} {len(regions)=}")
            old_len = len(regions)
            phase += 1
            for i, region in enumerate(regions):
                # print(f"Working on region {i+1} of {len(regions)}")
                region_results = list(self.fill_region(region))
                if len(region_results) == 1:
                    grid, self.empty = region_results[0]
                    for pos in region:
                        self.grid[pos] = grid[pos]
                else:
                    new_regions.append(region)
                    results[region] = region_results
            regions = new_regions

        # Now we have a smaller number of regions and the possible solutions for each, we can DFS through them all
        def fill_grid_dfs(pos):
            # Cycle of the possible configs for the first region
            region, r_results = results[pos]
            self.empty -= region
            for grid, empty in r_results:
                for p in region:
                    self.grid[p] = grid[p]

                # Test if it's still valid; we need there to be a single path consuming everything
                length = self.path_length(self.grid, self.empty, p, grid[p])
                if length and length != self.width * self.height - len(self.impassable) - len(self.empty):
                    continue

                # It's consistent, so try the next (unless we're done)
                if pos + 1 == len(results):
                    return True

                if fill_grid_dfs(pos + 1):
                    return True
            self.empty |= region
            for p in region:
                del self.grid[p]

        results = list(results.items())
        # print(results[0])
        if results:
            fill_grid_dfs(0)


with open(sys.argv[1]) as file:
    grid = Grid(file.readlines())

print("Initial grid:")
print(grid)
grid.fill_part_one()
print("=" * (grid.width + 2))
print("Part 1 grid:")
print("=" * (grid.width + 2))
print(grid)
print(grid.cost())

grid.flood_fill_empty()
grid.fill_regions()
print("Part 2 grid:")
print("=" * (grid.width + 2))
print(grid)
print(grid.cost())
