"""Minimum vertex cover solver.

Reads a batch of undirected graphs from the single file in the input
directory and writes the exact minimum vertex cover size of each graph,
one integer per line, to the output directory.

Run as: python3 -P -s main.py
Input:  MAKEFUN_INPUT_DIR/<id>.in  (default /input/<id>.in)
Output: MAKEFUN_OUTPUT_DIR/<id>.out (default /output/<id>.out)

Method: minimum vertex cover = vertices - maximum independent set.
Each graph is split into connected components.  In each component,
safe reductions shrink the core first (an isolated vertex is always in
a maximum independent set; a leaf's neighbour can always be swapped
out for the leaf, so the leaf joins the set and both leave).  The
remaining core's maximum independent set is found as a maximum clique
of the complement graph, with the classic Tomita branch-and-bound:
vertices are greedily coloured, the colour number bounds the clique
reachable from each vertex, and the search branches on the
highest-coloured vertex first.
"""

import os
import sys

sys.setrecursionlimit(10000)


def _reduce_core(a, mask):
    """Apply safe independent-set reductions to mask.

    Returns (remaining mask, number of vertices forced into the
    independent set).  a is the adjacency (bitmasks) of the graph.
    """
    forced = 0
    while True:
        changed = False
        m = mask
        while m:
            b = m & -m
            m ^= b
            v = b.bit_length() - 1
            d = a[v] & mask
            if d == 0:
                # Isolated: always in a maximum independent set.
                mask ^= b
                forced += 1
                changed = True
            elif d & (d - 1) == 0:
                # Leaf: take the leaf, drop it and its neighbour.
                u = d.bit_length() - 1
                mask &= ~(1 << u)
                mask ^= b
                forced += 1
                changed = True
                break
        if not changed:
            break
    return mask, forced


def _greedy_clique(h, mask):
    """Size of a greedy clique of the graph with adjacency h."""
    size = 0
    m = mask
    while m:
        v = -1
        vd = -1
        mm = m
        while mm:
            b = mm & -mm
            mm ^= b
            i = b.bit_length() - 1
            d = (h[i] & m).bit_count()
            if d > vd:
                vd = d
                v = i
        size += 1
        m &= h[v]
    return size


def _max_clique(h, mask):
    """Exact maximum clique size of the graph with adjacency h,
    over the vertices in mask (Tomita MCS branch and bound)."""
    best = _greedy_clique(h, mask)

    def color_sort(p):
        order = []
        colors = []
        color = 0
        rest = p
        while rest:
            color += 1
            q = rest
            while q:
                b = q & -q
                q ^= b
                v = b.bit_length() - 1
                order.append(v)
                colors.append(color)
                rest ^= b
                q &= ~h[v]
        return order, colors

    def expand(size, p):
        nonlocal best
        order, colors = color_sort(p)
        pmask = p
        for i in range(len(order) - 1, -1, -1):
            if size + colors[i] <= best:
                return
            v = order[i]
            pmask &= ~(1 << v)
            newp = h[v] & pmask
            if newp:
                expand(size + 1, newp)
            elif size + 1 > best:
                best = size + 1

    expand(0, mask)
    return best


def _mvc_component(a, k):
    """Exact minimum vertex cover size of one connected component.

    a: adjacency bitmasks over local vertices 0..k-1.
    """
    if k == 0:
        return 0
    full = (1 << k) - 1
    if not any(a):
        return 0
    # A clique needs every vertex but one.
    edges = 0
    for x in a:
        edges += x.bit_count()
    if edges == k * (k - 1):
        return k - 1
    core, forced = _reduce_core(a, full)
    if core == 0:
        return k - forced
    # Complement adjacency within the remaining core.
    h = [0] * k
    c = core
    while c:
        b = c & -c
        c ^= b
        v = b.bit_length() - 1
        h[v] = core & ~(1 << v) & ~a[v]
    alpha = forced + _max_clique(h, core)
    return k - alpha


def _mvc(n, edges):
    """Exact minimum vertex cover size of one graph."""
    adj = [0] * n
    for u, v in edges:
        if not (adj[u] >> v) & 1:
            adj[u] |= 1 << v
            adj[v] |= 1 << u
    total = 0
    full = (1 << n) - 1
    seen = 0
    while seen != full:
        rest = full ^ seen
        v = (rest & -rest).bit_length() - 1
        # BFS the connected component of v.
        comp = 0
        frontier = 1 << v
        while frontier:
            comp |= frontier
            nxt = 0
            f = frontier
            while f:
                b = f & -f
                f ^= b
                nxt |= adj[b.bit_length() - 1]
            frontier = nxt & ~comp
        seen |= comp
        # Remap the component to local indices 0..k-1.
        verts = []
        c = comp
        while c:
            b = c & -c
            c ^= b
            verts.append(b.bit_length() - 1)
        k = len(verts)
        if k == 1:
            continue
        pos = {v: i for i, v in enumerate(verts)}
        a = [0] * k
        for i, v in enumerate(verts):
            nb = adj[v] & comp
            m = 0
            while nb:
                b = nb & -nb
                nb ^= b
                m |= 1 << pos[b.bit_length() - 1]
            a[i] = m
        total += _mvc_component(a, k)
    return total


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = [nm for nm in os.listdir(in_dir) if nm.endswith(".in")]
    if not names:
        names = os.listdir(in_dir)
    in_name = sorted(names)[0]
    in_path = os.path.join(in_dir, in_name)
    with open(in_path, "rb") as fh:
        nums = list(map(int, fh.read().split()))
    idx = 0
    t = nums[idx]
    idx += 1
    answers = []
    for _ in range(t):
        n = nums[idx]
        m = nums[idx + 1]
        idx += 2
        edges = []
        for _ in range(m):
            edges.append((nums[idx], nums[idx + 1]))
            idx += 2
        answers.append(_mvc(n, edges))
    out_name = in_name[:-3] + ".out" if in_name.endswith(".in") else in_name + ".out"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write("\n".join(str(x) for x in answers))
        fh.write("\n")


if __name__ == "__main__":
    main()
