"""Combined complexity and problem-class metadata for all sorting and graph algorithms."""

from algorithms.graph import GRAPH_INFO
from algorithms.sorting import SORTING_INFO


def _normalize_sorting_entry(info):
    """Normalize SORTING_INFO keys to match the shared InfoPanel contract."""
    return {
        "best": info.get("Best", info.get("best", "-")),
        "avg": info.get("Average", info.get("avg", "-")),
        "worst": info.get("Worst", info.get("worst", "-")),
        "space": info.get("Space", info.get("space", "-")),
        "class": info.get("class", "P"),
        "section": "Sorting",
        "description": info.get("Description", ""),
    }


def _normalize_graph_entry(info):
    """Normalize GRAPH_INFO keys while preserving existing fields."""
    return {
        "best": info.get("best", "-"),
        "avg": info.get("avg", "-"),
        "worst": info.get("worst", "-"),
        "space": info.get("space", "-"),
        "class": info.get("class", "-"),
        "section": "Graph Theory",
        "description": info.get("description", ""),
    }


def build_complexity_info():
    """Return a combined dictionary mapping all 10 algorithm names to normalized metadata."""
    combined = {}
    for name, info in SORTING_INFO.items():
        combined[name] = _normalize_sorting_entry(info)
    for name, info in GRAPH_INFO.items():
        combined[name] = _normalize_graph_entry(info)
    return combined


COMPLEXITY_INFO = build_complexity_info()


def get_complexity_info(algorithm_name):
    """Return normalized complexity metadata for a given algorithm name, or None."""
    return COMPLEXITY_INFO.get(algorithm_name)


__all__ = [
    "SORTING_INFO",
    "GRAPH_INFO",
    "COMPLEXITY_INFO",
    "build_complexity_info",
    "get_complexity_info",
]
