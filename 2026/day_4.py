import sys


def period(barcode):
    for putative_period in range(1, len(barcode) + 1):
        for cut in range(putative_period):
            if len(set(barcode[cut::putative_period]) - {"?"}) > 1:
                break
        else:
            return putative_period


with open(sys.argv[1]) as file:
    barcodes = [line.strip() for line in file]

print(sum(period(barcode) for barcode in barcodes))
print(period("".join(barcodes)))
