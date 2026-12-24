import sys
import functools


class Instruction:
    def __init__(self, value, condition):
        self.value = value
        self.condition = condition

    def __repr__(self):
        return f"{self.name} {self.value}" + ("" if not self.condition else f" if {self.condition}")


class LessThan:
    def __init__(self, limit):
        self.limit = limit

    def apply(self, num):
        return num < self.limit

    def apply_to(self, range):
        if range.start >= self.limit:
            return None
        range.start = min(range.start, self.limit - 1)
        range.end = min(range.end, self.limit - 1)
        return range

    def apply_to_not(self, range):
        if range.end < self.limit:
            return None
        return Range(max(self.limit, range.start), max(self.limit, range.end))

    def __repr__(self):
        return f"< {self.limit}"


class GreaterThan:
    def __init__(self, limit):
        self.limit = limit

    def apply(self, num):
        return num > self.limit

    def apply_to(self, range):
        if range.end <= self.limit:
            return None
        range.start = max(range.start, self.limit + 1)
        range.end = max(range.end, self.limit + 1)
        return range

    def apply_to_not(self, range):
        if range.start > self.limit:
            return None
        return Range(min(self.limit, range.start), min(self.limit, range.end))

    def __repr__(self):
        return f"> {self.limit}"


class Add(Instruction):
    name = "ADD"

    def execute(self, cpu):
        if self.condition is None or self.condition.apply(cpu.acc):
            cpu.acc += self.value

    def possible_full(self, targets):
        if self.condition:
            return [num for num in targets if not self.condition.apply(num)] + [
                total for num in targets if self.condition.apply(total := num - self.value)
            ]
        else:
            return [num - self.value for num in targets]

    def possible(self, targets):
        if self.condition:
            no_condition = [final for range in targets if (final := self.condition.apply_to_not(range))]
            cond = [
                final for range in targets if (final := self.condition.apply_to(range.shift(-self.value, 1)))
            ]
            return [range for range in (*no_condition, *cond) if range]
        else:
            return [range.shift(-self.value, 1) for range in targets]


class Rsub(Instruction):
    name = "RSUB"

    def execute(self, cpu):
        if self.condition is None or self.condition.apply(cpu.acc):
            cpu.acc = self.value - cpu.acc

    def possible_full(self, targets):
        if self.condition:
            return [num for num in targets if not self.condition.apply(num)] + [
                total for num in targets if self.condition.apply(total := self.value - num)
            ]
        else:
            return [self.value - num for num in targets]

    def possible(self, targets):
        if self.condition:
            no_condition = [final for range in targets if (final := self.condition.apply_to_not(range))]
            cond = [
                final for range in targets if (final := self.condition.apply_to(range.shift(self.value, -1)))
            ]
            return [range for range in (*no_condition, *cond) if range]
        else:
            return [range.shift(self.value, -1) for range in targets]


@functools.total_ordering
class Range:
    """Range from [start,end)"""

    def __init__(self, start, end):
        self.start = start
        self.end = end

    def __len__(self):
        return self.end + 1 - self.start

    def __repr__(self):
        return f"[{self.start}-{self.end}]"

    def __bool__(self):
        return self.end >= self.start

    def shift(self, value, dir):
        self.start, self.end = sorted([self.start * dir + value, self.end * dir + value])
        return self

    def __lt__(self, other):
        return (self.start, self.end) < (other.start, other.end)

    def __eq__(self, other):
        return (self.start, self.end) == (other.start, other.end)


def merged(ranges):
    out = []
    current = None
    for i, range in enumerate(ranges):
        if current is None:
            current = range
            continue

        if range.start <= current.end + 1:
            current.end = range.end
            continue

        out.append(current)
        current = range

    out.append(current)
    return out


class Computer:
    def __init__(self, instructions):
        self.instructions = instructions

    def run(self, acc=0):
        self.acc = acc
        for instruction in self.instructions:
            instruction.execute(self)
        return self.acc

    def possible_solutions_full(self, target):
        possible = [target]
        print(possible)
        for i, instruction in enumerate(reversed(self.instructions)):
            possible = instruction.possible_full(possible)
            print(i, instruction, possible)
        return len(possible)

    def possible_solutions(self, target):
        possible = [Range(target, target)]
        print(possible)
        for i, instruction in enumerate(reversed(self.instructions)):
            possible = merged(sorted(instruction.possible(possible)))
            print(i, instruction, len(possible))
        return sum(len(p) for p in possible)


instructions = []
with open(sys.argv[1]) as file:
    for line in file:
        line = line.strip()
        condition = None
        if " if acc " in line:
            line, rest = line.split(" if acc ")
            comparitor, value = rest.split()
            value = int(value)
            if comparitor == "<":
                condition = LessThan(value)
            elif comparitor == ">":
                condition = GreaterThan(value)
        if "acc +" in line:
            instructions.append(Add(int(line.split("acc = acc +")[1].strip()), condition))
        elif " - acc" in line:
            instructions.append(Rsub(int(line.split()[2].strip()), condition))

cpu = Computer(instructions)
print(cpu.run(2026))

print(cpu.possible_solutions(2026))
