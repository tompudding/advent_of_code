import sys
import itertools


def op_factory(op):

    def backspace(s):
        if len(s) == 1:
            return "0"
        return s[:-1]

    def octal(s):
        return f"{int(s):o}"

    def replace(a, b):
        def replace_a_b(s):
            return s.replace(a, b)

        return replace_a_b

    def multiply(a):
        def multiply_a(s):
            return str(int(s) * a)

        return multiply_a

    def divide(a):
        def divide_a(s):
            return str(int(s) // a)

        return divide_a

    def append(a):
        str_a = str(a)

        def append_a(s):
            if s == "0":
                return str_a
            return s + str_a

        return append_a

    match op:
        case "bksp":
            return backspace
        case "oct":
            return octal
        case x if "->" in x:
            return replace(*[part for part in x.split("->")])
        case x if x.startswith("*"):
            return multiply(int(x[1:]))
        case x if x.startswith("/"):
            return divide(int(x[1:]))
        case x if x.isdecimal():
            return append(int(x))
        case _:
            raise NotHandled()


with open(sys.argv[1], "r") as file:
    operations = [op_factory(part[1:-1]) for part in file.read().strip().split()]

part_1 = set()

for a, b, c in itertools.product(operations, repeat=3):
    num = "0"
    total = int(c(b(a(num))))
    part_1.add(total)

print(sum(part_1))
frontier = set("0")

while True:
    new_numbers = set()
    for op in operations:
        results = [op(num) for num in frontier]
        new_numbers |= {val for val in results if len(val) <= 4}

    old_len = len(frontier)
    frontier |= new_numbers

    if len(frontier) == old_len:
        # No new ones were added
        break

print(sum([int(v) for v in frontier]))
