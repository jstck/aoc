#!/usr/bin/env python3

from functools import cache
import sys


sys.path.append("../..")
from lib.aoc import *

@cache
def travel(a: str, b: str, alphabet: str = "roygbv") -> int:
    pos_a = alphabet.index(a)
    pos_b = alphabet.index(b)

    m = len(alphabet)

    d = (pos_b - pos_a) % m

    return d or m


def part1(input: str) -> int:
    cur = "r"
    d = 0
    for c in input:
        d += travel(cur, c)
        cur = c
    return d

#Greedy rearranging of program to maximize travel distance, as described in the problem statement
def part2(input: str) -> tuple[int,str]:
    cur: str="r"
    newprogram: list[str] = []

    #Counts of all available moves
    d: dict[str,int] = {}
    for c in input:
        d[c] = d.get(c, 0) + 1

    #Greedily pick the next move that maximizes travel distance
    total = 0
    while d:
        best = None
        best_dist = 0

        for c in d.keys():
            dist = travel(cur, c)
            if dist > best_dist:
                best_dist = dist
                best = c

        total += best_dist
        assert(best is not None)
        cur = best
        newprogram.append(cur)
        

        d[best] -= 1
        if d[best] == 0:
            del d[best]

    return total, "".join(newprogram)


# Fast part 2. The solution will always be all identical letters grouped, starting with
# the first one, then in descending order from last to second (so with the default alphabet,
# "rrvvbbggyyoo" with however many repeats there are of each letter). The only thing that matters
# for score is length of program, and which one is the final letter.
# Essentially every move will be "distance 6", but shorter in the "letter transitions". This would
# be "m*p-x" (x being "positions lost in transition"), equivalent to "m*(p-1)+k".
def part2_fast(program: str, alphabet: str = "roygbv") -> int:

    m = len(alphabet)
    p = len(program)
    
    assert(p > 0)
    assert(m > 0)

    # Find the "final letter" of the rearranged program.
    # This will be the second letter of the alphabet, or the next available letter after that,
    # or the first letter if nothing else is present in program.

    final_letter = alphabet[0]
    for i in range(1, m):
        c = alphabet[i]
        if c in program:
            final_letter = c
            break

    # Compute the "k" value, which is the distance from the first letter of the alphabet
    # to the final letter. This makes up for the "lost in transitions" part of the score.
    k = travel(alphabet[0], final_letter, alphabet)

    return m * (p-1) + k

if __name__ == "__main__":
    input = readinput()

    for line in input:
        if len(input) > 1:
            print("Part 1:", line, part1(line))
        else:
            print("Part 1:", part1(line))

    print()

    for line in input:
        score, program = part2(line)
        s2 = part2_fast(line)
        if len(input) > 1:
            print(f"Part 2: {line}->{program} {s2}/{score}")
        else:
            print("Part 2:", s2)
