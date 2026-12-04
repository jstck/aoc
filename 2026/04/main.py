#!/usr/bin/env python3

import sys


sys.path.append("../..")
from lib.aoc import *

def match_instructions(input: str) -> int:
    
    length = len(input)

    #With lengths from 1 -> len(input)-1, try "folding" the string on itself and
    # see if each position matches (max one non-? symbol)
    for seq_length in range(1, length):
        match = True

        # Look at each position in the "first repeat" of the sequence
        for pos in range(seq_length):

            letter = None


            # Check everywhere it "folds" on itself
            for fold_pos in range(pos, length, seq_length):
                #print(f"  Checking fold_pos={fold_pos} symbol={input[fold_pos]} letter={letter}")
                if input[fold_pos] == "?":
                    continue

                if letter is None:
                    letter = input[fold_pos]
                    continue

                if letter == input[fold_pos]:
                    continue

                #Found a mismatch, so this sequence length is not valid
                match = False
                break

        if match:
            #print(f"{input}: {seq_length}")
            return seq_length

    # No repeated patterns found, so the whole length of the input.
    #print(f"{input}: {length} (no match)")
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
