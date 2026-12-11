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
        #Start a new pass
        yield ("pass_start", i)

        for j in range(0, n - i - 1):

            counters["comparisons"] += 1

            yield ("compare", j, j + 1)

            if arr[j] > arr[j + 1]:

                arr[j], arr[j + 1] = arr[j + 1], arr[j]

                counters["swaps"] += 1

                swapped = True

                yield ("swap", j, j + 1)

        yield ("mark_sorted", n - i - 1)
        yield ("pass_end", i)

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

        yield ("pass_start", i)
        yield ("select_min", min_index)

        for j in range(i + 1, n):
            counters["comparisons"] += 1

            yield ("scan",i,j, min_index)

            if arr[j] < arr[min_index]:
                min_index = j
                yield ("select_min", min_index)

        if min_index != i:
            arr[i], arr[min_index] = arr[min_index], arr[i]

            counters["swaps"] += 1

            yield ("swap", i, min_index)

        yield ("mark_sorted", i)
        yield ("pass_end", i)

    yield ("done", arr)

    # Insertion Sort
def insertion_sort(arr, counters):
    arr = arr.copy()
    n = len(arr)

    counters.setdefault("comparisons", 0)
    counters.setdefault("writes", 0)

    for i in range(1, n):
        key = arr[i]
        j = i - 1

        yield ("pass_start", i)
        yield ("key", i,key)

        while j >= 0:
            counters["comparisons"] += 1

            yield ("compare", j, j + 1)

            if arr[j] > key:
                arr[j + 1] = arr[j]
                counters["writes"] += 1

                yield("shift", j, j +1, arr[j])

                j -= 1
            else:
                break

        arr[j + 1] = key
        counters["writes"] += 1

        yield ("insert", j + 1, key)
        yield ("mark_sorted", i)
        yield ("pass_end", i)

    yield ("done", arr)

#Merge Sort
# Merge Sort

def merge_sort(arr, counters):

    arr = arr.copy()
    n = len(arr)

    counters.setdefault("comparisons", 0)
    counters.setdefault("writes", 0)

    def divide(left, right, depth):

        if left >= right:
            yield ("single", left, right, depth)
            return

        mid = (left + right) // 2

        # Divide current array into two parts
        yield ("divide", left, mid, right, depth)

        # Divide left part
        yield from divide(left, mid, depth + 1)

        # Divide right part
        yield from divide(mid + 1, right, depth + 1)

        # Start merging
        yield ("merge_start", left, mid, right, depth)

        temp = []

        i = left
        j = mid + 1

        while i <= mid and j <= right:

            counters["comparisons"] += 1

            yield ("compare", i, j)

            if arr[i] <= arr[j]:

                temp.append(arr[i])
                i += 1

            else:

                temp.append(arr[j])
                j += 1

        while i <= mid:

            temp.append(arr[i])
            i += 1

        while j <= right:

            temp.append(arr[j])
            j += 1

        # Write merged values back
        for k, value in enumerate(temp):

            arr[left + k] = value

            counters["writes"] += 1

            yield ("overwrite", left + k, value)

        yield ("merge_end", left, right, depth)

    if n > 0:

        yield from divide(0, n - 1, 0)

    yield ("done", arr)

#Quick Sort
def quick_sort(arr, counters):
    arr = arr.copy()
    n = len(arr)

    counters.setdefault("comparisons", 0)
    counters.setdefault("swaps", 0)

    def partition(low, high):
        pivot = arr[high]

        yield ("pivot", low, high, high, pivot)
        i = low - 1

        for j in range(low, high):
            counters["comparisons"] += 1

            yield ("compare", j, high, arr[j], pivot)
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

        yield ("partition", low, high, i + 1)

        return i + 1

    def divide(low, high):
        if low < high:
            pivot_index = yield from partition(low, high)

            yield ("mark_sorted", pivot_index)

            yield from divide(low, pivot_index - 1)
            yield from divide(pivot_index + 1, high)

    if n > 0:
        yield from divide(0, n - 1)

    yield ("done", arr)

##Heap sort
def heap_sort(arr, counters):
    arr = arr.copy()
    n = len(arr)

    counters.setdefault("comparisons", 0)
    counters.setdefault("swaps", 0)

    def heapify(size, root):
        largest = root
        left = 2 * root + 1
        right = 2 * root + 2

        if left < size:
            counters["comparisons"] += 1
            yield ("compare", root, left, largest, "left", size)
            if arr[left] > arr[largest]:
                largest = left

        if right < size:
            counters["comparisons"] += 1
            yield ("compare", largest, right)

            if arr[right] > arr[largest]:
                largest = right

        if largest != root:
            arr[root], arr[largest] = arr[largest], arr[root]
            counters["swaps"] += 1

            yield ("heap_swap", root, largest, size)
            yield from heapify(size, largest)

    # Build Max Heap
    yield ("heap_build", n)

    for i in range(n // 2 - 1, -1, -1):
        yield ("heapify_start", i,n)
        yield from heapify(n, i)

    # Extract maximum elements
    for i in range(n - 1, 0, -1):
        arr[0], arr[i] = arr[i], arr[0]
        counters["swaps"] += 1

        yield ("extract", 0, i,arr[i])
        yield ("mark_sorted", i)

        yield ("heapify_start", 0,i)
        yield from heapify(i, 0)

    if n > 0:
        yield ("mark_sorted", 0)

    yield ("done", arr)