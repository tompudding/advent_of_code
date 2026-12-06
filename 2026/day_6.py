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

        # We're going to give each id a coordinate, starting with the top row
        id = self.by_count[2][0]
        self.coords = {}
        edge = set(self.by_count[2]) | set(self.by_count[3])

        # Start with the top row:
        pos = complex(0, 0)
        row = []

        while True:
            self.coords[id] = pos
            row.append(id)

            choices = {light for light in self.connections[id] if light not in self.coords}

            if len(choices) < 2:
                break

            id = (choices & edge).pop()
            pos = pos + Directions.RIGHT

        y = 1
        while row:
            # The next row is the one unplaced neighbour below each light, in the same order.
            row = [light for id in row for light in self.connections[id] if light not in self.coords]
            y += 1

            # Place every light in this row.
            for x, id in enumerate(row):
                self.coords[id] = complex(x, y)

        self.by_coords = {coord: id for id, coord in self.coords.items()}
        self.width = max(c.real for c in self.coords.values()) + 1
        self.height = max(c.imag for c in self.coords.values()) + 1

    def get_centre(self):
        return self.by_coords[complex(self.width // 2, self.height // 2)]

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

print(grid.get_centre())

grid.orient({1: complex(47, 30), 2: complex(29, 59), 3: complex(56, 35)})
print(grid.target_position(2026))
