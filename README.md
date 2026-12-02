# Algorithm Analyzer: Analysis of Algorithms Course Project
 
A desktop application with two sections that run algorithms step by step, animate them, and report their complexity.
 
- **Sorting section:** the user enters a list or lets the system generate one (completely unsorted, reversed, or nearly sorted). The user picks an algorithm, and the system animates it, shows time and space complexity, the measured runtime, operation counters, and the problem class (P or NP).
- **Graph section:** the user enters the number of vertices and edges, or lets the system generate a random graph. The user picks an algorithm, and the system animates it and shows the same information.
**Rules:** no prebuilt algorithm packages (no `sorted()`, `.sort()`, `heapq`, `itertools.permutations`, NumPy, NetworkX). GUI packages are allowed. Standard-library `time` and `random` are used for timing and data generation.
 
**Deadline:** December 10, 2026. Target for everything working: December 9.
 
---
 
## Algorithms
 
| Sorting (6) | Graph (4) |
|---|---|
| Bubble, Selection, Insertion, Merge, Quick, Heap | Dijkstra (binary heap), Floyd-Warshall, Kruskal, Brute-force TSP |
 
Problem class: sorting, Dijkstra, Floyd-Warshall, and Kruskal solve problems in **P**. TSP (decision version) is **NP-complete**, and its optimization version is **NP-hard**.
 
---
 
## Project structure
 
```
algo_project/
├── main.py                  # launches the app, tabs for both sections
├── array_generator.py       # random, reversed, nearly sorted arrays + user list parsing
├── graph_generator.py       # random connected weighted graphs + V/E validation
├── timing.py                # timed runs (no animation, averaged over several runs)
├── complexity_info.py       # combines SORTING_INFO and GRAPH_INFO for the GUI
├── algorithms/
│   ├── sorting.py           # 6 sorting step generators + SORTING_INFO
│   ├── graph.py             # 4 graph step generators + GRAPH_INFO
│   └── structures.py        # MinHeap, UnionFind
└── gui/
    ├── sorting_view.py      # SortingView
    ├── graph_view.py        # GraphView
    └── widgets.py           # shared controls (play, pause, speed)
```
 
Update this tree if the repo layout changes.
 
---
 
## Team and ownership
 
| Person | Branch | Owns |
|---|---|---|
| Murtaza | `graph_algorithm` | `algorithms/graph.py`, `algorithms/structures.py`, `graph_generator.py`, `timing.py`, `gui/graph_view.py` |
| Asfand | `sorting_algorithm` | `algorithms/sorting.py`, `array_generator.py`, `gui/sorting_view.py` |
 
Shared files (`main.py`, `complexity_info.py`, `gui/widgets.py`) are edited by one person at a time. Agree on who before touching them.
 
**Rule: never edit a file owned by the other person.** If you need a change, message them.
 
Keep each section's complexity dict inside its own algorithms file (`SORTING_INFO` in `sorting.py`, `GRAPH_INFO` in `graph.py`). `complexity_info.py` only combines them at integration.
 
---
 
## Shared contract
 
### Data formats
 
- **Sorting input:** a plain Python list of ints.
- **Graph:** `{"n": V, "edges": [(u, v, weight), ...], "directed": False}`, with vertices numbered 0 to V-1.
### Counters
 
A dict passed into every algorithm and updated as it runs.
 
- Sorting: `{"comparisons": 0, "swaps": 0}` (may add `"writes"` for merge sort)
- Graph: `{"operations": 0}` plus extras as needed (`"relaxations"`, `"edges_checked"`, `"permutations"`)
### Algorithm shape
 
Every algorithm is a **generator** that works on a copy of its input, updates the counters, yields step events, and ends with `("done", result)`. Algorithms contain no GUI code and no `print` calls.
 
```python
def bubble_sort(arr, counters): ...        # yields sorting events
def kruskal(graph, counters): ...          # yields graph events
def dijkstra(graph, source, counters): ... # yields graph events
```
 
### Step events
 
| Section | Events |
|---|---|
| Sorting | `("compare", i, j)`, `("swap", i, j)`, `("overwrite", i, value)`, `("mark_sorted", i)`, `("done", sorted_list)` |
| Graph | `("visit", node)`, `("relax", u, v, new_dist)`, `("accept_edge", u, v)`, `("reject_edge", u, v)`, `("update_cell", i, j, k, value)`, `("try_tour", path)`, `("best_tour", path, cost)`, `("done", result)` |
 
If you add a new event type, add it to this table in the same commit.
 
### Complexity metadata
 
```python
"Bubble Sort": {"best": "O(n)", "avg": "O(n²)", "worst": "O(n²)",
                "space": "O(1)", "class": "P"}
```
 
### View interface
 
Each section is one class (`SortingView`, `GraphView`) that takes a parent frame, so `main.py` can place both in tabs.
 
### Timed run vs. animated run
 
Animation delays distort measurements. The animated run plays the steps slowly. The **timed run** executes the same algorithm at full speed with no drawing, repeated several times and averaged. The timed result is the runtime we report.
 
---
 
## Phase 1: Algorithms (Dec 2 - Dec 5)
 
**Goal:** all ten algorithms work as step generators with counters, tested in the console. No GUI yet.
 
### Murtaza (graph)
 
| Day | Tasks | Done when |
|---|---|---|
| Dec 3 | `structures.py` (MinHeap, UnionFind), `graph_generator.py`, `timing.py` | A generated graph passes a connectivity check |
| Dec 4 | Kruskal, Dijkstra | Both match hand-worked results on a small graph |
| Dec 5 | Floyd-Warshall, brute-force TSP (cap about 9 vertices), `GRAPH_INFO` | All four run from a console test script |
 
### Asfand (sorting)
 
| Day | Tasks | Done when |
|---|---|---|
| Dec 3 | `array_generator.py`, Bubble, Selection, Insertion | Each sorts all three array types correctly |
| Dec 4 | Merge, Quick (median-of-three or random pivot), Heap | Same check |
| Dec 5 | Console test script, `SORTING_INFO`, edge cases (empty list, one element, duplicates) | All six pass |
 
---
 
## Overall timeline
 
| Phase | Dates | Focus |
|---|---|---|
| 0. Contract | Dec 2 - Dec 3 | Agree on formats, push this README |
| 1. Algorithms | Dec 3 - Dec 5 | See above |
| 2. Own GUI view | Dec 5 - Dec 7 | Each builds their section's screen, animations, complexity panel |
| 3. Integration | Dec 8 | Merge both views under `main.py` |
| 4. Testing and report | Dec 9 | Edge cases, report, demo rehearsal |
| Submission | Dec 10 | Submit (safety day) |
 
### Cut line (decide now, not under pressure)
 
- Cut first: growth chart and "run all and compare" table.
- Simplify: the objective recommender becomes a plain algorithm dropdown.
- Fallbacks: Floyd-Warshall shows only the final matrix and counters. TSP animates only up to about 7 vertices, and larger inputs run timed-only with a warning.
- **Non-negotiable minimum:** all ten algorithms working, with complexity and class shown, measured runtime, and basic animation in both sections.
---
 
## Git workflow
 
```bash
git checkout graph_algorithm     # partner: sorting_algorithm
git pull origin main             # first thing each day
# ... work, commit small and often ...
git push origin graph_algorithm  # at least once a day
```
 
- Merge into `main` only at the end of a phase, and only when your tests pass.
- Commit messages: short and specific, e.g. `Add Kruskal step generator`.
- Always pull `main` before starting work.
## Sync points
 
- **Daily:** 10-minute check-in on what is done, what is blocked, and whether any event format changed.
- **Dec 5 evening:** each person runs the other's console tests and confirms the contract holds, then both branches merge into `main`.
- **Dec 8:** integration session, ideally together.
## Rules of thumb
 
- Write a quick console test for each algorithm before starting the next one.
- Algorithms only yield events. All drawing happens in the GUI layer.
- Change the contract only by messaging the other person and updating this README in the same hour.
 