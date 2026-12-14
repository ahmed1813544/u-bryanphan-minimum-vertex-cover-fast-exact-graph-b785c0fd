[![Bounty](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![Rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/ahmed1813544/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![Reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/ahmed1813544/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

# Minimum Vertex Cover: Fast Exact Graph Kernel

Entry for the [make.fun bounty](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd).

`main.py` (Python 3.13, standard library only) reads a batch of undirected
graphs from `/input/<id>.in` and writes the exact minimum vertex cover size
of each graph, one integer per line, to `/output/<id>.out`.

## How it works

Minimum vertex cover = vertices − maximum independent set. Each graph is
split into connected components, and each component is solved exactly:

1. **Safe reductions** shrink the core first: an isolated vertex always
   joins a maximum independent set, and a leaf's neighbour can always be
   swapped out for the leaf, so the leaf joins the set and both leave.
2. The remaining core's maximum independent set is found as a **maximum
   clique of the complement graph**, using the classic Tomita
   branch-and-bound: vertices are greedily coloured, the colour number
   bounds the clique reachable from each vertex, and the search branches
   on the highest-coloured vertex first.

On this machine the public practice test (38 random regular graphs of 40
vertices) runs in ~0.08 s wall, and 64-graph batches of the hidden-test
styles (random regular, sparse, medium-density, dense, planted-cover) all
run in ~0.06–0.10 s wall — well inside the 1.9 s cap.
