"""Console tests for algorithms.complexity_estimator and algorithms.path_enumeration."""

import ast
from pathlib import Path
import time

from algorithms.complexity_estimator import estimate_complexity
from algorithms.path_enumeration import possible_paths
from graph_generator import generate_random_graph

REPO_ROOT = Path(__file__).resolve().parent


def test_estimate_complexity():
    # Tiny graph V=4, E=4 (undirected max_edges = 6, density = 4/6 -> dense)
    g_tiny = {"n": 4, "edges": [(0, 1, 2), (1, 2, 3), (2, 3, 4), (3, 0, 5)], "directed": False}
    for algo in ("Dijkstra", "Floyd-Warshall", "Kruskal", "Brute-force TSP"):
        est = estimate_complexity(algo, g_tiny)
        assert est["V"] == 4 and est["E"] == 4
        assert abs(est["density"] - (4 / 6)) < 1e-9
        assert est["graph_type"] == "dense"
        assert set(est["cases"].keys()) == {"best", "average", "worst"}
        for case in est["cases"].values():
            for key in ("formula", "expression", "value", "value_text", "reason"):
                assert key in case
        for key in ("formula", "expression", "value", "value_text", "reason"):
            assert key in est["space"]

    fw = estimate_complexity("Floyd-Warshall", g_tiny)
    assert fw["cases"]["worst"]["value"] == 64
    assert fw["space"]["value"] == 16
    assert fw["class"] == "P"

    tsp = estimate_complexity("Brute-Force TSP", {"n": 8, "edges": [], "directed": False})
    assert tsp["class"] == "NP-hard"
    assert tsp["cases"]["average"]["value"] == 5040  # 7!
    assert tsp["cases"]["worst"]["value"] == 8 * 5040

    # Sparse check: V=12, E=14 -> max_edges = 66, density ~ 0.212 -> sparse
    g_sparse = generate_random_graph(12, 14, seed=3)
    d_est = estimate_complexity("Dijkstra", g_sparse)
    assert d_est["graph_type"] == "sparse"

    # Invalid inputs
    for bad in ("UnknownAlgo", ""):
        try:
            estimate_complexity(bad, g_tiny)
            raise AssertionError("Expected ValueError")
        except ValueError:
            pass


def test_possible_paths_exact_small():
    # 4-cycle: 0-1(2), 1-2(3), 2-3(4), 3-0(5)
    g4 = {
        "n": 4,
        "edges": [(0, 1, 2), (1, 2, 3), (2, 3, 4), (3, 0, 5)],
        "directed": False,
    }

    # Kruskal: 4 spanning trees (drop any 1 of 4 edges)
    kr = possible_paths("Kruskal", g4)
    assert kr["kind"] == "spanning_trees"
    assert kr["total"] == 4 and kr["total_exact"] is True and kr["truncated"] is False
    assert [item["cost"] for item in kr["items"]] == [9, 10, 11, 12]
    assert len(kr["items"][0]["edges"]) == 3

    # TSP: 2 Hamiltonian cycles from 0: 0->1->2->3->0 and 0->3->2->1->0 (both cost 14)
    tsp = possible_paths("Brute-force TSP", g4, source=0)
    assert tsp["kind"] == "tours"
    assert tsp["total"] == 2 and tsp["total_exact"] is True
    assert all(item["cost"] == 14 and len(item["vertices"]) == 5 for item in tsp["items"])

    # Dijkstra target=2: two paths (0->1->2 cost 5, 0->3->2 cost 9)
    dij_t = possible_paths("Dijkstra", g4, source=0, target=2)
    assert dij_t["kind"] == "paths"
    assert dij_t["total"] == 2 and dij_t["total_exact"] is True
    assert [item["cost"] for item in dij_t["items"]] == [5, 9]
    assert dij_t["items"][0]["vertices"] == [0, 1, 2]

    # Dijkstra target=None: paths from 0 to 1, 2, 3 (2 each = 6)
    dij_all = possible_paths("Dijkstra", g4, source=0, target=None)
    assert dij_all["total"] == 6 and dij_all["total_exact"] is True

    # Floyd-Warshall all pairs: 4 starts * 6 paths each = 24
    fw_all = possible_paths("Floyd-Warshall", g4, target=None)
    assert fw_all["total"] == 24 and fw_all["total_exact"] is True

    # Floyd-Warshall targeted: 0 -> 2 (2 paths)
    fw_t = possible_paths("Floyd-Warshall", g4, source=0, target=2)
    assert fw_t["total"] == 2 and fw_t["total_exact"] is True


def test_possible_paths_medium_and_dense_budgets():
    g_med = generate_random_graph(8, 15, seed=10)
    g_dense = generate_random_graph(12, 50, seed=20)

    for label, g in [("medium(8,15)", g_med), ("dense(12,50)", g_dense)]:
        for algo in ("Kruskal", "Dijkstra", "Floyd-Warshall", "Brute-Force TSP"):
            t0 = time.perf_counter()
            res = possible_paths(algo, g, source=0, target=None, limit=200)
            elapsed = time.perf_counter() - t0
            assert elapsed < 1.0, f"{algo} on {label} took too long: {elapsed:.3f}s"
            assert len(res["items"]) <= 200
            for item in res["items"]:
                assert "label" in item and "cost" in item
                if res["kind"] == "spanning_trees":
                    assert "edges" in item
                else:
                    assert "vertices" in item

    # Dense(12,50) must hit budget (total_exact == False) for huge spaces without freezing
    for algo in ("Kruskal", "Dijkstra", "Floyd-Warshall", "Brute-Force TSP"):
        res_d = possible_paths(algo, g_dense, source=0, target=None, limit=200)
        assert res_d["total_exact"] is False, (algo, res_d)
        assert res_d["truncated"] is True


def test_error_handling_and_ast_rules():
    g = {"n": 4, "edges": [(0, 1, 1), (1, 2, 2), (2, 3, 3)], "directed": False}
    for bad_src in (-1, 4):
        try:
            possible_paths("Dijkstra", g, source=bad_src)
            raise AssertionError("Expected ValueError for bad source")
        except ValueError:
            pass
    try:
        possible_paths("Dijkstra", g, source=0, target=9)
        raise AssertionError("Expected ValueError for bad target")
    except ValueError:
        pass

    forbidden = {"sorted", "heapq", "itertools", "numpy", "networkx"}
    for rel in ("algorithms/complexity_estimator.py", "algorithms/path_enumeration.py"):
        path = REPO_ROOT / rel
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert alias.name.split(".")[0] not in forbidden, (rel, alias.name)
            elif isinstance(node, ast.ImportFrom) and node.module:
                assert node.module.split(".")[0] not in forbidden, (rel, node.module)
            elif isinstance(node, ast.Name):
                assert node.id not in forbidden, (rel, node.id)
            elif isinstance(node, ast.Attribute):
                assert node.attr != "sort", (rel, "call to .sort()")


if __name__ == "__main__":
    test_estimate_complexity()
    print("[PASS] estimate_complexity")
    test_possible_paths_exact_small()
    print("[PASS] possible_paths (small exact)")
    test_possible_paths_medium_and_dense_budgets()
    print("[PASS] possible_paths (medium V=8,E=15 & dense V=12,E=50 bounded)")
    test_error_handling_and_ast_rules()
    print("[PASS] validation & AST rules")
    print("ALL PATH & ESTIMATE TESTS PASSED")
