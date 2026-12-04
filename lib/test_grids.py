# Tests for Grid and SparseGrid. Run with "pytest lib" from the top folder.
# This also runs the usage examples in the docstrings, so they stay correct.

import doctest

import pytest

import grid
import sparsegrid
from grid import Grid
from sparsegrid import SparseGrid


@pytest.mark.parametrize("module", [grid, sparsegrid])
def test_docstring_examples(module):
    result = doctest.testmod(module)
    assert result.attempted > 0
    assert result.failed == 0


# --- Grid ---

# Not square, so mixed up x and y don't go unnoticed
@pytest.fixture
def g() -> Grid[str]:
    return Grid(["abc",
                 "def"])

def test_rotate_and_flip(g):
    assert str(g.rotateCW()) == "da\neb\nfc"
    assert str(g.rotateCCW()) == "cf\nbe\nad"
    assert str(g.rotate180()) == "fed\ncba"
    assert str(g.transpose()) == "ad\nbe\ncf"
    assert str(g.flipX()) == "cba\nfed"
    assert str(g.flipY()) == "def\nabc"

def test_append(g):
    assert str(g.appendX(g.flipX())) == "abccba\ndeffed"
    assert str(g.appendY(g.flipY())) == "abc\ndef\ndef\nabc"

def test_copy_is_independent(g):
    other = g.copy()
    assert other == g and hash(other) == hash(g)
    other[0,0] = "X"
    assert g[0,0] == "a"
    assert other != g

# Python would happily take -1 as "the last one"
@pytest.mark.parametrize("pos", [(-1,0), (0,-1), (3,0), (0,2)])
def test_outside(g, pos):
    assert not g.inbounds(pos)
    assert not g.inbounds(*pos)
    with pytest.raises(AssertionError):
        g[pos]
    with pytest.raises(AssertionError):
        g[pos] = "X"

def test_neighbours_stop_at_edges(g):
    assert set(g.neighbours(0,0)) == {(1,0,"b"), (0,1,"d")}
    assert set(g.neighbours(2,1)) == {(1,1,"e"), (2,0,"c")}
    assert set(g.neighboursDiag(0,0)) == {(1,0,"b"), (0,1,"d"), (1,1,"e")}
    assert len(list(g.neighboursDiag(1,1))) == 5

def test_neighbours_takes_tuple_or_x_y(g):
    assert list(g.neighbours((1,0))) == list(g.neighbours(1,0))
    assert list(g.neighboursDiag((1,0))) == list(g.neighboursDiag(1,0))

def test_compare_with_something_else(g):
    assert g != g.transpose()
    assert g != "abc"
    assert g != None

def test_uneven_rows():
    with pytest.raises(AssertionError):
        Grid(["abc", "de"])

def test_empty():
    empty = Grid([])
    assert (empty.size_x, empty.size_y) == (0, 0)
    assert list(empty) == []
    assert empty.rotateCW() == empty


# --- SparseGrid ---

@pytest.fixture
def s() -> SparseGrid[str]:
    return SparseGrid([((-5,2),"a"), ((-4,2),"b"), ((10,-3),"c")])

def test_sparse_missing_is_none(s):
    assert s[0,0] is None
    # Just looking must not add it
    assert (0,0) not in s
    assert len(s) == 3

def test_sparse_boundingbox(s):
    assert s.boundingbox() == (-5, 10, -3, 2)

def test_sparse_offset(s):
    moved = s.offset(5, -2)
    assert dict(moved) == {(0,0): "a", (1,0): "b", (15,-5): "c"}
    assert s[-5,2] == "a"

def test_sparse_map_and_filter(s):
    assert dict(s.map(str.upper)) == {(-5,2): "A", (-4,2): "B", (10,-3): "C"}
    assert dict(s.mapPos(lambda pos: (pos[1], pos[0]))) == {(2,-5): "a", (2,-4): "b", (-3,10): "c"}
    assert dict(s.filter(lambda val: val != "b")) == {(-5,2): "a", (10,-3): "c"}
    assert dict(s.filterPos(lambda pos: pos[0] < 0)) == {(-5,2): "a", (-4,2): "b"}

def test_sparse_neighbours_only_existing(s):
    assert list(s.neighbours((-5,2))) == [((-4,2),"b")]
    assert list(s.neighbours((10,-3))) == []
    assert list(s.neighboursDiag((-5,1))) == [((-5,2),"a"), ((-4,2),"b")]

# If b is a neighbour of a, then a must be a neighbour of b
@pytest.mark.parametrize("func, count", [(SparseGrid.neighbourPos, 4),
                                         (SparseGrid.neighboursDiagPos, 8),
                                         (SparseGrid.neighboursHexPos, 6)])
def test_sparse_neighbour_positions(func, count):
    around = set(func((0,0)))
    assert len(around) == count
    assert (0,0) not in around
    assert around == {(-x,-y) for x,y in around}
