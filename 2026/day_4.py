import sys
import itertools


def period(barcode):
    for putative_period in range(1, len(barcode) + 1):
        set_chars = [None for i in range(putative_period)]

        for i, char in enumerate(barcode):
            p = i % putative_period
            if char == "?":
                continue
            if set_chars[p] is None:
                set_chars[p] = char
                continue
            if char != set_chars[p]:
                break
        else:
            return putative_period


with open(sys.argv[1], "r") as file:
    barcodes = [line.strip() for line in file]

print(sum(period(barcode) for barcode in barcodes))
print(period("".join(barcodes)))
