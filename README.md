# Algorithm Analyzer: Analysis of Algorithms Course Project
 
A desktop application with two sections that run algorithms step by step, animate them, and report their complexity.
 
- **Sorting section:** the user enters a list or lets the system generate one (completely unsorted, reversed, or nearly sorted). The user picks an algorithm, and the system animates it, shows time and space complexity, the measured runtime, operation counters, and the problem class (P or NP).
- **Graph section:** the user enters the number of vertices and edges, or lets the system generate a random graph. The user picks an algorithm, and the system animates it and shows the same information.
 
**Rules:** no prebuilt algorithm packages (no `sorted()`, `.sort()`, `heapq`, `itertools.permutations`, NumPy, NetworkX). GUI packages are allowed. Standard-library `time` and `random` are used for timing and data generation.
 
**GUI library:** Tkinter (standard library) with `ttk` widgets and `tkinter.Canvas` for all drawing. Do not mix in other GUI toolkits, so both views can share one window.
 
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
 
Shared files have one owner each: Murtaza owns `main.py`, `gui/widgets.py`, and `complexity_info.py` (he merges `SORTING_INFO` and `GRAPH_INFO` at integration). If Asfand needs a change in one of them, he messages Murtaza.
 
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
 
## Phase 2: GUI views (Dec 7 - Dec 8)
 
**Goal:** each person builds their own section's screen, with animation, complexity panel, and measured runtime. Both views run standalone by the end of Dec 8. Integration happens on Dec 9.
 
**Prerequisite:** all ten algorithms work from the console. If one doesn't, fix it before building its animation.
 
### Timeline
 
| Day | Murtaza (graph) | Asfand (sorting) |
|---|---|---|
| Dec 7 | Write `widgets.py` (`PlaybackController`, `InfoPanel`) and push to `main`. Then `GraphView` layout, input panel, circular layout, draw the graph. | `SortingView` layout and input panel, draw static bars (no need to wait for `widgets.py`). Connect algorithms, animate bars (compare, swap, overwrite, sorted), timed run. |
| Dec 8 | Animate Kruskal and Dijkstra, then brute-force TSP and the Floyd-Warshall matrix. Validation messages and info panel hookup. Both views run standalone, branches pushed. | Algorithm dropdown for all six, merge sort and heap sort visuals, counters. Info panel hookup and validation. Objective dropdown only if time allows. Both views run standalone, branches pushed. |
 
### Shared pieces (Murtaza builds first, in `gui/widgets.py`)
 
```python
class PlaybackController:
    def __init__(self, tk_root, on_step, on_finish): ...
    def load(self, generator): ...   # start a new run
    def play(self): ...
    def pause(self): ...
    def step(self): ...              # advance one event
    def set_delay(self, ms): ...     # speed slider
    def reset(self): ...             # cancel pending after() calls
 
class InfoPanel:  # a Frame showing complexity, class, counters, time
    def show_info(self, info_dict): ...     # best/avg/worst, space, class
    def update_counters(self, counters): ...
    def show_time(self, seconds_text): ...
```
 
`PlaybackController` pulls events with `next(generator)`, calls `on_step(event)`, and schedules itself with `root.after(delay, ...)`. `reset()` must cancel any pending `after` call, otherwise old animations keep running when a new run starts.
 
**Common layout for both views:**
- Left: input controls (size or V/E, array type or Generate button, algorithm dropdown, Run, Play, Pause, Step, Reset, speed slider)
- Center: the canvas
- Right or bottom: the `InfoPanel` (complexity table, class, counters, measured time)
 
### Asfand: `SortingView` (`gui/sorting_view.py`)
 
| Priority | Feature | Done when |
|---|---|---|
| 1 | Input: manual list parsing and random generation (size, array type: random / reversed / nearly sorted) | Bad input shows a message, not a crash |
| 2 | Bars on canvas, scaled to the window | Any list from 2 to 50 draws correctly |
| 3 | Animate events: compare (yellow), swap (red), overwrite, mark_sorted (green) | Bubble sort plays end to end |
| 4 | All six algorithms in the dropdown, with pause, step, and speed | Each sorts all three array types visibly |
| 5 | Timed run, then complexity, class, counters, and time in the `InfoPanel` | Numbers match the algorithm |
| 6 (optional) | Objective dropdown that recommends an algorithm | Only if everything above is done |
 
### Murtaza: `GraphView` (`gui/graph_view.py`)
 
| Priority | Feature | Done when |
|---|---|---|
| 1 | Input: V and E with `validate_counts` messages, Generate button, source-vertex selector for Dijkstra | Invalid counts show messages |
| 2 | Circular layout with nodes, edges, and weight labels | Graphs up to about 15 vertices look clean |
| 3 | Kruskal animation: accepted edges green, rejected red, MST total in the panel | Matches hand-worked result |
| 4 | Dijkstra animation: current node highlighted, distance labels update, visited nodes recolored | Matches hand-worked example |
| 5 | Brute-force TSP: try-tour and best-tour drawing (animated up to about 8 vertices) | Best tour shown at the end |
| 6 | Floyd-Warshall matrix with highlighted k, i, j cells | Final matrix correct |
| 7 | Timed run and `InfoPanel` hookup | Numbers match the algorithm |
 
### Animation limits
 
Unlimited animation freezes the app and makes demos awkward.
 
| Section | Animated up to | Beyond that |
|---|---|---|
| Sorting | 50 elements | Timed-only mode with a message |
| Graph (Kruskal, Dijkstra) | 15 vertices | Timed-only |
| Floyd-Warshall matrix | 8 vertices | Final matrix only |
| Brute-force TSP | 8 vertices animated, 9 to 10 timed | Refuse with a warning |
 
### Integration contract (for Dec 9)
 
- Each view is a class that takes a parent frame: `SortingView(parent)` and `GraphView(parent)`
- `main.py` (Murtaza) puts both in a `ttk.Notebook` with two tabs: "Sorting" and "Graph Theory"
- `complexity_info.py` merges `SORTING_INFO` and `GRAPH_INFO`
- Each view must run standalone with an `if __name__ == "__main__":` block, so it can be tested before merging
 
### GUI rules
 
- Never use `time.sleep()` or a blocking loop in GUI code. Use `after()` only, otherwise the window freezes.
- Keep drawing code in the views, never in the algorithms.
- Animated runs and timed runs stay separate (see "Timed run vs. animated run").
 
---
 
## Overall timeline
 
| Phase | Dates | Focus |
|---|---|---|
| 0. Contract | Dec 2 - Dec 3 | Agree on formats, push this README |
| 1. Algorithms | Dec 3 - Dec 5 | See above |
| 2. Own GUI view | Dec 7 - Dec 8 | Each builds their section's screen, animations, complexity panel (see Phase 2) |
| 3. Integration | Dec 9 | Merge both views under `main.py` |
| 4. Testing and report | Dec 9 | Edge cases, report, demo rehearsal |
| Submission | Dec 10 | Submit (safety day) |
 
### Cut line (decide now, not under pressure)
 
- Cut first: growth chart and "run all and compare" table.
- Simplify: the objective recommender becomes a plain algorithm dropdown.
- Fallbacks: Floyd-Warshall shows only the final matrix and counters. TSP animates only up to about 7 vertices, and larger inputs run timed-only with a warning. Merge sort sub-array visuals can fall back to plain bars with overwrite events.
- Cut order if a view is not done by Dec 8 evening: objective recommender, then Floyd-Warshall animation, then TSP animation, then merge sort visuals.
- **Non-negotiable minimum:** all ten algorithms working, with complexity and class shown, measured runtime, and basic animation in both sections.
 
---
 
## Git workflow
 
```bash
git checkout graph_algorithm     # Asfand: sorting_algorithm
git pull origin main             # first thing each day
# ... work, commit small and often ...
git push origin graph_algorithm  # at least once a day
```
 
- Merge into `main` only at the end of a phase, and only when your tests pass. Exception: push `gui/widgets.py` to `main` as soon as it is usable, so Asfand can merge it into his branch.
- Commit messages: short and specific, e.g. `Add Kruskal step generator`.
- Always pull `main` before starting work.
 
## Sync points
 
- **Daily:** 10-minute check-in on what is done, what is blocked, and whether any event format changed.
- **Dec 5 evening:** each person runs the other's console tests and confirms the contract holds, then both branches merge into `main`.
- **Dec 8 evening:** both views run standalone and are pushed to their branches.
- **Dec 9:** integration session (merge into `main`, `main.py` with tabs), then testing and report, ideally together.
 
## Rules of thumb
 
- Write a quick console test for each algorithm before starting the next one.
- Algorithms only yield events. All drawing happens in the GUI layer.
- Change the contract only by messaging the other person and updating this README in the same hour.
 