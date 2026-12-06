import sys
import collections
import cmath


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
        origin = self.by_count[2][0]
        coords = {origin: complex(0, 0)}
        by_coord = {complex(0, 0): origin}
        directions = [complex(1, 0), complex(0, 1), complex(-1, 0), complex(0, -1)]
        edge = set(self.by_count[2]) | set(self.by_count[3])
        by_count = self.by_count
        start = origin
        seen = set(edge)
        level = 0
        connections = self.connections

        while len(edge) > 1:
            # print("*" * 80)
            start = by_coord[complex(level, level)]
            # print(f"{start=}")
            current_direction = 0
            if level == 0:
                # On the first loop we choose the direction arbitrarily
                item = next(iter(connections[start]))
            else:
                # For subsequent loops we know which is the right way
                item = by_coord[complex(level, level) + directions[current_direction]]
            last_item = start
            pos = coords[start]

            while True:
                next_pos = pos + directions[current_direction]
                coords[item] = next_pos
                by_coord[next_pos] = item
                # The next one is the other member of the edge that isn't the last item
                next_items = (set(connections[item]) & edge) - {last_item}
                # print(f"{item=} {coords=} {next_items=} {connections[item]=} {edge=}")
                assert len(next_items) == 1

                # We can also label the other branch which will be the new edge while we're here
                ortho = set(connections[item]) - edge
                if len(ortho) == 1:
                    ortho = ortho.pop()
                    coords[ortho] = next_pos + directions[current_direction] * 1j
                    by_coord[next_pos + directions[current_direction] * 1j] = ortho
                elif len(ortho) == 0:
                    # If we're a corner we need to switch direction
                    current_direction += 1
                    if current_direction >= len(directions):
                        break
                else:
                    raise jim

                last_item = item
                item = next_items.pop()
                pos = next_pos

            # print(coords)

            connections = {
                p: [id for id in l if id not in seen] for p, l in connections.items() if p not in seen
            }

            by_count = collections.defaultdict(list)
            for id, l in connections.items():
                by_count[len(l)].append(id)

            edge = set(by_count[2]) | set(by_count[3])
            seen |= edge
            level += 1
        self.coords = coords
        self.by_coord = {coord: id for id, coord in coords.items()}
        self.size = [int(max(c.real for c in self.by_coord)), int(max(c.imag for c in self.by_coord))]

    def reference(self, coords):
        # Given a list of id to coordinate maps, we have to set an offset for our grid, and possible flips
        data = list(coords.items())
        start_id, start_pos = data[0]
        self.flip = False

        my_pos = self.coords[start_id]
        self.offset_reference = start_id
        self.offset = start_pos

        diff = data[0][1] - data[1][1]
        my_diff = self.coords[data[0][0]] - self.coords[data[1][0]]

        diff = cmath.polar(data[0][1] - data[1][1])
        my_diff = cmath.polar(self.coords[data[0][0]] - self.coords[data[1][0]])
        print("a", diff, my_diff, diff[0] / my_diff[0], diff[1] - my_diff[1])

        rotation = cmath.rect(diff[0] / my_diff[0], diff[1] - my_diff[1])

        # Our coordinate system can be a rotation or a flip (or both) of theirs. The angle between our diffs
        # must be 90 degrees if it's a rotation, or 90 degrees of our flipped diff if not. I think

        if abs(rotation.imag) == 1:
            # we're done
            self.rotation = rotation
            return

        # Try a flip?
        my_diff = cmath.polar((self.coords[data[0][0]] - self.coords[data[1][0]]).conjugate())
        rotation = cmath.rect(diff[0] / my_diff[0], diff[1] - my_diff[1])
        if abs(rotation.imag) == 1:
            self.rotation = rotation.conjugate()
            self.flip = True
            return
        else:
            raise jim

        print(self.offset, self.rotation)

    def get_reference_coord(self, coord):
        coord = self.coords[coord]
        ref_coord = self.coords[self.offset_reference]
        diff = ref_coord - coord
        if self.flip:
            diff = diff.conjugate()
        print(diff, self.offset, (diff * self.rotation))
        return self.offset + (diff * self.rotation)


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
grid.reference({1: complex(47, 30), 2: complex(29, 59), 3: complex(56, 35)})
# print(grid.get_reference_coord(7))
print(grid.get_reference_coord(2026))
