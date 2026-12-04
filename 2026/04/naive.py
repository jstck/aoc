#!/usr/bin/env python3

import sys
import itertools

sys.path.append("../..")
from lib.aoc import *

def is_match(barcode: str, instructions: str) -> bool:

    assert(len(barcode) >= len(instructions))

    li = len(instructions)

    for i in range(len(barcode)):
        cb = barcode[i]
        ci = instructions[i % li]

        if cb == "?":
            continue

        if cb == ci:
            continue

        return False

    return True

# Naive brute-force. Tries all combinations of sequences until it finds a match.
# Works for part 1, not realistically for part 2 (grinds to a halt after seq_length 9 or so,
# and needs to get well past 1000).

def match_instructions(input: str) -> int:
    
    length = len(input)

    symbols = "roygbv"

    #With lengths from 1 -> len(input)-1, try all possible combinations

    for seq_length in range(1, length):
        
        for instr in itertools.product(symbols, repeat=seq_length):
            candidate = "".join(instr)
            if is_match(input, candidate):
                print(f"{input}: {candidate} {seq_length}")
                return seq_length


    # No repeated patterns found, so the whole length of the input.
    print(f"{input}: {length} (no match)")
    return length

def part1(input: list[str]):
    total = 0

    for line in input:
        total += match_instructions(line)
    return total

def part2(input: list[str]):
    bigcode = "".join([line.strip() for line in input])

    return match_instructions(bigcode)

if __name__ == "__main__":
    run(part1, part2) # Add part2 here when it's time for it
