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