"""Random connected weighted graph generation, V/E validation, and connectivity checks."""

import random

from algorithms.structures import UnionFind


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def validate_graph_params(n, num_edges, directed=False, min_weight=1, max_weight=20):
    """Validate vertex count, edge count, and weight bounds for a simple connected graph."""
    if not _is_int(n) or n < 1:
        raise ValueError("Number of vertices (n) must be an integer >= 1.")
    if not _is_int(num_edges) or num_edges < 0:
        raise ValueError("Number of edges must be a non-negative integer.")
    if not _is_int(min_weight) or not _is_int(max_weight):
        raise ValueError("min_weight and max_weight must be integers.")
    if min_weight > max_weight:
        raise ValueError("min_weight cannot be greater than max_weight.")

    min_edges = n - 1
    max_edges = n * (n - 1) if directed else (n * (n - 1)) // 2

    if num_edges < min_edges:
        raise ValueError(
            f"A connected graph with {n} vertices requires at least {min_edges} edges (got {num_edges})."
        )
    if num_edges > max_edges:
        kind = "directed" if directed else "undirected"
        raise ValueError(
            f"A simple {kind} graph with {n} vertices can have at most {max_edges} edges (got {num_edges})."
        )


def generate_random_graph(
    n,
    num_edges,
    directed=False,
    min_weight=1,
    max_weight=20,
    seed=None,
):
    """Generate a random connected weighted simple graph in the shared contract format.

    Returns:
        dict: {"n": n, "edges": [(u, v, weight), ...], "directed": directed}
    """
    validate_graph_params(n, num_edges, directed=directed, min_weight=min_weight, max_weight=max_weight)
    rng = random.Random(seed) if seed is not None else random

    edges = []
    seen = set()

    def _add_edge(u, v):
        pair = (u, v) if directed or u < v else (v, u)
        if pair in seen:
            return False
        seen.add(pair)
        weight = rng.randint(min_weight, max_weight)
        edges.append((pair[0], pair[1], weight))
        return True

    # Phase 1: build a random spanning tree (n - 1 edges) to guarantee connectivity.
    vertices = list(range(n))
    rng.shuffle(vertices)
    for i in range(1, n):
        u = vertices[i]
        v = vertices[rng.randrange(i)]
        _add_edge(u, v)

    # Phase 2: fill remaining edges up to num_edges without self-loops or duplicates.
    max_edges = n * (n - 1) if directed else (n * (n - 1)) // 2
    if num_edges == max_edges:
        for u in range(n):
            v_start = 0 if directed else u + 1
            for v in range(v_start, n):
                if u != v:
                    _add_edge(u, v)
    else:
        while len(edges) < num_edges:
            u = rng.randrange(n)
            v = rng.randrange(n)
            if u == v:
                continue
            _add_edge(u, v)

    return {"n": n, "edges": edges, "directed": directed}


def is_connected(graph):
    """Return True if all vertices in graph belong to a single connected component."""
    if not isinstance(graph, dict) or "n" not in graph or "edges" not in graph:
        raise ValueError("graph must be a dict containing 'n' and 'edges'.")

    n = graph["n"]
    if not _is_int(n) or n < 0:
        raise ValueError("graph['n'] must be a non-negative integer.")
    if n <= 1:
        return True

    uf = UnionFind(n)
    for edge in graph["edges"]:
        if len(edge) < 2:
            raise ValueError(f"Invalid edge tuple: {edge}")
        u, v = edge[0], edge[1]
        uf.union(u, v)

    return uf.components == 1


def parse_graph_input(n, raw_edges, directed=False):
    """Validate and normalize user-provided vertex count and edge list into contract format."""
    if not _is_int(n) or n < 1:
        raise ValueError("Number of vertices (n) must be an integer >= 1.")

    normalized = []
    for edge in raw_edges:
        if len(edge) != 3:
            raise ValueError(f"Each edge must be (u, v, weight); got {edge}.")
        u, v, w = edge
        if not _is_int(u) or not _is_int(v) or u < 0 or u >= n or v < 0 or v >= n:
            raise ValueError(f"Edge vertices ({u}, {v}) out of range [0, {n - 1}].")
        if u == v:
            raise ValueError(f"Self-loops are not allowed: ({u}, {v}).")
        if isinstance(w, bool) or not isinstance(w, (int, float)):
            raise ValueError(f"Edge weight must be numeric; got {w!r}.")
        normalized.append((u, v, w))

    return {"n": n, "edges": normalized, "directed": bool(directed)}
