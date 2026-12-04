import random


def generate_random_array(size, min_value=1, max_value=100):
    """Generate an array containing random integers."""
    return [random.randint(min_value, max_value) for _ in range(size)]


def generate_reversed_array(size):
    """Generate an array in descending order."""
    return list(range(size, 0, -1))


def generate_nearly_sorted_array(size):
    """Generate a sorted array with a few randomly swapped elements."""
    arr = list(range(1, size + 1))

    if size > 1:
        swaps = max(1, size // 10)

        for _ in range(swaps):
            i = random.randint(0, size - 1)
            j = random.randint(0, size - 1)
            arr[i], arr[j] = arr[j], arr[i]

    return arr


def parse_user_array(user_input):
    """Convert comma-separated user input into a list of integers."""
    try:
        return [int(num.strip()) for num in user_input.split(",")]
    except ValueError:
        raise ValueError("Please enter valid integers separated by commas.")