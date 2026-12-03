#!/usr/bin/env python3

import itertools
import sys


sys.path.append("../..")
from lib.aoc import *
from lib.grid import Grid
from lib.sparsegrid import SparseGrid

# Complete search for part 1 in O(n^3).
# Runs just fine but can be done quicker if grid was stored grouped by diagonals and checking
# pairs along each diagonal (and then just checking if the other two corners exist).
def part1(grid: Grid) -> int:

    count=0

    for x1 in range(grid.size_x-1):
        for y1 in range(grid.size_y-1):


            if grid[x1,y1] != "#":
                continue

            for size in range(1, min(grid.size_x-x1, grid.size_y-y1)):
                x2,y2 = x1+size, y1+size

                if grid[x1,y2] != "#":
                    continue
                if grid[x2,y1] != "#":
                    continue
                if grid[x2,y2] != "#":
                    continue
                
                #print(x1,y1,x2,y2)
                count += 1

    return count

# Complete search in O(n^4) time (about n^4/12 checks, or about 32 million for 140x140 input).
# Takes about 6 seconds on my machine. Works for the given input, but kind of crude.
def part2(grid: Grid) -> int:

    count=0

    def is_tree(pos: tuple[int,int]) -> bool:
        return grid[pos] == "#"

    for x1 in range(grid.size_x-1):
        for y1 in range(grid.size_y-1):
            for size in range(1, min(grid.size_x-x1, grid.size_y-y1)):

                x2,y2 = x1+size, y1+size
                for rot in range(size):
                    
                    p1 = (x1, y1+rot)
                    if not is_tree(p1):
                        continue

                    p2 = (x1+rot, y2)
                    if not is_tree(p2):
                        continue

                    p3 = (x2, y2-rot)
                    if not is_tree(p3):
                        continue

                    p4 = (x2-rot, y1)
                    if not is_tree(p4):
                        continue

                    count += 1

    return count

# Check all pairs of trees, and check if the other two corners of that rotated square
# also are trees. O(n^2+t^2) (n=grid size, t=trees). Can cheaply do part 1 at the same time.
# Wins mostly because the "full input" grid is rather sparse.
# In a "worst case" dense grid, t=n^2 -> t^2= n^4, so it's still O(n^4).
def part2_fast(grid: Grid) -> tuple[int, int]:

    treelist: list[tuple[int,int]] = []
    treeset: set[tuple[int,int]] = set()

    for pos in grid:
        if grid[pos] == "#":
            treelist.append(pos)
            treeset.add(pos)

    count_p1=0
    count_p2=0

    for p1, p2 in itertools.combinations(treelist, 2):

        dx, dy = p2[0]-p1[0], p2[1]-p1[1]

        # Parity check (otherwise other two corners would be on non-integer coordinates)
        if not (dx+dy)%2 == 0:
            continue

        # Steps to get to the other two corners.
        a = (dx-dy)//2
        b = (dx+dy)//2

        p3 = (p1[0]+a, p1[1]+b)
        if not p3 in treeset:
            continue

        p4 = (p2[0]-a, p2[1]-b)
        if not p4 in treeset:
            continue

        count_p2 += 1

        # A straight, "un-rotated" square that counts for part 1.
        if dx == dy:
            count_p1 += 1

    # Each square is found twice for part 2 (each pair of diagonal corners), so just divide by 2
    # but check to make sure it is even.
    # Part1 is not double-counted since it does not include dx==-dy cases.
    assert(count_p2%2 == 0)
    return count_p1, count_p2//2

if __name__ == "__main__":
    input = readinput()

    grid = Grid(input)

    #p1 = part1(grid)
    #print("Part 1:", p1)
    #p2 = part2(grid)
    #print("Part 2:", p2)

    p1, p2 = part2_fast(grid)
    print("Part 1:", p1)
    print("Part 2:", p2)