import sys
import math


def get_stage_for_length(seed, length):
    dis = 1 + 8 * (length - len(seed))
    return int(math.ceil((-1 + dis**0.5) / 2))


def get_password_char(seed, step, p):
    if p < len(seed):
        return seed[p]

    length = len(seed) + (step**2 + step) // 2
    # The final step characters are from position step in step-1, reversed
    from_end = length - 1 - p

    if from_end < step:
        return get_password_char(seed, step - 1, step - 1 + from_end)

    # Otherwise we're just getting p from step-1, but we might as well jump as far back as we can
    step = get_stage_for_length(seed, p + 1)
    return get_password_char(seed, step, p)


def gen_password(seed, pos, length):
    # Apparently we're using 1-up line maniacs
    pos -= 1
    # First to get the final step.
    # password_length(step) = len(seed) + (step**2 + step)/2
    # step**2 + step - (password_length-len(seed))*2 = 0
    step = get_stage_for_length(seed, pos + length)
    return "".join(get_password_char(seed, step, p) for p in range(pos, pos + length))


with open(sys.argv[1]) as file:
    seed, start, length = [line.split(": ")[1].strip() for line in file]
start, length = (int(v) for v in (start, length))

print(gen_password(seed, start, length))
print(gen_password(seed, 100000000000000 + start, length))
