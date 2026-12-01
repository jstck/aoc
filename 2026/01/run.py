#!/usr/bin/env python3



from functools import reduce
import sys


items: list[int] = []

for line in sys.stdin.readlines():
    line = line.strip()
    if not line:
        continue

    items.append(int(line))


d: dict[int,int] = {}

for x in items:
    d[x] = d.get(x, 0) + 1

#Items of the three with highest counts
top3 = [x[0] for x in sorted(d.items(), key=lambda x: x[1], reverse=True)[:3]]

p1 = reduce(lambda x,y: x*y, top3)

print("Part 1:", p1)

#Items of the three with lowest counts
bottom3 = [x[0] for x in sorted(d.items(), key=lambda x: x[1], reverse=False)[:3]]
p2 = reduce(lambda x,y: x*y, bottom3)

print("Part 2:", p2)