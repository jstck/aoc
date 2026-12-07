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
#import re
import sys
from collections.abc import Iterable

sys.path.append("../..")
from lib.aoc import *
from lib.sparsegrid import SparseGrid
from lib.grid import Grid
class Node:

    id: int
    neighbours: set[int]

    def __init__(self, id: int):
        self.id = id
        self.neighbours = set()

    def add_neighbour(self, neighbour: int):
        self.neighbours.add(neighbour)

    def remove_neighbour(self, neighbour: int):
        self.neighbours.remove(neighbour)

    def edges(self) -> int:
        return len(self.neighbours)

class Graph:
    nodes: dict[int,Node]

    def __init__(self):
        self.nodes = {}

    # Only way we're adding nodes is by adding an edge (pair of nodes)
    # just have to make sure both exist.
    def add_edge(self, a: int, b: int):
        if a not in self.nodes:
            self.nodes[a] = Node(a)

        node_a = self.nodes[a]

        if b not in self.nodes:
            node_b = self.nodes[b] = Node(b)

        node_b = self.nodes[b]

        node_a.add_neighbour(b)
        node_b.add_neighbour(a)

    def remove_node(self, a: int):

        #Delete the node itself
        node_a = self.nodes[a]
        del self.nodes[a]

        #Remove all its neighbours connections to it
        for n in node_a.neighbours:
            self.nodes[n].neighbours.remove(a)

    # Return the set of nodes that are "cornermost", being the ones with
    # the (same) lowest edge count (should be 1 or 2)
    def get_corners(self) -> Iterable[int]:

        assert(len(self.nodes)>0)

        edgecount: dict[int,int] = {}

        for id, node in self.nodes.items():
            edgecount[id] = len(node.neighbours)

        # Sort by lowest edge count
        s = sorted(edgecount.items(), key=lambda item: item[1])

        lowest = s[0][1]

        assert(lowest<=2)

        for i in range(len(s)):
            if s[i][1] == lowest:
                yield s[i][0]
            else:
                return

    # Return all nodes id's  with edge count <= 3
    def get_edge(self) -> Iterable[int]:
        for id, node in self.nodes.items():
            n = len(node.neighbours)
            if n <= 3:
                yield id


sys.path.append("../..")
from lib.aoc import *
#from lib.grid import Grid
#from lib.grid import SparseGrid


def make_graph(input: list[str]) -> Graph:
    g = Graph()

    for line in input:
        a, bs = line.split("-")

        a = int(a.strip())
        bs = [int(x.strip()) for x in bs.split(",")]

        for b in bs:
            g.add_edge(a,b)

    return g

def part1(input: list[str]):

    g: Graph = make_graph(input)

    while len(g.nodes) > 1:
        corners: list[int] = list(g.get_corners())

        #print(f"Peeling corners: {corners}")

        assert(len(corners) > 0)

        for corner in corners:
            g.remove_node(corner)

    assert(len(g.nodes)==1)

    return list(g.nodes)[0]

    
def part2(input: list[str]):

    g: Graph = make_graph(input)

    grid: SparseGrid[int] = SparseGrid([])

    if len(g.nodes) < 100:
        markers = {
            1: (11,20),
            2: (10,22),
            3: (12,20)
        }
        target = 7
    else:
        markers = {
            1: (47,30),
            2: (29,59),
            3: (56,35)
        }

        target = 2026

    corners = list(g.get_corners())
    edges = set(g.get_edge())

    grid_size = len(edges)//4 + 1

    assert(grid_size**2==len(g.nodes))

    # Walk the edge from one corner until we find the next corner. This is "row 0"
    pos = corners[0]
    top_edge: list[int] = [pos]
    edge_visited = set([pos])

    while True:
        # Find a neighbour of pos that is in the edge set, but not already walked
        # For the first corner there should be exactly two, then exactly one
        # Just pick the first one (arbitrarily choosing the direction from first corner)

        neighbours = g.nodes[pos].neighbours
        
        #Step to next node
        pos = list(neighbours.intersection(edges).difference(edge_visited))[0]
        top_edge.append(pos)
        edge_visited.add(pos)

        if pos in corners:
            break

    assert(len(top_edge) == grid_size)

    for i, id in enumerate(top_edge):
        grid[i,0] = id

    # Walk the built grid row by row, checking which yet unvisited nodes are neighbours
    # filling in the row below
    seen = set(top_edge)
    for y in range(grid_size-1):
        for x in range(grid_size):
            pos = grid[x,y]
            assert(pos is not None)

            morenodes = g.nodes[pos].neighbours.difference(seen)
            below, = morenodes #Clever unpacking list, requires len(morenodes) to be 1
            grid[x,y+1] = below
            seen.add(below)

    
    for id in list(markers.keys()) + [target]:
        print(f"{id}: {grid.findValue(id)}")

    gg: Grid[int] = grid.toGrid(-1)

    def pos_add(a: tuple[int,int], b: tuple[int,int]) -> tuple[int,int]:
        x0,y0=a
        x1,y1=b
        return(x0+x1,y0+y1)

    def pos_sub(a: tuple[int,int], b: tuple[int,int]) -> tuple[int,int]:
        x0,y0=a
        x1,y1=b
        return(x0-x1,y0-y1)

    #print(gg.toString("", lambda x: f"{x:5d}"))
    refid, refpos = next(iter(markers.items()))
    
    for mirror in [gg, gg.flipX()]:
        for rotation in [mirror, mirror.rotateCW(), mirror.rotate180(), mirror.rotateCCW()]:
            p1, = rotation.findvalue(refid)

            offset = pos_sub(p1,refpos)

            for val, pos in markers.items():
                newpos = pos_add(pos, offset)
                if not rotation.inbounds(newpos) or rotation[newpos] != val:
                    break
            else:
                tpos, = rotation.findvalue(target)
                tpos = pos_sub(tpos,offset)
                print(tpos)

    return ""



if __name__ == "__main__":
    run(part1,part2) # Add part2 here when it's time for it
