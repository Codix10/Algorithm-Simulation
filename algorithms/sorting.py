SORTING_INFO = {

    "Bubble Sort": {
        "Best": "O(n)",
        "Average": "O(n²)",
        "Worst": "O(n²)",
        "Space": "O(1)",
        "Description": "Compares adjacent elements and swaps them if they are in the wrong order."
    },

    "Selection Sort": {
        "Best": "O(n²)",
        "Average": "O(n²)",
        "Worst": "O(n²)",
        "Space": "O(1)",
        "Description": "Finds the minimum element and places it at the correct position."
    },

    "Insertion Sort": {
        "Best": "O(n)",
        "Average": "O(n²)",
        "Worst": "O(n²)",
        "Space": "O(1)",
        "Description": "Builds a sorted array by inserting each element into its correct position."
    },

    "Merge Sort": {
        "Best": "O(n log n)",
        "Average": "O(n log n)",
        "Worst": "O(n log n)",
        "Space": "O(n)",
        "Description": "Divides the array into smaller parts and merges them in sorted order."
    },

    "Quick Sort": {
        "Best": "O(n log n)",
        "Average": "O(n log n)",
        "Worst": "O(n²)",
        "Space": "O(log n)",
        "Description": "Selects a pivot and partitions elements around it."
    },

    "Heap Sort": {
        "Best": "O(n log n)",
        "Average": "O(n log n)",
        "Worst": "O(n log n)",
        "Space": "O(1)",
        "Description": "Uses a binary heap to repeatedly extract the largest element."
    }

}
def bubble_sort(arr, counters):
    arr = arr.copy()

    n = len(arr)

    counters.setdefault("comparisons", 0)
    counters.setdefault("swaps", 0)

    for i in range(n):

        swapped = False

        for j in range(0, n - i - 1):

            counters["comparisons"] += 1

            yield ("compare", j, j + 1)

            if arr[j] > arr[j + 1]:

                arr[j], arr[j + 1] = arr[j + 1], arr[j]

                counters["swaps"] += 1

                swapped = True

                yield ("swap", j, j + 1)

        yield ("mark_sorted", n - i - 1)

        if not swapped:
            break

    yield ("done", arr)
    
    #Selection

def selection_sort(arr, counters):
    arr = arr.copy()
    n = len(arr)

    counters.setdefault("comparisons", 0)
    counters.setdefault("swaps", 0)

    for i in range(n):
        min_index = i

        for j in range(i + 1, n):
            counters["comparisons"] += 1

            yield ("compare", min_index, j)

            if arr[j] < arr[min_index]:
                min_index = j

        if min_index != i:
            arr[i], arr[min_index] = arr[min_index], arr[i]
            counters["swaps"] += 1

            yield ("swap", i, min_index)

        yield ("mark_sorted", i)

    yield ("done", arr)
    # Insertion Sort
def insertion_sort(arr, counters):
    arr = arr.copy()
    n = len(arr)

    counters.setdefault("comparisons", 0)
    counters.setdefault("swaps", 0)

    for i in range(1, n):
        key = arr[i]
        j = i - 1

        while j >= 0:
            counters["comparisons"] += 1

            yield ("compare", j, i)

            if arr[j] > key:
                arr[j + 1] = arr[j]
                counters["swaps"] += 1

                yield ("overwrite", j + 1, arr[j])

                j -= 1
            else:
                break

        arr[j + 1] = key
        yield ("overwrite", j + 1, key)

        yield ("mark_sorted", i)

    yield ("done", arr)
#Merge Sort
def merge_sort(arr, counters):

    arr = arr.copy()
    n = len(arr)

    counters.setdefault("writes", 0)

    if n <= 1:
        yield ("done", arr)
        return

    temp = arr.copy()

    def divide(left, right):

        if left >= right:
            return

        mid = (left + right) // 2

        yield from divide(left, mid)
        yield from divide(mid + 1, right)

        i = left
        j = mid + 1
        k = left

        # Merge two sorted halves
        while i <= mid and j <= right:

            counters["comparisons"] += 1

            yield ("compare", i, j)

            if arr[i] <= arr[j]:
                temp[k] = arr[i]
                i += 1

            else:
                temp[k] = arr[j]
                j += 1

            k += 1

        # Copy remaining left elements
        while i <= mid:
            temp[k] = arr[i]
            i += 1
            k += 1

        # Copy remaining right elements
        while j <= right:
            temp[k] = arr[j]
            j += 1
            k += 1

        # Copy merged values back
        for index in range(left, right + 1):

            arr[index] = temp[index]

            counters["writes"] += 1

            yield ("overwrite", index, arr[index])

    yield from divide(0, n - 1)

    for i in range(n):
        yield ("mark_sorted", i)

    yield ("done", arr)
#Quick Sort
def quick_sort(arr, counters):
    arr = arr.copy()
    n = len(arr)

    counters.setdefault("comparisons", 0)
    counters.setdefault("swaps", 0)

    def partition(low, high):
        # Median-of-three pivot selection
        mid = (low + high) // 2

        candidates = [
            (arr[low], low),
            (arr[mid], mid),
            (arr[high], high)
        ]

        candidates.sort(key=lambda x: x[0])
        pivot_index = candidates[1][1]

        if pivot_index != high:
            arr[pivot_index], arr[high] = arr[high], arr[pivot_index]
            counters["swaps"] += 1
            yield ("swap", pivot_index, high)

        pivot = arr[high]
        i = low - 1

        for j in range(low, high):
            counters["comparisons"] += 1
            yield ("compare", j, high)

            if arr[j] <= pivot:
                i += 1

                if i != j:
                    arr[i], arr[j] = arr[j], arr[i]
                    counters["swaps"] += 1
                    yield ("swap", i, j)

        if i + 1 != high:
            arr[i + 1], arr[high] = arr[high], arr[i + 1]
            counters["swaps"] += 1
            yield ("swap", i + 1, high)

        yield ("mark_sorted", i + 1)
        return i + 1

    def quick_sort_recursive(low, high):
        if low < high:
            pivot_index = yield from partition(low, high)

            yield from quick_sort_recursive(low, pivot_index - 1)
            yield from quick_sort_recursive(pivot_index + 1, high)

    yield from quick_sort_recursive(0, n - 1)

    yield ("done", arr)   
#Heap sort
##Heap sort
def heap_sort(arr, counters):
    arr = arr.copy()
    n = len(arr)

    counters.setdefault("comparisons", 0)
    counters.setdefault("swaps", 0)

    def heapify(n, i):
        largest = i
        left = 2 * i + 1
        right = 2 * i + 2

        if left < n:
            counters["comparisons"] += 1
            yield ("compare", largest, left)

            if arr[left] > arr[largest]:
                largest = left

        if right < n:
            counters["comparisons"] += 1
            yield ("compare", largest, right)

            if arr[right] > arr[largest]:
                largest = right

        if largest != i:
            arr[i], arr[largest] = arr[largest], arr[i]
            counters["swaps"] += 1

            yield ("swap", i, largest)

            yield from heapify(n, largest)

    # Build Max Heap
    for i in range(n // 2 - 1, -1, -1):
        yield from heapify(n, i)

    # Extract elements
    for i in range(n - 1, 0, -1):
        arr[0], arr[i] = arr[i], arr[0]
        counters["swaps"] += 1

        yield ("swap", 0, i)
        yield ("mark_sorted", i)

        yield from heapify(i, 0)

    if n > 0:
        yield ("mark_sorted", 0)

    yield ("done", arr) 

