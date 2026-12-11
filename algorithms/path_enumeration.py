"""Pre-run path, tour, and spanning-tree enumeration bounded by a visit budget.

Avoids sorted(), .sort(), heapq, and itertools per project rules.
"""

from algorithms.complexity_estimator import normalize_algorithm_name
from algorithms.structures import UnionFind

DEFAULT_VISIT_BUDGET = 15000


def _validate_inputs(graph, source, target, limit):
    if not isinstance(graph, dict) or "n" not in graph or "edges" not in graph:
        raise ValueError("graph must be a dict containing 'n' and 'edges'.")

    n = graph["n"]
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError("graph['n'] must be an integer >= 1.")

    if not isinstance(limit, int) or isinstance(limit, bool) or limit < 1:
        raise ValueError("limit must be an integer >= 1.")

    if not isinstance(source, int) or isinstance(source, bool) or source < 0 or source >= n:
        raise ValueError(f"Source vertex {source} out of range [0, {n - 1}].")

    if target is not None:
        if not isinstance(target, int) or isinstance(target, bool) or target < 0 or target >= n:
            raise ValueError(f"Target vertex {target} out of range [0, {n - 1}].")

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
            raise ValueError(f"Edge ({u}, {v}) out of vertex range [0, {n - 1}].")
        if isinstance(w, bool) or not isinstance(w, (int, float)):
            raise ValueError(f"Edge weight must be numeric; got {w!r}.")
        edges.append((u, v, w))

    return n, edges, directed


def _build_adj(n, edges, directed):
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
        if not directed and u != v:
            adj[v].append((u, w))
    return adj


def _merge_sort_items(items):
    """Sort preview items by (cost, label) using merge sort (no sorted/.sort)."""
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    left = _merge_sort_items(items[:mid])
    right = _merge_sort_items(items[mid:])

    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        li, rj = left[i], right[j]
        if (li["cost"], li["label"]) <= (rj["cost"], rj["label"]):
            merged.append(li)
            i += 1
        else:
            merged.append(rj)
            j += 1
    while i < len(left):
        merged.append(left[i])
        i += 1
    while j < len(right):
        merged.append(right[j])
        j += 1
    return merged


def _enumerate_simple_paths(n, adj, source, target, limit, visit_budget):
    items = []
    total = 0
    budget_hit = False
    visits = 0

    if target is not None and source == target:
        return (
            [{"label": str(source), "cost": 0, "vertices": [source]}],
            1,
            True,
            False,
        )

    visited = [False] * n
    path = [source]
    visited[source] = True

    def _dfs(u, cost):
        nonlocal total, budget_hit, visits
        if budget_hit:
            return
        visits += 1
        if visits > visit_budget:
            budget_hit = True
            return

        for v, w in adj[u]:
            if budget_hit:
                return
            if visited[v]:
                continue
            new_cost = cost + w
            if target is None or v == target:
                total += 1
                if len(items) < limit:
                    verts = path + [v]
                    items.append(
                        {
                            "label": " -> ".join(str(x) for x in verts),
                            "cost": new_cost,
                            "vertices": verts,
                        }
                    )
            if v != target:
                visited[v] = True
                path.append(v)
                _dfs(v, new_cost)
                path.pop()
                visited[v] = False

    _dfs(source, 0)
    return items, total, not budget_hit, budget_hit or total > len(items)


def _enumerate_all_pairs_paths(n, adj, limit, visit_budget):
    items = []
    total = 0
    budget_hit = False
    visits = 0

    for start in range(n):
        if budget_hit:
            break
        visited = [False] * n
        path = [start]
        visited[start] = True

        def _dfs(u, cost):
            nonlocal total, budget_hit, visits
            if budget_hit:
                return
            visits += 1
            if visits > visit_budget:
                budget_hit = True
                return

            for v, w in adj[u]:
                if budget_hit:
                    return
                if visited[v]:
                    continue
                new_cost = cost + w
                total += 1
                if len(items) < limit:
                    verts = path + [v]
                    items.append(
                        {
                            "label": " -> ".join(str(x) for x in verts),
                            "cost": new_cost,
                            "vertices": verts,
                        }
                    )
                visited[v] = True
                path.append(v)
                _dfs(v, new_cost)
                path.pop()
                visited[v] = False

        _dfs(start, 0)

    return items, total, not budget_hit, budget_hit or total > len(items)


def _enumerate_tsp_tours(n, adj, source, limit, visit_budget):
    if n == 1:
        return (
            [{"label": str(source), "cost": 0, "vertices": [source]}],
            1,
            True,
            False,
        )

    # Precompute minimum direct edge weight back to source for O(1) tour closure.
    back_to_source = [None] * n
    for u in range(n):
        for v, w in adj[u]:
            if v == source:
                if back_to_source[u] is None or w < back_to_source[u]:
                    back_to_source[u] = w

    items = []
    total = 0
    budget_hit = False
    visits = 0
    visited = [False] * n
    visited[source] = True
    path = [source]

    def _dfs(u, cost):
        nonlocal total, budget_hit, visits
        if budget_hit:
            return
        visits += 1
        if visits > visit_budget:
            budget_hit = True
            return

        if len(path) == n:
            w_back = back_to_source[u]
            if w_back is not None:
                total += 1
                if len(items) < limit:
                    tour = path + [source]
                    items.append(
                        {
                            "label": " -> ".join(str(x) for x in tour),
                            "cost": cost + w_back,
                            "vertices": tour,
                        }
                    )
            return

        for v, w in adj[u]:
            if budget_hit:
                return
            if not visited[v]:
                visited[v] = True
                path.append(v)
                _dfs(v, cost + w)
                path.pop()
                visited[v] = False

    _dfs(source, 0)
    return items, total, not budget_hit, budget_hit or total > len(items)


def _enumerate_spanning_trees(n, edges, limit, visit_budget):
    if n == 1:
        return (
            [{"label": "(single vertex, 0 edges)", "cost": 0, "edges": []}],
            1,
            True,
            False,
        )

    uf_check = UnionFind(n)
    for u, v, _ in edges:
        uf_check.union(u, v)
    if uf_check.components != 1:
        return [], 0, True, False

    m = len(edges)
    parent = list(range(n))
    rank = [0] * n
    chosen = []
    items = []
    total = 0
    budget_hit = False
    visits = 0

    def _find(x):
        while parent[x] != x:
            x = parent[x]
        return x

    def _backtrack(idx, cost):
        nonlocal total, budget_hit, visits
        if budget_hit:
            return
        visits += 1
        if visits > visit_budget:
            budget_hit = True
            return

        needed = (n - 1) - len(chosen)
        if needed == 0:
            total += 1
            if len(items) < limit:
                tree_edges = list(chosen)
                label = ", ".join(f"({u}-{v}:{w})" for u, v, w in tree_edges)
                items.append({"label": label, "cost": cost, "edges": tree_edges})
            return

        if m - idx < needed:
            return

        u, v, w = edges[idx]
        ru, rv = _find(u), _find(v)
        if ru != rv:
            # Union by rank with manual undo so we never copy arrays.
            if rank[ru] < rank[rv]:
                ru, rv = rv, ru
            old_rank_ru = rank[ru]
            parent[rv] = ru
            if rank[ru] == rank[rv]:
                rank[ru] += 1
            chosen.append((u, v, w))

            _backtrack(idx + 1, cost + w)

            chosen.pop()
            parent[rv] = rv
            rank[ru] = old_rank_ru

        if not budget_hit and (m - (idx + 1)) >= needed:
            _backtrack(idx + 1, cost)

    _backtrack(0, 0)
    return items, total, not budget_hit, budget_hit or total > len(items)


def possible_paths(algorithm, graph, source=0, target=None, limit=200, visit_budget=DEFAULT_VISIT_BUDGET):
    """Enumerate possible paths, Hamiltonian tours, or spanning trees for previewing.

    Returns:
        dict with keys: kind, title, items, total, total_exact, truncated, note.
    """
    n, edges, directed = _validate_inputs(graph, source, target, limit)
    name = normalize_algorithm_name(algorithm)
    adj = _build_adj(n, edges, directed)

    if name == "Dijkstra":
        kind = "paths"
        if target is None:
            title = f"Possible Simple Paths from Vertex {source}"
        else:
            title = f"Possible Simple Paths ({source} → {target})"
        items, total, exact, truncated = _enumerate_simple_paths(
            n, adj, source, target, limit, visit_budget
        )
        if total == 0 and exact:
            note = "No reachable simple path found for the selected vertices."
        elif not exact:
            note = f"Search stopped at visit budget ({visit_budget:,}); total is a lower bound."
        elif truncated:
            note = f"Displaying first {len(items)} sorted items of {total:,} total paths."
        else:
            note = f"All {total:,} simple path(s) enumerated within visit budget."

    elif name == "Floyd-Warshall":
        kind = "paths"
        if target is None:
            title = "Possible All-Pairs Simple Paths"
            items, total, exact, truncated = _enumerate_all_pairs_paths(
                n, adj, limit, visit_budget
            )
        else:
            title = f"Possible Simple Paths ({source} → {target})"
            items, total, exact, truncated = _enumerate_simple_paths(
                n, adj, source, target, limit, visit_budget
            )
        if total == 0 and exact:
            note = "No simple paths exist for the selected pair(s)."
        elif not exact:
            note = f"Search stopped at visit budget ({visit_budget:,}); total is a lower bound."
        elif truncated:
            note = f"Displaying first {len(items)} sorted items of {total:,} total paths."
        else:
            note = f"All {total:,} simple path(s) enumerated within visit budget."

    elif name == "Brute-Force TSP":
        kind = "tours"
        title = f"Possible Hamiltonian Tours (Start = {source})"
        items, total, exact, truncated = _enumerate_tsp_tours(
            n, adj, source, limit, visit_budget
        )
        if total == 0 and exact:
            note = "No valid Hamiltonian cycle exists using the graph's edges."
        elif not exact:
            note = f"Search stopped at visit budget ({visit_budget:,}); total is a lower bound."
        elif truncated:
            note = f"Displaying first {len(items)} sorted tours of {total:,} found."
        else:
            note = f"All {total:,} valid Hamiltonian tour(s) enumerated."

    else:  # Kruskal
        kind = "spanning_trees"
        title = "Possible Spanning Trees"
        items, total, exact, truncated = _enumerate_spanning_trees(
            n, edges, limit, visit_budget
        )
        if total == 0 and exact:
            note = "Graph is disconnected; no spanning tree exists."
        elif not exact:
            note = f"Search stopped at visit budget ({visit_budget:,}); total is a lower bound."
        elif truncated:
            note = f"Displaying first {len(items)} sorted trees of {total:,} total."
        else:
            note = f"All {total:,} spanning tree(s) enumerated."

    sorted_items = _merge_sort_items(items)
    return {
        "kind": kind,
        "title": title,
        "items": sorted_items,
        "total": total,
        "total_exact": exact,
        "truncated": truncated,
        "note": note,
    }
