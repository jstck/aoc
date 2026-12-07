from __future__ import annotations

from typing import TypeVar, Generic, Iterable, Optional
from collections.abc import Iterator
from lib.grid import Grid


T = TypeVar("T")

class SparseGrid(Generic[T]):
    """
    Grid that only stores the positions that have something in them. Good when the grid is huge
    and mostly empty, has negative coordinates, or grows as you go.

    >>> s = SparseGrid([((0,0), "S"), ((1,0), "#"), ((-1000,5), "E")])
    >>> s[0,1] = "."
    >>> len(s)
    4

    Anything not in there is None, and looking at it doesn't add it:

    >>> s[-1000,5]
    'E'
    >>> print(s[7,7])
    None
    >>> (7,7) in s
    False

    From a map, skipping the empty parts:

    >>> lines = ["#..",
    ...          "..#"]
    >>> trees = SparseGrid(((x,y), c) for y,line in enumerate(lines)
    ...                               for x,c in enumerate(line) if c != ".")
    >>> list(trees.keys())
    [(0, 0), (2, 1)]

    Looping gives both position and value (unlike Grid, which only gives the position):

    >>> [pos for pos,value in s if value in "SE"]
    [(0, 0), (-1000, 5)]

    neighbours gives the ones that exist, as (pos,value). neighbourPos gives all positions
    around, for when you want to add new ones:

    >>> list(s.neighbours((0,0)))
    [((1, 0), '#'), ((0, 1), '.')]
    >>> [pos for pos in s.neighbourPos((0,0)) if pos not in s]
    [(-1, 0), (0, -1)]

    The area in use, as (xmin, xmax, ymin, ymax):

    >>> s.boundingbox()
    (-1000, 1, 0, 5)
    """

    data: dict[tuple[int,int],T]

    def __init__(self, data: Iterable[tuple[tuple[int,int],T]]):
        self.data = {}
        for pos,val in data:
            self.data[pos] = val

    def __setitem__(self, pos: tuple[int,int], val: T):
        self.data[pos] = val

    def __getitem__(self, pos: tuple[int,int]) -> Optional[T]:
        return self.data.get(pos)

    def __iter__(self) -> Iterator[tuple[tuple[int,int],T]]:
        return iter(self.data.items())
    
    def __len__(self) -> int:
        return len(self.data)
    
    def __contains__(self, pos: tuple[int,int]) -> bool:
        return pos in self.data

    def keys(self) -> Iterator[tuple[int,int]]:
        return iter(self.data.keys())
    
    def values(self) -> Iterator[T]:
        return iter(self.data.values())

    def boundingbox(self) -> tuple[int,int,int,int]:
        first = True
        xmin = xmax = ymin = ymax = 0

        for pos, _ in self.data.items():
            if first:
                xmin = xmax = pos[0]
                ymin = ymax = pos[1]
                first = False
                continue

            x,y = pos
            xmin = min(xmin,x)
            xmax = max(xmax,x)
            ymin = min(ymin,y)
            ymax = max(ymax,y)

        return (xmin, xmax, ymin, ymax)

    # Return the first position that matches a value
    def findValue(self, value: T) -> Optional[tuple[int,int]]:
        for pos,val in self.data.items():
            if value==val:
                return pos
    
        return None

    # Return all positions that match a value
    def findValues(self, value: T) -> Iterable[tuple[int,int]]:
        for pos,val in self.data.items():
            if value==val:
                yield pos    
    
    #Filter on value
    def filter(self, func) -> SparseGrid[T]:
        return SparseGrid([(pos, val) for pos,val in self.data.items() if func(val)])
    
    #Filter on position
    def filterPos(self, func) -> SparseGrid[T]:
        return SparseGrid([(pos, val) for pos,val in self.data.items() if func(pos)])
    
    #Map on values
    def map(self, func) -> SparseGrid[T]:
        return SparseGrid([(pos, func(val)) for pos,val in self.data.items()])
    
    #Map on positions
    def mapPos(self, func) -> SparseGrid[T]:
        return SparseGrid([(func(pos), val) for pos,val in self.data.items()])
    
    def offset(self, dx: int, dy: int) -> SparseGrid[T]:
        return self.mapPos(lambda pos: (pos[0]+dx, pos[1]+dy))

    #Return all possible moves from a certain position    
    @classmethod
    def neighbourPos(cls, pos: tuple[int,int]) -> Iterator[tuple[int,int]]:
        for dx, dy in ((-1,0), (1,0), (0,-1), (0,1)):
            yield (pos[0]+dx,pos[1]+dy)

    @classmethod
    def neighboursDiagPos(cls, pos: tuple[int,int]) -> Iterator[tuple[int,int]]:
        for dx in (-1,0,1):
            for dy in (-1,0,1):
                if dx==0 and dy==0: continue
                yield (pos[0]+dx,pos[1]+dy)

    @classmethod
    def neighboursHexPos(cls, pos: tuple[int,int]) -> Iterator[tuple[int,int]]:
        for dx,dy in ( (-1,0), (-1,1), (0,-1), (0,1), (1,-1), (1, 0)):    
            yield (pos[0]+dx,pos[1]+dy)
    
    #Return all neighbours from a certain position that exist in grid
    def neighbours(self, pos: tuple[int,int]) -> Iterator[tuple[tuple[int,int],T]]:
        for pos2 in self.neighbourPos(pos):
            if pos2 in self.data: yield (pos2,self.data[pos2])

    def neighboursDiag(self, pos: tuple[int,int]) -> Iterator[tuple[tuple[int,int],T]]:
        for pos2 in self.neighboursDiagPos(pos):
            if pos2 in self.data: yield (pos2,self.data[pos2])

    def neighboursHex(self, pos: tuple[int,int]) -> Iterator[tuple[tuple[int,int],T]]:
        for pos2 in self.neighboursHexPos(pos):
            if pos2 in self.data: yield (pos2,self.data[pos2])

    def toGrid(self, default: T) -> Grid[T]:
        #Make a bounding box grid data structure

        (x0,x1,y0,y1) = self.boundingbox()

        size_x = x1-x0+1
        size_y = y1-y0+1

        gridData = [[default for _ in range(size_x)] for _ in range(size_y)]

        for (x,y), val in self.data.items():
            gridData[y][x] = val

        return Grid(gridData)