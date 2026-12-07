#!/usr/bin/env python3

#import functools
#from functools import cache
#from itertools import combinations
#import itertools
#import collections
#from queue import PriorityQueue
#import heapq
#from dataclasses import dataclass
#from typing import Dict, List, Set, Tuple, Union, Optional

#import math
import re
import sys

from fractions import Fraction


sys.path.append("../..")
from lib.aoc import *
#from lib.grid import Grid
#from lib.grid import SparseGrid

def parseInput(input: list[str]) -> tuple[dict[str, tuple[int, int]], list[tuple[str, str, int, int]], list[tuple[str, str, str]], list[dict[str, Fraction]]]:

    re_known = re.compile(r'^([A-Z]+) is at ([+-]?[0-9]+),([+-]?[0-9]+)$')
    re_relative = re.compile(r'^([A-Z]+) is ([+-]?[0-9]+),([+-]?[0-9]+) from ([A-Z]+)$')
    re_between = re.compile(r'^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$')

    known: dict[str,tuple[int,int]] = {}
    relative: list[tuple[str,str,int,int]] = []
    between: list[tuple[str,str,str]] = []

    equations: list[dict[str,Fraction]] = []

    for line in input:

        # E is at 10379,13888
        match = re_known.match(line)
        if match:
            s = match.group(1)
            x = int(match.group(2))
            y = int(match.group(3))
            known[s] = (x,y)

            equations.append({s: Fraction(1), "_x": Fraction(x), "_y": Fraction(y)})

            continue
        # G is +0,-0 from H
        match = re_relative.match(line)
        if match:
            a = match.group(1)
            x = int(match.group(2))
            y = int(match.group(3))
            b = match.group(4)
            relative.append((a,b,x,y))

            equations.append({a: Fraction(1), b: Fraction(-1), "_x": Fraction(x), "_y": Fraction(y)})

            continue

        # SHOVEL is between F and C
        match = re_between.match(line)
        if match:
            a = match.group(1)
            b = match.group(2)
            c = match.group(3)
            between.append((a,b,c))

            equations.append({a: Fraction(2), b: Fraction(-1), c: Fraction(-1), "_x": Fraction(0), "_y": Fraction(0)})
            continue

        print(line)
        assert(False)

    return known,relative,between,equations



def part1(input: list[str]):
    known: dict[str,tuple[int,int]]
    relative: list[tuple[str,str,int,int]]
    between: list[tuple[str,str,str]]

    known, relative, between, _ = parseInput(input)

    while True:
        newstuff = False

        for a, b, x, y in relative:

            if b in known:
                x0,y0 = known[b]

                known[a] = (x0+x,y0+y)
                newstuff = True
                #print(f"Found {a}")

        for a, b, c in between:
            if b in known and c in known:
                x0,y0 = known[b]
                x1,y1 = known[c]

                x,y = (x0+x1)//2, (y0+y1)//2

                known[a] = (x,y)
                newstuff = True
                #print(f"Found {a}")

        if not newstuff:
            #print("Nothing new found")
            break

    #for s, (x,y) in known.items():
    #    print(f"{s}:{x},{y}")

        #Purge all rules where all things are known
        relative = [(a,b,x,y) for (a,b,x,y) in relative if (a not in known) or (b not in known)]
        between = [(a,b,c) for (a,b,c) in between if (a not in known) or (b not in known) or (c not in known)]

    x,y = known['SHOVEL']

    return f"{x},{y}"

def part2(input: list[str]):
    known: dict[str,tuple[int,int]]
    relative: list[tuple[str,str,int,int]]
    between: list[tuple[str,str,str]]
    equations: list[dict[str,Fraction]]
    
    known, relative, between, equations = parseInput(input)

    while True:
        newstuff = False

        relatives: set[tuple[str,str]] = set()

        for a, b, x, y in relative:

            relatives.add((a,b))
            relatives.add((b,a))

            if b in known:
                x0,y0 = known[b]

                known[a] = (x0+x,y0+y)
                newstuff = True
                #print(f"Found {a}")
            elif a in known and b not in known:
                x1,y1 = known[a]
                known[b] = (x1-x,y1-y)
                newstuff = True
                #print(f"Found {b} (backwards relative)")

  

        for a,b,c in between:
            if b in known and c in known:
                x0,y0 = known[b]
                x1,y1 = known[c]

                x,y = (x0+x1)//2, (y0+y1)//2

                known[a] = (x,y)
                newstuff = True
                #print(f"Found {a}")
            elif a in known:
                if b in known and c not in known:
                    x0,y0 = known[b]
                    x1,y1 = known[a]
                    dx,dy = x1-x0,y1-y0
                    known[c] = (x0+2*dx, y0+2*dy)
                    newstuff = True
                    #print(f"Found {c} (backwards between)")

                elif c in known and b not in known:
                    x0,y0 = known[c]
                    x1,y1 = known[a]
                    dx,dy = x1-x0,y1-y0
                    known[b] = (x0+2*dx, y0+2*dy)
                    newstuff = True
                    #print(f"Found {b} (backwards between)")


        if not newstuff:
            #print("Nothing new found")
            break

        #Purge all rules where all things are known
        relative = [(a,b,x,y) for (a,b,x,y) in relative if (a not in known) or (b not in known)]
        between = [(a,b,c) for (a,b,c) in between if (a not in known) or (b not in known) or (c not in known)]

    #for s, (x,y) in known.items():
    #    print(f"{s}:{x},{y}")

    # Gauss-Jordan elimination.
    # Each equation is {var: coef, ..., "_x": cx, "_y": cy}, meaning sum(coef*var) = (cx,cy).
    # pivots[V] is an equation where V has coefficient 1, and V appears in no other
    # pivot equation. So a pivot equation that is just {V: 1, "_x": x, "_y": y} means V = (x,y).
    CONSTS = ("_x", "_y")
    pivots: dict[str,dict[str,Fraction]] = {}

    def subtract(eq: dict[str,Fraction], factor: Fraction, other: dict[str,Fraction]):
        """eq -= factor * other, in place. Variables that end up at 0 are removed."""
        for k, v in other.items():
            new = eq.get(k, Fraction(0)) - factor * v
            if new == 0 and k not in CONSTS:
                eq.pop(k, None)
            else:
                eq[k] = new

    equations.sort(key=len)

    for equation in equations:
        eq = dict(equation)

        # 1. Substitute out every variable that already has a pivot.
        #    (pivots[v] contains no other pivot variables, so this can't bring new ones in.)
        for v in [k for k in eq if k in pivots]:
            subtract(eq, eq[v], pivots[v])

        variables = [k for k in eq if k not in CONSTS]

        # 2. No variables left: either 0 = 0 (redundant) or 0 = something (contradiction).
        if not variables:
            assert eq["_x"] == 0 and eq["_y"] == 0, f"Inconsistent equation: {equation}"
            continue

        # 3. Pick a pivot and scale the equation so its coefficient is 1.
        p = variables[0]
        coef = eq[p]
        eq = {k: v / coef for k, v in eq.items()}

        # 4. Remove the new pivot from all existing pivot equations.
        for other in pivots.values():
            if p in other:
                subtract(other, other[p], eq)

        pivots[p] = eq

    # Fully solved = only the pivot itself plus _x and _y left.
    solved = {v: (eq["_x"], eq["_y"]) for v, eq in pivots.items() if len(eq) == 3}
    #print(f"Solved by elimination: {len(solved)}")

    # Cross-check against the propagation above.
    for v, (x, y) in known.items():
        assert solved[v] == (x, y), f"Mismatch for {v}: {solved[v]} vs {(x, y)}"
    #print(f"All {len(known)} propagated locations agree")

    x,y = solved['X']
    assert x.denominator == 1 and y.denominator == 1, "X isn't at integer coordinates"

    return f"{x},{y}"


if __name__ == "__main__":
    run(part1,part2) # Add part2 here when it's time for it
