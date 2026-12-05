import sys
import itertools


def op_factory(op):
    match op:
        case "bksp":
            return lambda s: s[:-1] or "0"
        case "oct":
            return lambda s: f"{int(s):o}"
        case x if "->" in x:
            a, b = x.split("->")
            return lambda s: s.replace(a, b)
        case x if x.startswith("*"):
            n = int(x[1:])
            return lambda s: str(int(s) * n)
        case x if x.startswith("/"):
            n = int(x[1:])
            return lambda s: str(int(s) // n)
        case x if x.isdecimal():
            digits = str(int(x))
            return lambda s: digits if s == "0" else s + digits
        case _:
            raise ValueError()


with open(sys.argv[1], "r") as file:
    operations = [op_factory(part[1:-1]) for part in file.read().strip().split()]

# part 1
print(sum({int(a(b(c("0")))) for a, b, c in itertools.product(operations, repeat=3)}))

seen = {"0"}
frontier = {"0"}

while frontier:
    # Holy shit the walrus operator can bind in the condition of a comprehension wtf
    frontier = {val for op in operations for num in frontier if len(val := op(num)) <= 4} - seen
    seen |= frontier

print(sum(int(v) for v in seen))
