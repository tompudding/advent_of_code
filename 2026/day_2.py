import sys
import collections
import math

indices = {letter: index for index, letter in enumerate("roygbv")}

with open(sys.argv[1], "r") as file:
    path = [indices[c] for c in file.read().strip()]


def get_path_distance(path):
    pos = 0
    travelled = 0

    for next_pos in path:
        distance = next_pos - pos
        if distance <= 0:
            distance += len(indices)
        travelled += distance
        pos = next_pos

    return travelled


best_path = list(range(len(indices)))
best_path = best_path[:1] + list(reversed(best_path[1:]))

print(get_path_distance(path))
print(get_path_distance(sorted(path, key=lambda x: best_path.index(x))))
