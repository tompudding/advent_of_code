import sys
import itertools

grid = set()
rows = []

with open(sys.argv[1], "r") as file:
    for y, line in enumerate(file):
        row = set()
        for x, char in enumerate(line.strip()):
            if char == "#":
                grid.add((x, y))
                row.add(x)
        rows.append(row)

count = 0

for y, row in enumerate(rows):
    for a, b in itertools.combinations(row, 2):
        # a and b are the positions of our putative rectangle top
        if a > b:
            a, b = b, a

        size = b - a
        c = a, y + size
        d = b, y + size

        count += c in grid and d in grid

print(count)
count = 0
for a, b in itertools.combinations(grid, 2):
    # We only want to consider the top-right edge, so if it's vertical we skip it; we'll pick up the horizontal one in that case
    if b[0] == a[0]:
        continue

    # Make sure we're looking at the right-side edge
    if b[0] < a[0]:
        a, b = b, a

    # Then it needs to be going downwards
    if b[1] < a[1]:
        continue

    x_diff = b[0] - a[0]
    y_diff = b[1] - a[1]
    c = ((a[0] - y_diff), (a[1] + x_diff))
    d = ((b[0] - y_diff), (b[1] + x_diff))

    count += c in grid and d in grid


print(count)
