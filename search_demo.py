import heapq
from itertools import count

SIZE, START, GOAL = 20, (10, 2), (10, 17)
WALL = ({(r, 12) for r in range(4, 17)} | {(4, c) for c in range(6, 13)}
        | {(16, c) for c in range(6, 13)})


def search(priority):
    tie = count()
    frontier = [(0, next(tie), START, 0)]
    best, closed = {START: 0}, set()
    while frontier:
        _, _, node, cost = heapq.heappop(frontier)
        if node in closed:
            continue
        closed.add(node)
        if node == GOAL:
            return cost, len(closed)
        for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            new = (node[0] + dr, node[1] + dc)
            if not all(0 <= x < SIZE for x in new) or new in WALL or new in closed:
                continue
            if priority is not depth_first and cost + 1 >= best.get(new, 10**9):
                continue
            best[new] = cost + 1
            h = abs(new[0] - GOAL[0]) + abs(new[1] - GOAL[1])  # Manhattan distance
            heapq.heappush(frontier, (priority(cost + 1, h), next(tie), new, cost + 1))


def breadth_first(g, h): return g
def depth_first(g, h): return -g
def greedy(g, h): return h
def a_star(g, h): return g + h


if __name__ == "__main__":
    for strategy in (breadth_first, depth_first, greedy, a_star):
        length, expanded = search(strategy)
        print(f"{strategy.__name__:14} path {length:3}  expanded {expanded:3}")
