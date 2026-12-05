#!/usr/bin/env python3

from functools import cache
import itertools
import heapq
import sys

from collections.abc import Iterable
from collections.abc import Callable

sys.path.append("../..")
from lib.aoc import *

type Op = Callable[[int], int]

def make_op(button: str) -> Op:

    button = button.lstrip("[ ").rstrip("] ")
    if button == "bksp":
        return lambda x: x//10
        
    if button == "oct":
        return lambda x: int(str(oct(x))[2:])

    if "->" in button:
        a,b = button.split("->")
        return lambda x: int(str(x).replace(a,b))

    if button[0] == "*":
        a = int(button[1:])
        return lambda x: x*a
    
    if button[0] == "/":
        a = int(button[1:])
        return lambda x: x//a

    # Only remaining case should be a digit (or digits)
    a = int(button)
    b = len(button)
    return lambda x: x * (10**(b)) + a

def run_sequence(buttons: Iterable[Op]) -> int:
    value = 0

    for button in buttons:
        newvalue = button(value)

        value = newvalue

    return value

def parseInput(input: list[str]) -> list[Op]:
    return [make_op(x) for x in input[0].split()]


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
            newval = butan(val)

            if newval < 10000 and newval not in found:
                #print(f"Found {newval} after {n+1} presses")
                found.add(newval)
                heapq.heappush(hq, (n+1, newval))

    return sum(found)


if __name__ == "__main__":
    run(part1, part2)
