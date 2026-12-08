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

import math
import sys


sys.path.append("../..")
from lib.aoc import *

# Triangular number
def triangular(n: int) -> int:
    return (n*(n+1))//2

# Reverse of that, find which n gives a triangular number t. Returns n that gives the triangular
# number equal to just under t, as well as the "offset" from it (t-triangular(n))
def antitriangular(t: int) -> tuple[int,int]:
    # Since 2*t = n^2+n, n=sqrt(2t) can be too big. Start one below and then usually step forward. It's cheap.
    n = math.isqrt(2*t)-1

    t1 = triangular(n)
    t2 = triangular(n+1)

    while t2<=t:
        n += 1
        t1,t2 = t2,triangular(n+1)

    return n, t-t1

# For any, find out which position it was copied from
def prev_pos(p: int, s: int) -> int:
    assert p>=s #don't break the seed apart
    n, offset = antitriangular(p-s)

    return 2*n-offset



def find_character(p: int, seed: str) -> str:
    s = len(seed)
    while p >= s:
        p = prev_pos(p, s)

    return seed[p]




def part1(input: list[str]):

    seed, start, length = (x.split(":")[-1].strip() for x in input)

    start = int(start)
    length = int(length)

    pw = list(seed)

    n=1 #Keep same 1-based indexing as example so -1 a lot
    while len(pw) <= start + length:
        newbit = pw[n-1:2*n-1]


        pw += reversed(newbit)

        calclen = len(seed) + ((n+1)*n)//2

        #print(n, calclen, len(pw), "".join(newbit), "->", "".join(pw))
        n += 1

    #for i in range(len(pw)):
    #    print(i+1, (i+1) % (int(pw[i])))

    return "".join(pw[start-1:start-1+length])

def part2(input: list[str]):

    seed, start, length = (x.split(":")[-1].strip() for x in input)

    start = int(start) + 100000000000000
    length = int(length)

    pw = []

    for p in range(start-1, start+length-1):
        pw.append(find_character(p,seed))

    return "".join(pw)

if __name__ == "__main__":
    run(part1,part2) # Add part2 here when it's time for it
