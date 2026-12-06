import sys
import collections
import cmath


class Directions:
    UP = complex(0, -1)
    RIGHT = complex(1, 0)
    DOWN = complex(0, 1)
    LEFT = complex(-1, 0)

    all = (
        RIGHT,
        DOWN,
        LEFT,
        UP,
    )


class Grid:
    def __init__(self, lights):
        self.by_count = collections.defaultdict(list)

        self.connections = collections.defaultdict(set)

        for id, light_list in lights.items():
            for other_id in light_list:
                self.connections[id].add(other_id)
                self.connections[other_id].add(id)

        for id, connections in self.connections.items():
            self.by_count[len(connections)].append(id)

    def get_centre(self):
        current = self.connections
        while len(edge := {p for p, connections in current.items() if len(connections) < 4}) > 1:
            current = {p: [id for id in l if id not in edge] for p, l in current.items() if p not in edge}

        if len(current) != 1:
            print(len(current))

            raise ValueError()

        return list(current)[0]

    def label(self):
        # We're going to give each id a coordinate, starting at a corner and working round. Our first corner will get 0,0 arbitrarily
        start = self.by_count[2][0]
        self.coords = {start: complex(0, 0)}
        edge = set(self.by_count[2]) | set(self.by_count[3])
        by_count = self.by_count

        # Start with the top row:
        id = start
        last_id = start
        pos = complex(0, 0)
        row_start = start

        while True:
            self.coords[id] = pos
            # The next positions sorted by the fewest unknown connections so the first is along the row and the second (if present) is down.
            # If there's only one we're at a corner
            choices = sorted(
                [light for light in self.connections[id] if light not in self.coords],
                key=lambda x: len(self.connections[x]),
            )

            if len(choices) == 2:
                next_id, down_id = choices
                self.coords[down_id] = pos + Directions.DOWN
            else:
                self.coords[choices[0]] = pos + Directions.DOWN
                break

            last_id = id
            id = next_id
            pos = pos + Directions.RIGHT
        self.by_coords = {coord: id for id, coord in self.coords.items()}

        # Subsequent rows are easy
        width = int(max(c.real for c in self.coords.values())) + 1

        for y in range(width):
            for x in range(width):
                id = self.by_coords[complex(x, y)]
                down_id = [light for light in self.connections[id] if light not in self.coords]
                if len(down_id) == 1:
                    self.coords[down_id[0]] = complex(x, y + 1)
                    self.by_coords[complex(x, y + 1)] = down_id[0]

    def orient(self, target_positions):
        # Use the first reference light as the anchor everything else is measured from.
        reference_ids = list(target_positions)
        anchor_id = reference_ids[0]
        anchor_target = target_positions[anchor_id]
        other_ids = reference_ids[1:]

        # There are only 8 possible orientations (4 rotations, each with or
        # without a flip), so try them all.
        for flip in [False, True]:
            for rotation in Directions.all:
                # Does this orientation put every other reference light where it belongs?
                if all(
                    self.move(light_id, anchor_id, anchor_target, rotation, flip)
                    == target_positions[light_id]
                    for light_id in other_ids
                ):
                    # Found it: only now store the orientation on the grid.
                    self.anchor_id = anchor_id
                    self.anchor_target = anchor_target
                    self.rotation = rotation
                    self.flip = flip
                    return

        raise ValueError()

    def target_position(self, light_id):
        return self.move(light_id, self.anchor_id, self.anchor_target, self.rotation, self.flip)

    def move(self, light_id, anchor_id, anchor_target, rotation, flip):
        # Where is this light relative to the anchor, in my coordinates?
        offset = self.coords[light_id] - self.coords[anchor_id]

        if flip:
            offset = offset.conjugate()

        return anchor_target + rotation * offset


with open(sys.argv[1]) as file:
    lights = {}
    for line in file:
        line = line.strip()
        if line[0] == "#":
            continue
        id, light_list = line.split("-")
        lights[int(id)] = [int(light) for light in light_list.split(",")]


grid = Grid(lights)
print(len(grid.connections))
print(grid.get_centre())

grid.label()
# grid.reference({1: complex(11, 20), 2: complex(10, 22), 3: complex(12, 20)})
grid.orient({1: complex(47, 30), 2: complex(29, 59), 3: complex(56, 35)})
# print(grid.get_reference_coord(7))
print(grid.target_position(2026))
