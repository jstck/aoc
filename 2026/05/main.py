#!/usr/bin/env python3

from functools import cache
import itertools
import heapq
import sys

from collections.abc import Iterable

sys.path.append("../..")
from lib.aoc import *

# Caching speeds up part 1 by about 40%, but slows down part 2 by 60%.
# (part 1 has a lot of "repeat calls", part2 does not)
@cache
def pres_butan(button: str, value: int) -> int:
    if button == "bksp":
        return value // 10 #Strip rightmost digit (in decimal)

    if button == "oct":
        return int(str(oct(value))[2:]) #Convert to octal, parse as decimal

    if "->" in button:
        a,b = button.split("->")
        return int(str(value).replace(a,b))

    if button[0] == "*":
        a = int(button[1:])
        return value*a
    
    if button[0] == "/":
        a = int(button[1:])
        return value//a

    # Only remaining case should be a digit (or digits)
    a = int(button)
    return value * (10**(len(button))) + a

def run_sequence(buttons: Iterable[str]) -> int:
    value = 0

    for button in buttons:
        newvalue = pres_butan(button, value)

        #print(f"{value}, {button} -> {newvalue}")

        value = newvalue

    return value

def parseInput(input: list[str]):
    buttons = [x.lstrip("[ ").rstrip("] ") for x in input[0].split()]
    return buttons

def part1(input: list[str]):
    butans = parseInput(input)

    found: set[int] = set()

    for seq in itertools.product(butans, repeat=3):
        x = run_sequence(seq)
        found.add(x)
        #print(f"{", ".join(seq)}: {x}")

    return sum(found)


def part2(input: list[str]):
    butans = parseInput(input)

    hq = []
    found: set[int] = set([0])
    heapq.heappush(hq, (0,0))

    while len(hq) > 0:
        n, val = heapq.heappop(hq)

        for butan in butans:
            newval = pres_butan.__wrapped__(butan, val)

            if newval < 10000 and newval not in found:
                #print(f"Found {newval} after {n+1} presses")
                found.add(newval)
                heapq.heappush(hq, (n+1, newval))

    return sum(found)


if __name__ == "__main__":
    run(part1, part2)
