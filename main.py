#!/usr/bin/env python3
"""64-Maze Blitz: fastest Python solver for a batch of grid mazes.

Usage (grader):  python3 main.py
  reads  /input/<id>.in   (exactly one *.in file in that directory)
  writes /output/<id>.out (one line per maze, in input order)

Local testing:
  MAZE_INPUT_DIR=/path/to/in MAZE_OUTPUT_DIR=/path/to/out python3 main.py

Method
------
* Input is read once as bytes and split on whitespace (C speed).
* Each maze is copied into a flat bytearray padded with a one-cell wall
  border, so neighbour lookups never need bounds checks and a step
  left from column 0 can never wrap to the previous row.
* Bidirectional breadth-first search from S and E at the same time,
  one level per side in lockstep, on flat integer indices with two
  flat distance lists (no tuples, dicts or sets in the hot loop; the
  queues are plain lists with a head index, which beats deque here).
  A side never enqueues a cell the other side already reached: the
  meeting is recorded as a candidate instead, which also prunes the
  search. The search keeps the best meeting length found and stops
  as soon as the completed levels on both sides sum to that best
  length: any undiscovered path would have to be shorter than the
  best one, and the first touch between the two expanding balls
  along a shortest path is guaranteed to happen by then, so the
  value returned is the true shortest path (or -1 when a side runs
  out of cells, i.e. E is unreachable).
* A maze with no walls at all is answered directly by Manhattan
  distance (walls counted with bytes.count, C speed).

Determinism: no randomness, no time, no dict/set iteration, no
stdout output; the same input always produces byte-identical output.
"""

import os


def _shortest(grid, width, size, start, end):
    """Shortest 4-directional path length from start to end, or -1.

    grid is a wall-padded flat bytearray ('#' == 35); start/end are
    flat indices into it.
    """
    dist_a = [-1] * size
    dist_b = [-1] * size
    dist_a[start] = 0
    dist_b[end] = 0
    qa = [start]
    qb = [end]
    qa_append = qa.append
    qb_append = qb.append
    ha = hb = 0
    best = -1  # -1 means no meeting found yet
    la = lb = 0  # levels completed by the S side / E side
    w = width
    g = grid
    while True:
        # --- expand one level from the S side (level la) ---
        end_a = len(qa)
        if ha == end_a:
            return best
        du = la + 1
        while ha < end_a:
            u = qa[ha]
            ha += 1
            v = u - w
            if g[v] != 35:
                if dist_b[v] >= 0:
                    c = du + dist_b[v]
                    if best < 0 or c < best:
                        best = c
                elif dist_a[v] < 0:
                    dist_a[v] = du
                    qa_append(v)
            v = u + w
            if g[v] != 35:
                if dist_b[v] >= 0:
                    c = du + dist_b[v]
                    if best < 0 or c < best:
                        best = c
                elif dist_a[v] < 0:
                    dist_a[v] = du
                    qa_append(v)
            v = u - 1
            if g[v] != 35:
                if dist_b[v] >= 0:
                    c = du + dist_b[v]
                    if best < 0 or c < best:
                        best = c
                elif dist_a[v] < 0:
                    dist_a[v] = du
                    qa_append(v)
            v = u + 1
            if g[v] != 35:
                if dist_b[v] >= 0:
                    c = du + dist_b[v]
                    if best < 0 or c < best:
                        best = c
                elif dist_a[v] < 0:
                    dist_a[v] = du
                    qa_append(v)
        la += 1
        if best >= 0 and la + lb >= best:
            return best
        # --- expand one level from the E side (level lb) ---
        end_b = len(qb)
        if hb == end_b:
            return best
        du = lb + 1
        while hb < end_b:
            u = qb[hb]
            hb += 1
            v = u - w
            if g[v] != 35:
                if dist_a[v] >= 0:
                    c = du + dist_a[v]
                    if best < 0 or c < best:
                        best = c
                elif dist_b[v] < 0:
                    dist_b[v] = du
                    qb_append(v)
            v = u + w
            if g[v] != 35:
                if dist_a[v] >= 0:
                    c = du + dist_a[v]
                    if best < 0 or c < best:
                        best = c
                elif dist_b[v] < 0:
                    dist_b[v] = du
                    qb_append(v)
            v = u - 1
            if g[v] != 35:
                if dist_a[v] >= 0:
                    c = du + dist_a[v]
                    if best < 0 or c < best:
                        best = c
                elif dist_b[v] < 0:
                    dist_b[v] = du
                    qb_append(v)
            v = u + 1
            if g[v] != 35:
                if dist_a[v] >= 0:
                    c = du + dist_a[v]
                    if best < 0 or c < best:
                        best = c
                elif dist_b[v] < 0:
                    dist_b[v] = du
                    qb_append(v)
        lb += 1
        if best >= 0 and la + lb >= best:
            return best


def main():
    in_dir = os.environ.get("MAZE_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAZE_OUTPUT_DIR", "/output")
    names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        tokens = f.read().split()
    total = int(tokens[0])
    i = 1
    out = []
    for _ in range(total):
        r = int(tokens[i])
        c = int(tokens[i + 1])
        i += 2
        rows = tokens[i:i + r]
        i += r
        w = c + 2
        size = (r + 2) * w
        grid = bytearray(b"#" * size)
        walls = 0
        start = end = -1
        sr = sc = er = ec = 0
        for rr in range(r):
            row = rows[rr]
            walls += row.count(35)  # ord('#')
            j = row.find(83)  # ord('S')
            if j >= 0:
                start = (rr + 1) * w + 1 + j
                sr = rr
                sc = j
            j = row.find(69)  # ord('E')
            if j >= 0:
                end = (rr + 1) * w + 1 + j
                er = rr
                ec = j
            if len(row) != c:
                row = row[:c].ljust(c, b"#")
            base = (rr + 1) * w + 1
            grid[base:base + c] = row
        if walls == 0:
            # Fully open grid: shortest path is the Manhattan distance.
            out.append(str(abs(sr - er) + abs(sc - ec)))
        else:
            out.append(str(_shortest(grid, w, size, start, end)))
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, name[:-3] + ".out")
    with open(out_path, "wb") as f:
        f.write(("\n".join(out) + "\n").encode("ascii"))


if __name__ == "__main__":
    main()
