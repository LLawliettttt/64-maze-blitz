"""64-Maze Blitz: fastest Python solver.

Reads one batch file from the input directory and writes one answer
per maze (shortest S -> E path length, or -1) to the output directory.

I/O contract (see RULES.txt):
  * input : <input-dir>/<id>.in   (the only *.in file in that directory)
  * output: <output-dir>/<id>.out (same <id>, one line per maze, in order)
  * input dirs default to /input and /output; the MAZE_INPUT_DIR and
    MAZE_OUTPUT_DIR environment variables override them (for local runs).
  * stdin is never read and nothing is printed to stdout.
  * the run is deterministic: two runs write byte-identical output.

Algorithm: bidirectional breadth-first search, level by level in
lockstep from S and E, over a flat 1-D grid padded with walls, plus a
Manhattan fast path for mazes without any wall at all.

Stdlib only. Python 3.13.
"""

import os

INF = 1 << 30


def solve_maze(rows, r, c):
    """Shortest S -> E path length in one maze, or -1 if unreachable.

    rows: list of bytes, each exactly c characters long ('.', '#', 'S', 'E').
    """
    w = c + 2
    n = w * (r + 2)
    grid = bytearray(b"#" * n)
    start = end = -1
    has_wall = False
    for k in range(r):
        row = rows[k]
        base = (k + 1) * w + 1
        grid[base:base + c] = row
        j = row.find(83)  # 'S'
        if j >= 0:
            start = base + j
        j = row.find(69)  # 'E'
        if j >= 0:
            end = base + j
        if not has_wall and 35 in row:  # '#'
            has_wall = True

    if not has_wall:
        # No wall anywhere: the Manhattan distance is the answer.
        return abs(start // w - end // w) + abs(start % w - end % w)

    dist_s = [-1] * n
    dist_e = [-1] * n
    dist_s[start] = 0
    dist_e[end] = 0
    qs = [start]
    qe = [end]
    hs = he = 0
    la = lb = 0
    best = INF

    def expand(q, h, own, other, du):
        """Expand one BFS level: the nodes q[h:] sit at depth du - 1,
        the nodes found here sit at depth du.

        A neighbour already visited by the other side yields a meeting
        candidate du + other[neighbour]; a neighbour visited by neither
        side is queued. Returns (new head, smallest candidate seen)."""
        end = len(q)
        cand = INF
        append = q.append
        g = grid
        ww = w
        while h < end:
            u = q[h]
            h += 1
            v = u - ww
            if g[v] != 35 and own[v] < 0:
                d = other[v]
                if d < 0:
                    own[v] = du
                    append(v)
                elif du + d < cand:
                    cand = du + d
            v = u + ww
            if g[v] != 35 and own[v] < 0:
                d = other[v]
                if d < 0:
                    own[v] = du
                    append(v)
                elif du + d < cand:
                    cand = du + d
            v = u - 1
            if g[v] != 35 and own[v] < 0:
                d = other[v]
                if d < 0:
                    own[v] = du
                    append(v)
                elif du + d < cand:
                    cand = du + d
            v = u + 1
            if g[v] != 35 and own[v] < 0:
                d = other[v]
                if d < 0:
                    own[v] = du
                    append(v)
                elif du + d < cand:
                    cand = du + d
        return h, cand

    # Lockstep: one level from S, then one level from E, until the two
    # frontier depths already reach the best meeting found (no later
    # meeting can beat it), or one side runs out of frontier (that side
    # has then visited everything it can reach, so the best meeting so
    # far is final, or there is none and E is unreachable).
    while hs < len(qs) and he < len(qe):
        la += 1
        hs, cand = expand(qs, hs, dist_s, dist_e, la)
        if cand < best:
            best = cand
        if la + lb >= best:
            break
        if hs >= len(qs):
            break
        lb += 1
        he, cand = expand(qe, he, dist_e, dist_s, lb)
        if cand < best:
            best = cand
        if la + lb >= best:
            break

    return -1 if best == INF else best


def main():
    in_dir = os.environ.get("MAZE_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAZE_OUTPUT_DIR") or "/output"
    in_name = None
    for name in sorted(os.listdir(in_dir)):
        if name.endswith(".in"):
            in_name = name
            break
    if in_name is None:
        raise SystemExit("no .in file in input directory")
    with open(os.path.join(in_dir, in_name), "rb") as f:
        data = f.read().split()
    t = int(data[0])
    pos = 1
    answers = []
    for _ in range(t):
        r = int(data[pos])
        c = int(data[pos + 1])
        pos += 2
        rows = data[pos:pos + r]
        pos += r
        answers.append(str(solve_maze(rows, r, c)))
    os.makedirs(out_dir, exist_ok=True)
    out_name = in_name[:-3] + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as f:
        f.write(("\n".join(answers) + "\n").encode("ascii"))


if __name__ == "__main__":
    main()
