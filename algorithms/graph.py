"""Graph algorithm step generators and complexity metadata.

All algorithms operate without mutating inputs, emit contract step events,
update counters in place, contain no GUI/print calls, and avoid prebuilt
sorting/heap/permutation utilities.
"""

from algorithms.structures import MinHeap, UnionFind

MAX_TSP_VERTICES = 10

GRAPH_INFO = {
    "Kruskal": {
        "best": "O(E log E)",
        "avg": "O(E log E)",
        "worst": "O(E log E)",
        "space": "O(V + E)",
        "class": "P",
    },
    "Dijkstra": {
        "best": "O((V + E) log V)",
        "avg": "O((V + E) log V)",
        "worst": "O((V + E) log V)",
        "space": "O(V + E)",
        "class": "P",
    },
    "Floyd-Warshall": {
        "best": "O(V³)",
        "avg": "O(V³)",
        "worst": "O(V³)",
        "space": "O(V²)",
        "class": "P",
    },
    "Brute-Force TSP": {
        "best": "O((V - 1)!)",
        "avg": "O((V - 1)!)",
        "worst": "O((V - 1)!)",
        "space": "O(V)",
        "class": "NP-hard",  # Optimization version is NP-hard; decision version is NP-complete.
    },
}


def _validate_graph(graph):
    """Validate shared graph dictionary structure and return (n, edges, directed)."""
    if not isinstance(graph, dict) or "n" not in graph or "edges" not in graph:
        raise ValueError("graph must be a dict containing 'n' and 'edges'.")

    n = graph["n"]
    if not isinstance(n, int) or isinstance(n, bool) or n < 0:
        raise ValueError("graph['n'] must be a non-negative integer.")

    directed = bool(graph.get("directed", False))
    edges = []
    for edge in graph["edges"]:
        if len(edge) != 3:
            raise ValueError(f"Each edge must be (u, v, weight); got {edge}.")
        u, v, w = edge
        if (
            not isinstance(u, int)
            or isinstance(u, bool)
            or not isinstance(v, int)
            or isinstance(v, bool)
            or u < 0
            or u >= n
            or v < 0
            or v >= n
        ):
            raise ValueError(f"Edge ({u}, {v}) has vertex outside [0, {n - 1}].")
        if isinstance(w, bool) or not isinstance(w, (int, float)):
            raise ValueError(f"Edge weight must be numeric; got {w!r}.")
        edges.append((u, v, w))

    return n, edges, directed


def _init_counters(counters, extra_keys):
    """Ensure required counter keys exist on the passed-in counters dict."""
    if not isinstance(counters, dict):
        raise ValueError("counters must be a dict.")
    counters.setdefault("operations", 0)
    for key in extra_keys:
        counters.setdefault(key, 0)


def _build_adj_list(n, edges, directed):
    """Build an adjacency list mapping each vertex u to [(v, weight), ...]."""
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
        if not directed and u != v:
            adj[v].append((u, w))
    return adj


def _build_adj_matrix(n, edges, directed):
    """Build an n x n weight matrix keeping minimum weight on parallel edges."""
    inf = float("inf")
    matrix = [[inf] * n for _ in range(n)]
    for i in range(n):
        matrix[i][i] = 0

    for u, v, w in edges:
        if w < matrix[u][v]:
            matrix[u][v] = w
        if not directed and w < matrix[v][u]:
            matrix[v][u] = w
    return matrix


def _generate_permutations(items):
    """Yield all permutations of items using backtracking (no itertools)."""
    used = [False] * len(items)
    current = []

    def _backtrack():
        if len(current) == len(items):
            yield list(current)
            return
        for idx, val in enumerate(items):
            if not used[idx]:
                used[idx] = True
                current.append(val)
                yield from _backtrack()
                current.pop()
                used[idx] = False

    yield from _backtrack()


def kruskal(graph, counters):
    """Run Kruskal's MST algorithm as a step generator."""
    n, edges, _ = _validate_graph(graph)
    _init_counters(counters, ("edges_checked",))

    if n <= 1:
        yield ("done", {"mst_edges": [], "total_weight": 0, "is_spanning_tree": True})
        return

    # Sort edges by ascending weight using our custom MinHeap.
    edge_heap = MinHeap((w, u, v) for u, v, w in edges)
    uf = UnionFind(n)
    mst_edges = []
    total_weight = 0

    while not edge_heap.is_empty():
        w, u, v = edge_heap.pop()
        counters["operations"] += 1
        counters["edges_checked"] += 1

        if uf.union(u, v):
            mst_edges.append((u, v, w))
            total_weight += w
            yield ("accept_edge", u, v)
            if len(mst_edges) == n - 1:
                break
        else:
            yield ("reject_edge", u, v)

    yield (
        "done",
        {
            "mst_edges": mst_edges,
            "total_weight": total_weight,
            "is_spanning_tree": len(mst_edges) == n - 1,
        },
    )


def dijkstra(graph, source, counters):
    """Run Dijkstra's single-source shortest path algorithm using MinHeap."""
    n, edges, directed = _validate_graph(graph)
    _init_counters(counters, ("relaxations",))

    if n == 0:
        raise ValueError("Cannot run Dijkstra on an empty graph (n == 0).")
    if not isinstance(source, int) or isinstance(source, bool) or source < 0 or source >= n:
        raise ValueError(f"source vertex {source} out of range [0, {n - 1}].")
    for _, _, w in edges:
        if w < 0:
            raise ValueError(f"Dijkstra requires non-negative weights; got {w}.")

    adj = _build_adj_list(n, edges, directed)
    inf = float("inf")
    dist = [inf] * n
    parent = [None] * n
    visited = [False] * n

    dist[source] = 0
    heap = MinHeap([(0, source)])

    while not heap.is_empty():
        d, u = heap.pop()
        counters["operations"] += 1
        if visited[u]:
            continue

        visited[u] = True
        yield ("visit", u)

        for v, w in adj[u]:
            counters["operations"] += 1
            if not visited[v]:
                new_dist = d + w
                if new_dist < dist[v]:
                    dist[v] = new_dist
                    parent[v] = u
                    heap.push((new_dist, v))
                    counters["relaxations"] += 1
                    yield ("relax", u, v, new_dist)

    yield ("done", {"source": source, "distances": dist, "parents": parent})


def floyd_warshall(graph, counters):
    """Run Floyd-Warshall all-pairs shortest path algorithm as a step generator."""
    n, edges, directed = _validate_graph(graph)
    _init_counters(counters, ("relaxations",))

    if n == 0:
        yield ("done", {"dist_matrix": [], "next_matrix": [], "has_negative_cycle": False})
        return

    inf = float("inf")
    dist = [[inf] * n for _ in range(n)]
    next_hop = [[None] * n for _ in range(n)]

    for i in range(n):
        dist[i][i] = 0
        next_hop[i][i] = i

    for u, v, w in edges:
        if w < dist[u][v]:
            dist[u][v] = w
            next_hop[u][v] = v
        if not directed and w < dist[v][u]:
            dist[v][u] = w
            next_hop[v][u] = u

    for k in range(n):
        for i in range(n):
            dik = dist[i][k]
            for j in range(n):
                counters["operations"] += 1
                if dik == inf or dist[k][j] == inf:
                    continue
                candidate = dik + dist[k][j]
                if candidate < dist[i][j]:
                    dist[i][j] = candidate
                    next_hop[i][j] = next_hop[i][k]
                    counters["relaxations"] += 1
                    yield ("update_cell", i, j, k, candidate)

    has_negative_cycle = any(dist[i][i] < 0 for i in range(n))
    yield (
        "done",
        {
            "dist_matrix": dist,
            "next_matrix": next_hop,
            "has_negative_cycle": has_negative_cycle,
        },
    )


def tsp_bruteforce(graph, counters, start=0):
    """Run brute-force Traveling Salesperson Problem (TSP) capped at 9 vertices."""
    n, edges, directed = _validate_graph(graph)
    _init_counters(counters, ("permutations",))

    if n > MAX_TSP_VERTICES:
        raise ValueError(
            f"Brute-force TSP is capped at {MAX_TSP_VERTICES} vertices (got {n})."
        )
    if n == 0:
        yield ("done", {"path": [], "cost": 0})
        return
    if not isinstance(start, int) or isinstance(start, bool) or start < 0 or start >= n:
        raise ValueError(f"start vertex {start} out of range [0, {n - 1}].")

    if n == 1:
        tour = [start]
        counters["permutations"] += 1
        counters["operations"] += 1
        yield ("try_tour", list(tour))
        yield ("best_tour", list(tour), 0)
        yield ("done", {"path": tour, "cost": 0})
        return

    matrix = _build_adj_matrix(n, edges, directed)
    inf = float("inf")
    best_cost = inf
    best_path = None

    other_vertices = [v for v in range(n) if v != start]
    for perm in _generate_permutations(other_vertices):
        tour = [start] + perm + [start]
        counters["permutations"] += 1
        yield ("try_tour", list(tour))

        cost = 0
        valid = True
        for idx in range(len(tour) - 1):
            counters["operations"] += 1
            w = matrix[tour[idx]][tour[idx + 1]]
            if w == inf:
                valid = False
                break
            cost += w

        if valid and cost < best_cost:
            best_cost = cost
            best_path = list(tour)
            yield ("best_tour", list(best_path), best_cost)

    yield ("done", {"path": best_path, "cost": best_cost})
