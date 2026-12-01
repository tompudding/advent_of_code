import sys
import collections
import math

with open(sys.argv[1], "r") as file:
    counts = collections.Counter(int(line.strip()) for line in file)

print(math.prod((item for item, count in counts.most_common(3))))
print(math.prod((item for item, count in counts.most_common()[-3:])))
