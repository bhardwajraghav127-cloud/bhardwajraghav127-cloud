"""Route a single trace through a grid with four-way, unit-cost moves."""

from collections import deque

BOARD = (
    ".....#......#....",
    ".##..#..##..#.##.",
    "...#...#..#.....E",
    ".#.#.###..#.####.",
    ".#.#.....##..#...",
    ".#.#####....##.#.",
    "S#......#.#....#.",
    "....#.....###....",
)


def shortest_path(board):
    """Return a shortest list of (column, row) points, or [] if unreachable."""
    if not board or not board[0] or any(len(row) != len(board[0]) for row in board):
        raise ValueError("Expected a rectangular board")
    cells = {(x, y): c for y, row in enumerate(board) for x, c in enumerate(row)}
    if set(cells.values()) - set(".#SE"):
        raise ValueError("Unexpected cell type")
    (start,) = [pos for pos, c in cells.items() if c == "S"]
    (end,) = [pos for pos, c in cells.items() if c == "E"]
    parents = {start: None}
    queue = deque([start])
    while queue:
        x, y = pos = queue.popleft()
        if pos == end:
            route = []
            while pos is not None:
                route.append(pos)
                pos = parents[pos]
            return route[::-1]
        for neighbour in ((x + 1, y), (x, y - 1), (x, y + 1), (x - 1, y)):
            if cells.get(neighbour, "#") != "#" and neighbour not in parents:
                parents[neighbour] = pos
                queue.append(neighbour)
    return []


if __name__ == "__main__":
    path = shortest_path(BOARD)
    for y, row in enumerate(BOARD):
        print("".join("*" if (x, y) in path[1:-1] else c for x, c in enumerate(row)))
    print(f"{len(path) - 1} moves" if path else "No route")
