from algorithms.sorting import (
    bubble_sort,
    selection_sort,
    insertion_sort,
    merge_sort,
    quick_sort,
    heap_sort
)

algorithms = {
    "Bubble Sort": bubble_sort,
    "Selection Sort": selection_sort,
    "Insertion Sort": insertion_sort,
    "Merge Sort": merge_sort,
    "Quick Sort": quick_sort,
    "Heap Sort": heap_sort
}

test_cases = {
    "Empty Array": [],
    "Single Element": [7],
    "Duplicate Values": [4, 2, 4, 1, 2],
    "Already Sorted": [1, 2, 3, 4, 5],
    "Reverse Sorted": [5, 4, 3, 2, 1]
}

for test_name, arr in test_cases.items():

    print("\n==============================")
    print("Test Case:", test_name)
    print("Original Array:", arr)

    for name, algorithm in algorithms.items():

        counters = {
            "comparisons": 0,
            "swaps": 0,
            "writes": 0
        }

        result = None

        for event in algorithm(arr, counters):
            if event[0] == "done":
                result = event[1]

        expected = sorted(arr)

        status = "PASS" if result == expected else "FAIL"

        print(f"{name}: {status} | Result: {result}")
