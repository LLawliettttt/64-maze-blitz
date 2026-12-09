# 64-Maze Blitz: Fastest Python Solver

Shortest-path solver for batches of up to 64 mazes. Reads
`/input/<id>.in`, writes one answer per maze to `/output/<id>.out`
(the shortest number of 4-directional steps from `S` to `E`, or `-1`).
For local runs, `MAZE_INPUT_DIR` / `MAZE_OUTPUT_DIR` override the
directories. Stdlib only, Python 3.13, no stdin/stdout use.

## Algorithm

**Bidirectional BFS, level by level in lockstep.** Two searches grow
at once — one from `S`, one from `E` — one level each per round.
When a search steps onto a cell the other side already visited, the
two distances add up to a candidate answer; the smallest candidate
seen is the best so far. The search stops as soon as the two current
frontier depths already reach that best (`la + lb >= best`), because
no later meeting can beat it. It also stops as soon as either side
runs out of frontier: that side has then visited everything it can
reach, so the best meeting so far is final (or there is none and `E`
is unreachable). This keeps unreachable "pocket" mazes cheap — the
small side exhausts in a few levels instead of sweeping the open area.

**Flat padded grid.** Each maze is laid out as one 1-D array with a
ring of `#` around it, so a step outside the grid hits a wall
automatically and no bounds check is needed. Distances live in two
`list[int]` arrays (one per side); queues are plain lists with a head
index, and the four neighbours are written out explicitly (up, down,
left, right) instead of looping over offsets.

**Manhattan fast path.** A maze with no `#` at all is answered
directly with `|r1 - r2| + |c1 - c2|`, no BFS.

**Parsing.** The whole file is read at once and split on whitespace
(rows contain no spaces, so each row is one token); `S`/`E` are found
with C-speed `bytes.find`. No dicts, sets, or per-cell tuples sit on
the hot path.
