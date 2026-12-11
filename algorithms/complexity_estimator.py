"""Graph-specific time and space complexity estimator using actual V and E."""

import math


_ALGO_ALIASES = {
    "dijkstra": "Dijkstra",
    "floyd-warshall": "Floyd-Warshall",
    "floyd_warshall": "Floyd-Warshall",
    "floyd warshall": "Floyd-Warshall",
    "kruskal": "Kruskal",
    "brute-force tsp": "Brute-Force TSP",
    "brute_force tsp": "Brute-Force TSP",
    "tsp": "Brute-Force TSP",
    "tsp_bruteforce": "Brute-Force TSP",
}


def normalize_algorithm_name(algorithm):
    """Normalize supported graph algorithm names to canonical display labels."""
    if not isinstance(algorithm, str) or not algorithm.strip():
        raise ValueError("Algorithm name must be a non-empty string.")
    key = algorithm.strip().lower()
    if key not in _ALGO_ALIASES:
        raise ValueError(f"Unsupported graph algorithm: {algorithm!r}")
    return _ALGO_ALIASES[key]


def _format_value(value):
    """Format an operation estimate cleanly, adding scientific notation for huge values."""
    if value >= 1_000_000_000:
        return f"{value:,} (~{value:.2e})"
    return f"{value:,}"


def _make_case(formula, expression, raw_value, reason):
    val = max(1, int(round(raw_value)))
    return {
        "formula": formula,
        "expression": expression,
        "value": val,
        "value_text": _format_value(val),
        "reason": reason,
    }


def estimate_complexity(algorithm, graph):
    """Calculate best/average/worst time and space complexity from graph's V and E."""
    if not isinstance(graph, dict) or "n" not in graph or "edges" not in graph:
        raise ValueError("graph must be a dict containing 'n' and 'edges'.")

    v = graph["n"]
    if not isinstance(v, int) or isinstance(v, bool) or v < 0:
        raise ValueError("graph['n'] must be a non-negative integer.")

    e = len(graph["edges"])
    directed = bool(graph.get("directed", False))
    name = normalize_algorithm_name(algorithm)

    max_edges = v * (v - 1) if directed else (v * (v - 1)) // 2
    density = (e / max_edges) if max_edges > 0 else 0.0
    graph_type = "dense" if density >= 0.5 else "sparse"

    log_v = math.log2(v) if v >= 2 else 1.0
    log_e = math.log2(e) if e >= 2 else 1.0

    if name == "Dijkstra":
        prob_class = "P"
        best_val = v * log_v + e
        avg_val = (v + e) * log_v
        worst_val = (v + e) * log_v
        cases = {
            "best": _make_case(
                "O(V log V + E)",
                f"{v}·log₂({max(v, 1)}) + {e}",
                best_val,
                "Each vertex is popped once and edges are scanned with minimal heap re-insertions.",
            ),
            "average": _make_case(
                "O((V + E) log V)",
                f"({v} + {e})·log₂({max(v, 1)})",
                avg_val,
                "Binary heap relaxations push updated distances during graph traversal.",
            ),
            "worst": _make_case(
                "O((V + E) log V)",
                f"({v} + {e})·log₂({max(v, 1)})",
                worst_val,
                "Every relaxed edge pushes a new (dist, v) entry into the lazy binary heap.",
            ),
        }
        space = _make_case(
            "O(V + E)",
            f"{v} + {e}",
            v + e,
            "Adjacency list stores V lists and E edges, plus distance, parent, visited, and heap.",
        )

    elif name == "Kruskal":
        prob_class = "P"
        best_val = e + v * log_e
        avg_val = e * log_e
        worst_val = e * log_e
        cases = {
            "best": _make_case(
                "O(E + V log E)",
                f"{e} + {v}·log₂({max(e, 1)})",
                best_val,
                "O(E) heapify plus early exit once V - 1 spanning-tree edges are accepted.",
            ),
            "average": _make_case(
                "O(E log E)",
                f"{e}·log₂({max(e, 1)})",
                avg_val,
                "Heap pops edges in ascending weight order until Union-Find connects all vertices.",
            ),
            "worst": _make_case(
                "O(E log E)",
                f"{e}·log₂({max(e, 1)})",
                worst_val,
                "All E edges are extracted from the heap before finishing or detecting disconnection.",
            ),
        }
        space = _make_case(
            "O(V + E)",
            f"{v} + {e}",
            v + e,
            "Min-heap holds E edge tuples and Union-Find maintains parent/rank arrays of size V.",
        )

    elif name == "Floyd-Warshall":
        prob_class = "P"
        v_cubed = v ** 3
        v_sq = v ** 2
        cases = {
            "best": _make_case(
                "O(V³)",
                f"{v}³",
                v_cubed,
                "Three nested loops over k, i, j always execute V³ checks regardless of E.",
            ),
            "average": _make_case(
                "O(V³)",
                f"{v}³",
                v_cubed,
                "All-pairs matrix update performs V iterations for each of V² vertex pairs.",
            ),
            "worst": _make_case(
                "O(V³)",
                f"{v}³",
                v_cubed,
                "Full V × V × V triple loop completes even on sparse graphs.",
            ),
        }
        space = _make_case(
            "O(V²)",
            f"{v}²",
            v_sq,
            "Stores an V × V distance matrix and an V × V next-hop reconstruction matrix.",
        )

    else:  # Brute-Force TSP
        prob_class = "NP-hard"
        perms = math.factorial(max(0, v - 1))
        cases = {
            "best": _make_case(
                "O((V - 1)!)",
                f"({max(v, 1)} - 1)!",
                perms,
                "All (V - 1)! permutations are still visited; missing edges can abort checks early.",
            ),
            "average": _make_case(
                "O((V - 1)!)",
                f"({max(v, 1)} - 1)!",
                perms,
                "Fixes start vertex and enumerates all (V - 1)! cyclic orderings.",
            ),
            "worst": _make_case(
                "O(V · (V - 1)!)",
                f"{v}·({max(v, 1)} - 1)!",
                max(1, v) * perms,
                "On dense/complete graphs every tour evaluates all V cycle edges.",
            ),
        }
        space = _make_case(
            "O(V)",
            f"{v}",
            max(1, v),
            "Backtracking recursion depth and tour arrays use O(V) auxiliary space.",
        )

    return {
        "name": name,
        "class": prob_class,
        "V": v,
        "E": e,
        "density": density,
        "graph_type": graph_type,
        "cases": cases,
        "space": space,
    }
