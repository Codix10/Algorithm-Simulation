"""Custom data structures for graph algorithms (no stdlib heapq/sort used)."""


class MinHeap:
    """Binary min-heap backed by a Python list."""

    def __init__(self, items=None):
        """Initialize an empty heap or heapify an iterable of items in O(n)."""
        self._data = list(items) if items is not None else []
        for idx in range((len(self._data) // 2) - 1, -1, -1):
            self._sift_down(idx)

    def __len__(self):
        return len(self._data)

    def is_empty(self):
        """Return True when the heap has no elements."""
        return len(self._data) == 0

    def peek(self):
        """Return the smallest item without removing it."""
        if not self._data:
            raise IndexError("peek from empty MinHeap")
        return self._data[0]

    def push(self, item):
        """Insert an item and restore the heap property."""
        self._data.append(item)
        self._sift_up(len(self._data) - 1)

    def pop(self):
        """Remove and return the smallest item."""
        if not self._data:
            raise IndexError("pop from empty MinHeap")
        smallest = self._data[0]
        last = self._data.pop()
        if self._data:
            self._data[0] = last
            self._sift_down(0)
        return smallest

    def _sift_up(self, idx):
        data = self._data
        while idx > 0:
            parent = (idx - 1) // 2
            if data[idx] < data[parent]:
                data[idx], data[parent] = data[parent], data[idx]
                idx = parent
            else:
                break

    def _sift_down(self, idx):
        data = self._data
        n = len(data)
        while True:
            smallest = idx
            left = 2 * idx + 1
            right = 2 * idx + 2

            if left < n and data[left] < data[smallest]:
                smallest = left
            if right < n and data[right] < data[smallest]:
                smallest = right

            if smallest == idx:
                break
            data[idx], data[smallest] = data[smallest], data[idx]
            idx = smallest


class UnionFind:
    """Disjoint Set Union (DSU) with path compression and union by rank."""

    def __init__(self, n):
        """Initialize n singleton sets labeled 0..n-1."""
        if not isinstance(n, int) or isinstance(n, bool) or n < 0:
            raise ValueError("n must be a non-negative integer")
        self.parent = list(range(n))
        self.rank = [0] * n
        self.components = n

    def _validate(self, x):
        if not isinstance(x, int) or isinstance(x, bool) or x < 0 or x >= len(self.parent):
            raise IndexError(f"vertex {x} out of range [0, {len(self.parent) - 1}]")

    def find(self, x):
        """Return the representative root of x's set using iterative path compression."""
        self._validate(x)
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:
            nxt = self.parent[x]
            self.parent[x] = root
            x = nxt
        return root

    def union(self, x, y):
        """Merge the sets containing x and y; return True if merged, False if already connected."""
        rx = self.find(x)
        ry = self.find(y)
        if rx == ry:
            return False

        if self.rank[rx] < self.rank[ry]:
            self.parent[rx] = ry
        elif self.rank[rx] > self.rank[ry]:
            self.parent[ry] = rx
        else:
            self.parent[ry] = rx
            self.rank[rx] += 1

        self.components -= 1
        return True

    def connected(self, x, y):
        """Return True if x and y belong to the same set."""
        return self.find(x) == self.find(y)
