"""Tkinter Sorting Visualizer for six sorting algorithms."""

import os
import sys
import time
import tkinter as tk
from tkinter import ttk, messagebox

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from algorithms.sorting import (
    SORTING_INFO,
    bubble_sort,
    selection_sort,
    insertion_sort,
    merge_sort,
    quick_sort,
    heap_sort,
)

from array_generator import (
    generate_random_array,
    generate_reversed_array,
    generate_nearly_sorted_array,
    parse_user_array,
)


ALGORITHMS = {
    "Bubble Sort": bubble_sort,
    "Selection Sort": selection_sort,
    "Insertion Sort": insertion_sort,
    "Merge Sort": merge_sort,
    "Quick Sort": quick_sort,
    "Heap Sort": heap_sort,
}


class SortingView(ttk.Frame):

    def __init__(self, parent, **kwargs):
        super().__init__(parent, padding=10, **kwargs)

        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        self.original_array = []
        self.display_array = []

        self.events = []
        self.event_index = 0

        self.sorted_indices = set()
        self.active_indices = ()

        self.current_key = None

        self.visual_range = None
        self.visual_mid = None

        self.pivot_index = None
        self.pivot_value = None
        self.quick_low = None
        self.quick_high = None

        self.heap_size = None
        self.heap_root = None

        self.scan_index = None
        self.scan_min = None

        self.merge_divisions = []
        self.merge_completed = set()

        self.playing = False
        self.after_id = None

        self.delay_ms = 220
        self.execution_ms = 0

        self.algorithm_var = tk.StringVar(value="Bubble Sort")
        self.size_var = tk.StringVar(value="20")
        self.array_type_var = tk.StringVar(value="Random")
        self.custom_array_var = tk.StringVar(value="")
        self.speed_var = tk.DoubleVar(value=220)

        self.operation_text = tk.StringVar(value="Ready to sort")
        self.status_var = tk.StringVar(
            value="Generate an array, then run sorting."
        )

        self.comparison_var = tk.StringVar(value="Comparisons: 0")
        self.swap_var = tk.StringVar(value="Swaps: 0")
        self.write_var = tk.StringVar(value="Writes: 0")
        self.runtime_var = tk.StringVar(value="Runtime: 0 ms")

        self._build_ui()

        self.algorithm_var.trace_add(
            "write",
            lambda *_: self._show_algorithm_info()
        )

        self._show_algorithm_info()
        self.generate_array()

    # =====================================================
    # USER INTERFACE
    # =====================================================

    def _build_ui(self):

        controls = ttk.Frame(self, width=270)
        controls.grid(row=0, column=0, sticky="ns", padx=(0, 10))
        controls.grid_propagate(False)
        controls.columnconfigure(0, weight=1)

        # ARRAY INPUT

        array_box = ttk.LabelFrame(
            controls,
            text="Array Input",
            padding=8
        )
        array_box.grid(row=0, column=0, sticky="ew", pady=5)

        ttk.Label(array_box, text="Array Size:").grid(
            row=0, column=0, sticky="w"
        )

        ttk.Spinbox(
            array_box,
            from_=1,
            to=100,
            textvariable=self.size_var,
            width=10
        ).grid(row=0, column=1, padx=5)

        ttk.Label(array_box, text="Array Type:").grid(
            row=1, column=0, sticky="w", pady=5
        )

        ttk.Combobox(
            array_box,
            textvariable=self.array_type_var,
            values=[
                "Random",
                "Reversed",
                "Nearly Sorted",
                "Custom"
            ],
            state="readonly"
        ).grid(row=1, column=1, padx=5)

        ttk.Label(array_box, text="Custom Values:").grid(
            row=2, column=0, sticky="w", pady=5
        )

        ttk.Entry(
            array_box,
            textvariable=self.custom_array_var,
            width=18
        ).grid(row=2, column=1, padx=5)

        ttk.Button(
            array_box,
            text="Generate Array",
            command=self.generate_array
        ).grid(
            row=3,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=8
        )

        # ALGORITHM

        algo_box = ttk.LabelFrame(
            controls,
            text="Sorting Algorithm",
            padding=8
        )
        algo_box.grid(row=1, column=0, sticky="ew", pady=5)

        ttk.Combobox(
            algo_box,
            textvariable=self.algorithm_var,
            values=list(ALGORITHMS.keys()),
            state="readonly"
        ).pack(fill="x", pady=5)

        ttk.Button(
            algo_box,
            text="Run Sorting",
            command=self.run_algorithm
        ).pack(fill="x", pady=5)

        # PLAYBACK

        playback = ttk.LabelFrame(
            controls,
            text="Playback Controls",
            padding=8
        )
        playback.grid(row=2, column=0, sticky="ew", pady=5)

        ttk.Button(
            playback,
            text="Play",
            command=self.play
        ).pack(fill="x", pady=2)

        ttk.Button(
            playback,
            text="Pause",
            command=self.pause
        ).pack(fill="x", pady=2)

        ttk.Button(
            playback,
            text="Step",
            command=self.step
        ).pack(fill="x", pady=2)

        ttk.Button(
            playback,
            text="Reset",
            command=self.reset
        ).pack(fill="x", pady=2)

        ttk.Label(
            playback,
            text="Animation Speed"
        ).pack(pady=5)

        ttk.Scale(
            playback,
            from_=50,
            to=600,
            variable=self.speed_var,
            command=self._change_speed
        ).pack(fill="x")

        # ALGORITHM INFORMATION

        info_box = ttk.LabelFrame(
            controls,
            text="Algorithm Information",
            padding=8
        )
        info_box.grid(row=3, column=0, sticky="ew", pady=5)

        self.info_text = tk.Text(
            info_box,
            height=13,
            width=30,
            wrap="word",
            state="disabled"
        )
        self.info_text.pack(fill="both", expand=True)

        # STATISTICS

        stats_box = ttk.LabelFrame(
            controls,
            text="Performance Statistics",
            padding=8
        )
        stats_box.grid(row=4, column=0, sticky="ew", pady=5)

        for variable in (
            self.comparison_var,
            self.swap_var,
            self.write_var,
            self.runtime_var
        ):
            ttk.Label(
                stats_box,
                textvariable=variable
            ).pack(anchor="w")

        # VISUALIZATION

        visual_frame = ttk.Frame(self)
        visual_frame.grid(row=0, column=1, sticky="nsew")

        visual_frame.columnconfigure(0, weight=1)
        visual_frame.rowconfigure(0, weight=1)

        self.canvas = tk.Canvas(
            visual_frame,
            background="white",
            highlightthickness=1,
            highlightbackground="gray"
        )
        self.canvas.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        ttk.Label(
            visual_frame,
            textvariable=self.operation_text,
            font=("Arial", 12, "bold")
        ).grid(row=1, column=0, sticky="w", pady=8)

        ttk.Label(
            visual_frame,
            textvariable=self.status_var
        ).grid(row=2, column=0, sticky="w", pady=5)

        ttk.Label(
            visual_frame,
            text="Blue: Unprocessed | Orange: Active | Green: Sorted"
        ).grid(row=3, column=0, sticky="w", pady=5)

        self.canvas.bind(
            "<Configure>",
            lambda event: self.draw_array()
        )

    # =====================================================
    # RESET VISUAL STATE
    # =====================================================

    def _clear_visual_state(self):

        self.sorted_indices = set()
        self.active_indices = ()

        self.current_key = None

        self.visual_range = None
        self.visual_mid = None

        self.pivot_index = None
        self.pivot_value = None
        self.quick_low = None
        self.quick_high = None

        self.heap_size = None
        self.heap_root = None

        self.scan_index = None
        self.scan_min = None

        self.merge_divisions = []
        self.merge_completed = set()

    # =====================================================
    # ARRAY GENERATION
    # =====================================================

    def generate_array(self):

        self.pause()

        try:

            array_type = self.array_type_var.get()

            if array_type == "Custom":

                arr = parse_user_array(
                    self.custom_array_var.get()
                )

                if not arr:
                    raise ValueError(
                        "Please enter array values."
                    )

                if len(arr) > 100:
                    raise ValueError(
                        "Maximum array size is 100."
                    )

            else:

                size = int(self.size_var.get())

                if size < 1 or size > 100:
                    raise ValueError(
                        "Array size must be between 1 and 100."
                    )

                if array_type == "Random":
                    arr = generate_random_array(size)

                elif array_type == "Reversed":
                    arr = generate_reversed_array(size)

                elif array_type == "Nearly Sorted":
                    arr = generate_nearly_sorted_array(size)

                else:
                    raise ValueError("Invalid array type.")

            self.original_array = arr[:]
            self.display_array = arr[:]

            self.events = []
            self.event_index = 0

            self.execution_ms = 0

            self._clear_visual_state()
            self._reset_statistics()

            self.operation_text.set("Ready to sort")
            self.status_var.set("New array generated successfully.")

            self._show_algorithm_info()
            self.draw_array()

        except (ValueError, TypeError) as error:

            messagebox.showerror(
                "Invalid Input",
                str(error)
            )

    # =====================================================
    # ARRAY PATTERN DETECTION
    # =====================================================

    def detect_array_pattern(self, arr):

        n = len(arr)

        if n <= 1:
            return "Already Sorted"

        ascending = all(
            arr[i] <= arr[i + 1]
            for i in range(n - 1)
        )

        descending = all(
            arr[i] >= arr[i + 1]
            for i in range(n - 1)
        )

        if ascending:
            return "Already Sorted"

        if descending:
            return "Reverse Sorted"

        disorder_count = sum(
            1
            for i in range(n - 1)
            if arr[i] > arr[i + 1]
        )

        if disorder_count <= max(1, n // 10):
            return "Nearly Sorted"

        return "Random"

    # =====================================================
    # ALGORITHM INFORMATION
    # =====================================================

    def _show_algorithm_info(self):

        name = self.algorithm_var.get()
        info = SORTING_INFO.get(name, {})

        pattern = self.detect_array_pattern(
            self.original_array
        )

        n = len(self.original_array)

        if name in ("Bubble Sort", "Insertion Sort"):

            if pattern == "Already Sorted":
                expected_case = "Best Case"
            elif pattern == "Reverse Sorted":
                expected_case = "Worst Case"
            else:
                expected_case = "Average Case"

        elif name == "Quick Sort":

            if pattern in ("Already Sorted", "Reverse Sorted"):
                expected_case = "Potential Worst Case"
            else:
                expected_case = "Average Case"

        else:
            expected_case = "Algorithm-dependent"

        information = (
            f"Algorithm: {name}\n\n"
            f"Description:\n"
            f"{info.get('Description', 'Not available')}\n\n"
            f"Array Size: {n}\n"
            f"Input Pattern: {pattern}\n\n"
            f"Expected Case: {expected_case}\n\n"
            f"Best Case: {info.get('Best', 'N/A')}\n"
            f"Average Case: {info.get('Average', 'N/A')}\n"
            f"Worst Case: {info.get('Worst', 'N/A')}\n\n"
            f"Space Complexity: {info.get('Space', 'N/A')}\n\n"
            "Complexity Class: P (Polynomial Time)"
        )

        self.info_text.config(state="normal")
        self.info_text.delete("1.0", tk.END)
        self.info_text.insert("1.0", information)
        self.info_text.config(state="disabled")

    # =====================================================
    # RUN ALGORITHM
    # =====================================================

    def run_algorithm(self):

        self.pause()

        if not self.original_array:
            messagebox.showwarning(
                "Warning",
                "Generate an array first."
            )
            return

        name = self.algorithm_var.get()
        algorithm = ALGORITHMS[name]

        counters = {
            "comparisons": 0,
            "swaps": 0,
            "writes": 0
        }

        try:

            start_time = time.perf_counter()

            generator = algorithm(
                self.original_array[:],
                counters
            )

            self.events = list(generator)

            end_time = time.perf_counter()

        except Exception as error:

            messagebox.showerror(
                "Sorting Error",
                str(error)
            )

            self.events = []
            return

        self.execution_ms = (
            end_time - start_time
        ) * 1000

        self.event_index = 0

        self.display_array = self.original_array[:]

        self._clear_visual_state()

        self._update_statistics(counters)
        self._show_algorithm_info()

        self.operation_text.set(f"{name} is ready.")
        self.status_var.set(
            "Press Play or Step to start visualization."
        )

        self.draw_array()

    # =====================================================
    # STATISTICS
    # =====================================================

    def _reset_statistics(self):

        self.comparison_var.set("Comparisons: 0")
        self.swap_var.set("Swaps: 0")
        self.write_var.set("Writes: 0")
        self.runtime_var.set("Runtime: 0 ms")

    def _update_statistics(self, counters):

        self.comparison_var.set(
            f"Comparisons: {counters.get('comparisons', 0)}"
        )

        self.swap_var.set(
            f"Swaps: {counters.get('swaps', 0)}"
        )

        self.write_var.set(
            f"Writes: {counters.get('writes', 0)}"
        )

        self.runtime_var.set(
            f"Runtime: {self.execution_ms:.4f} ms"
        )

    # =====================================================
    # PLAYBACK
    # =====================================================

    def play(self):

        if not self.events:
            self.run_algorithm()

        if not self.events:
            return

        if self.event_index >= len(self.events):
            self.reset()

        if not self.playing:
            self.playing = True
            self._play_next()

    def _play_next(self):

        if not self.playing:
            return

        if self.event_index >= len(self.events):

            self.playing = False
            self.after_id = None

            self.status_var.set(
                "Sorting completed successfully!"
            )
            return

        self._process_next_event()

        if self.playing and self.event_index < len(self.events):

            self.after_id = self.after(
                self.delay_ms,
                self._play_next
            )

        else:

            self.playing = False
            self.after_id = None

    def pause(self):

        self.playing = False

        if self.after_id is not None:

            try:
                self.after_cancel(self.after_id)
            except tk.TclError:
                pass

            self.after_id = None

    def step(self):

        self.pause()

        if not self.events:
            self.run_algorithm()

        if self.event_index < len(self.events):
            self._process_next_event()

    def reset(self):

        self.pause()

        self.display_array = self.original_array[:]
        self.event_index = 0

        self._clear_visual_state()

        self.operation_text.set("Animation reset")
        self.status_var.set(
            "Animation reset. Press Play or Step."
        )

        self.draw_array()

    # =====================================================
    # EVENT PROCESSING
    # =====================================================

    def _process_next_event(self):

        if self.event_index >= len(self.events):
            return

        event = self.events[self.event_index]
        self.event_index += 1

        event_type = event[0]

        # -------------------------------------------------
        # BUBBLE / INSERTION / MERGE / QUICK / HEAP COMPARE
        # -------------------------------------------------

        if event_type == "compare":

            i, j = event[1], event[2]

            self.active_indices = (i, j)

            if 0 <= i < len(self.display_array) and 0 <= j < len(self.display_array):
                self.operation_text.set(
                    f"Comparing {self.display_array[i]} and {self.display_array[j]}"
                )
            else:
                self.operation_text.set("Comparing elements")

        # -------------------------------------------------
        # SWAP
        # -------------------------------------------------

        elif event_type in ("swap", "heap_swap"):

            i, j = event[1], event[2]

            if (
                0 <= i < len(self.display_array)
                and 0 <= j < len(self.display_array)
            ):

                first = self.display_array[i]
                second = self.display_array[j]

                self.display_array[i], self.display_array[j] = (
                    second,
                    first
                )

                self.active_indices = (i, j)

                self.operation_text.set(
                    f"Swapping {first} and {second}"
                )

        # -------------------------------------------------
        # OVERWRITE
        # -------------------------------------------------

        elif event_type == "overwrite":

            index = event[1]
            value = event[2]

            if 0 <= index < len(self.display_array):
                self.display_array[index] = value
                self.active_indices = (index,)

            self.operation_text.set(
                f"Writing {value} at index {index}"
            )

        # -------------------------------------------------
        # MARK SORTED
        # -------------------------------------------------

        elif event_type == "mark_sorted":

            index = event[1]

            if 0 <= index < len(self.display_array):
                self.sorted_indices.add(index)

            self.active_indices = ()

            self.operation_text.set(
                f"Index {index} is now sorted"
            )

        # -------------------------------------------------
        # BUBBLE SORT PASSES
        # -------------------------------------------------

        elif event_type == "pass_start":

            self.active_indices = ()

            self.operation_text.set(
                "Starting a new sorting pass"
            )

        elif event_type == "pass_end":

            self.active_indices = ()

            self.operation_text.set(
                "Sorting pass completed"
            )

        # -------------------------------------------------
        # SELECTION SORT
        # -------------------------------------------------

        elif event_type == "select_min":

            index = event[1]

            self.scan_min = index
            self.active_indices = (index,)

            self.operation_text.set(
                f"Current minimum: {self.display_array[index]}"
            )

        elif event_type == "scan":

            i, j, min_index = event[1:4]

            self.scan_index = j
            self.scan_min = min_index

            self.active_indices = (j, min_index)

            self.operation_text.set(
                f"Scanning {self.display_array[j]}; "
                f"current minimum is {self.display_array[min_index]}"
            )

        # -------------------------------------------------
        # INSERTION SORT
        # -------------------------------------------------

        elif event_type == "key":

            index = event[1]
            self.current_key = event[2]

            self.active_indices = (index,)

            self.operation_text.set(
                f"Selected key: {self.current_key}"
            )

        elif event_type == "shift":

            source, destination = event[1], event[2]

            if (
                0 <= source < len(self.display_array)
                and 0 <= destination < len(self.display_array)
            ):

                self.display_array[destination] = (
                    self.display_array[source]
                )

                self.active_indices = (
                    source,
                    destination
                )

            self.operation_text.set(
                f"Shifting element to index {destination}"
            )

        elif event_type == "insert":

            index = event[1]

            if (
                self.current_key is not None
                and 0 <= index < len(self.display_array)
            ):

                self.display_array[index] = self.current_key

            self.active_indices = (index,)

            self.operation_text.set(
                f"Inserting key {self.current_key} at index {index}"
            )

            self.current_key = None

        # -------------------------------------------------
        # QUICK SORT
        # -------------------------------------------------

        elif event_type == "pivot":

            self.quick_low = event[1]
            self.quick_high = event[2]

            self.pivot_index = event[3]
            self.pivot_value = event[4]

            self.active_indices = (self.pivot_index,)

            self.operation_text.set(
                f"Pivot selected: {self.pivot_value}"
            )

        elif event_type == "partition":

            low, high, pivot_index = event[1:4]

            self.quick_low = low
            self.quick_high = high

            self.pivot_index = pivot_index

            self.active_indices = (pivot_index,)

            self.operation_text.set(
                f"Partition completed. Pivot is at index {pivot_index}"
            )

        # -------------------------------------------------
        # MERGE SORT
        # -------------------------------------------------

        elif event_type == "single":

            left, right, depth = event[1:4]

            self.merge_divisions.append(
                (left, left, right, depth)
            )

            self.operation_text.set(
                f"Single element at index {left}: "
                f"{self.display_array[left]}"
            )

        elif event_type == "divide":

            left, mid, right, depth = event[1:5]

            self.visual_range = (left, right)
            self.visual_mid = mid

            self.merge_divisions.append(
                (left, mid, right, depth)
            )

            self.active_indices = (
                left,
                mid,
                right
            )

            self.operation_text.set(
                f"Dividing [{left}:{mid}] and [{mid + 1}:{right}]"
            )

        elif event_type == "merge_start":

            left, mid, right, depth = event[1:5]

            self.visual_range = (left, right)
            self.visual_mid = mid

            self.active_indices = (
                left,
                mid,
                right
            )

            self.operation_text.set(
                f"Merging left [{left}:{mid}] "
                f"and right [{mid + 1}:{right}]"
            )

        elif event_type == "merge_end":

            left, right = event[1:3]

            self.visual_range = (left, right)
            self.visual_mid = None

            self.merge_completed.add((left, right))

            self.active_indices = ()

            self.operation_text.set(
                f"Merge completed for range {left} to {right}"
            )

        # -------------------------------------------------
        # HEAP SORT
        # -------------------------------------------------

        elif event_type == "heap_build":

            self.heap_size = event[1]

            self.heap_root = None
            self.active_indices = ()

            self.operation_text.set(
                "Building the Max Heap"
            )

        elif event_type == "heapify_start":

            self.heap_root = event[1]

            if len(event) > 2:
                self.heap_size = event[2]

            self.active_indices = (self.heap_root,)

            self.operation_text.set(
                f"Heapify operation at index {self.heap_root}"
            )

        elif event_type == "extract":

            root_index = event[1]
            last_index = event[2]

            if (
                0 <= root_index < len(self.display_array)
                and 0 <= last_index < len(self.display_array)
            ):

                self.display_array[root_index], self.display_array[last_index] = (
                    self.display_array[last_index],
                    self.display_array[root_index]
                )

                self.sorted_indices.add(last_index)

                self.heap_size = last_index

                self.active_indices = (
                    root_index,
                    last_index
                )

            self.operation_text.set(
                "Extracting the maximum element from the heap"
            )

        # -------------------------------------------------
        # DONE
        # -------------------------------------------------

        elif event_type == "done":

            self.display_array = event[1][:]

            self.sorted_indices = set(
                range(len(self.display_array))
            )

            self.active_indices = ()

            self.current_key = None

            self.visual_range = None
            self.visual_mid = None

            self.pivot_index = None

            self.operation_text.set(
                "All elements sorted successfully!"
            )

        self.draw_array()

        self.status_var.set(
            f"Animation Step: {self.event_index}/{len(self.events)}"
        )

        if self.event_index >= len(self.events):
            self.status_var.set(
                "Sorting completed successfully!"
            )

    # =====================================================
    # SPEED
    # =====================================================

    def _change_speed(self, value):

        self.delay_ms = int(float(value))

    # =====================================================
    # DRAW ARRAY CELLS
    # =====================================================

    def _draw_cells(
        self,
        y,
        indices,
        active=(),
        special=(),
        title=None
    ):

        if title:
            self.canvas.create_text(
                20,
                y - 25,
                anchor="w",
                text=title,
                font=("Arial", 10, "bold"),
                fill="#333333"
            )

        n = len(self.display_array)

        if n == 0:
            return

        width = self.canvas.winfo_width()
        slot = (width - 40) / n
        cell_width = min(55, max(20, slot * 0.8))

        for i in indices:

            if not 0 <= i < n:
                continue

            center_x = 20 + (i + 0.5) * slot

            x1 = center_x - cell_width / 2
            x2 = center_x + cell_width / 2

            if i in special:
                fill = "#f4a340"
            elif i in active:
                fill = "#e76f51"
            else:
                fill = "#dce8f5"

            self.canvas.create_rectangle(
                x1,
                y - 12,
                x2,
                y + 18,
                fill=fill,
                outline="#334155"
            )

            self.canvas.create_text(
                center_x,
                y + 3,
                text=str(self.display_array[i]),
                font=("Arial", 9, "bold")
            )

            self.canvas.create_text(
                center_x,
                y + 30,
                text=str(i),
                font=("Arial", 7),
                fill="gray"
            )

    # =====================================================
    # TECHNIQUE DIAGRAMS
    # =====================================================

    def _draw_technique_diagram(self, width):

        name = self.algorithm_var.get()
        values = self.display_array
        n = len(values)

        self.canvas.create_text(
            14,
            12,
            anchor="w",
            text=f"{name} - Operation View",
            font=("Arial", 11, "bold"),
            fill="#1f2937"
        )

        if not values:
            return

        # BUBBLE SORT

        if name == "Bubble Sort":

            self._draw_cells(
                68,
                range(n),
                active=self.active_indices,
                title="Compare adjacent elements and swap when necessary"
            )

            if len(self.active_indices) == 2:

                slot = (width - 40) / n

                x1 = 20 + (self.active_indices[0] + 0.5) * slot
                x2 = 20 + (self.active_indices[1] + 0.5) * slot

                self.canvas.create_line(
                    x1,
                    110,
                    x2,
                    110,
                    fill="#e76f51",
                    width=2,
                    arrow=tk.LAST
                )

        # SELECTION SORT

        elif name == "Selection Sort":

            self._draw_cells(
                68,
                range(n),
                active=(() if self.scan_index is None else (self.scan_index,)),
                special=(() if self.scan_min is None else (self.scan_min,)),
                title="Find the smallest element in the unsorted section"
            )

            self.canvas.create_text(
                20,
                125,
                anchor="w",
                text="Orange: Current minimum | Red: Current scanned element",
                font=("Arial", 9),
                fill="#475569"
            )

        # INSERTION SORT

        elif name == "Insertion Sort":

            self._draw_cells(
                68,
                range(n),
                active=self.active_indices,
                special=self.active_indices if self.current_key is not None else (),
                title="Select a key, shift larger values, then insert the key"
            )

            key_text = (
                "Key: —"
                if self.current_key is None
                else f"Key: {self.current_key}"
            )

            self.canvas.create_text(
                20,
                125,
                anchor="w",
                text=key_text,
                font=("Arial", 10, "bold"),
                fill="#b45309"
            )

        # MERGE SORT

        elif name == "Merge Sort":

            self.canvas.create_text(
                20,
                38,
                anchor="w",
                text="Divide the array into smaller parts, then merge them in sorted order.",
                font=("Arial", 9),
                fill="#475569"
            )

            if n <= 32:

                for left, mid, right, depth in self.merge_divisions[-100:]:

                    if depth > 4:
                        continue

                    y = 65 + depth * 27

                    x0 = 20 + left * (width - 40) / n
                    x1 = 20 + (right + 1) * (width - 40) / n

                    completed = (left, right) in self.merge_completed

                    outline = "#2a9d8f" if completed else "#7c3aed"

                    self.canvas.create_rectangle(
                        x0,
                        y - 10,
                        x1,
                        y + 12,
                        outline=outline,
                        width=2,
                        fill="#e8f5f2" if completed else "#f3edff"
                    )

                    label = (
                        f"{left}-{right}: "
                        f"{values[left:right + 1]}"
                    )

                    self.canvas.create_text(
                        (x0 + x1) / 2,
                        y + 1,
                        text=label,
                        font=("Arial", 7),
                        fill="#263238"
                    )

                    if left != right:

                        mid_x = 20 + (mid + 1) * (width - 40) / n

                        self.canvas.create_line(
                            mid_x,
                            y - 9,
                            mid_x,
                            y + 11,
                            fill="#7c3aed",
                            dash=(3, 2)
                        )

                if not self.merge_divisions:

                    self._draw_cells(
                        90,
                        range(n),
                        title="Original array - waiting to divide"
                    )

                self.canvas.create_text(
                    20,
                    195,
                    anchor="w",
                    text="Purple: Dividing range | Green: Merged range",
                    fill="#64748b",
                    font=("Arial", 8)
                )

            else:

                self.canvas.create_text(
                    width / 2,
                    100,
                    text="Detailed merge diagram is shown for arrays up to 32 elements.",
                    fill="#64748b"
                )

                self._draw_cells(
                    145,
                    range(n),
                    active=self.active_indices
                )

        # QUICK SORT

        elif name == "Quick Sort":

            self._draw_cells(
                68,
                range(n),
                active=self.active_indices,
                special=(() if self.pivot_index is None else (self.pivot_index,)),
                title="Choose a pivot and partition elements around it"
            )

            if self.quick_low is not None:

                self.canvas.create_text(
                    20,
                    125,
                    anchor="w",
                    text=(
                        f"Active partition: {self.quick_low} to {self.quick_high}  "
                        f"| Pivot: {self.pivot_value}"
                    ),
                    fill="#6d28d9",
                    font=("Arial", 9, "bold")
                )

        # HEAP SORT

        elif name == "Heap Sort":

            size = (
                self.heap_size
                if self.heap_size is not None
                else n
            )

            size = max(0, min(size, n))

            if size:

                levels = (size + 1).bit_length()

                y_start = 55
                gap = min(38, 115 / max(1, levels))

                coordinates = {}

                for i in range(size):

                    level = (i + 1).bit_length() - 1
                    first = (1 << level) - 1
                    position = i - first
                    count = 1 << level

                    x = width * (position + 1) / (count + 1)
                    y = y_start + level * gap

                    coordinates[i] = (x, y)

                # TREE CONNECTIONS

                for i, (x, y) in coordinates.items():

                    for child in (2 * i + 1, 2 * i + 2):

                        if child in coordinates:

                            cx, cy = coordinates[child]

                            self.canvas.create_line(
                                x,
                                y + 10,
                                cx,
                                cy - 10,
                                fill="#94a3b8",
                                width=2
                            )

                # TREE NODES

                for i, (x, y) in coordinates.items():

                    fill = (
                        "#e76f51"
                        if i in self.active_indices
                        else "#3977a8"
                    )

                    self.canvas.create_oval(
                        x - 15,
                        y - 13,
                        x + 15,
                        y + 13,
                        fill=fill,
                        outline="#1e293b"
                    )

                    self.canvas.create_text(
                        x,
                        y,
                        text=str(values[i]),
                        fill="white",
                        font=("Arial", 9, "bold")
                    )

                self.canvas.create_text(
                    20,
                    165,
                    anchor="w",
                    text=f"Max Heap | Active Heap Size: {size}",
                    fill="#475569",
                    font=("Arial", 9)
                )

    # =====================================================
    # DRAW ARRAY BARS
    # =====================================================

    def draw_array(self):

        self.canvas.delete("all")

        if not self.display_array:

            self.canvas.create_text(
                200,
                100,
                text="Generate an array to begin",
                fill="gray",
                font=("Arial", 14)
            )
            return

        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()

        if width < 100 or height < 180:
            return

        self._draw_technique_diagram(width)

        arr = self.display_array
        count = len(arr)

        min_value = min(arr)
        max_value = max(arr)

        value_range = max(
            1,
            max_value - min_value
        )

        top_margin = 205
        bottom_margin = 42

        usable_height = max(
            25,
            height - top_margin - bottom_margin
        )

        bar_width = width / count
        baseline = height - bottom_margin

        self.canvas.create_text(
            12,
            top_margin - 14,
            anchor="w",
            text="Current Array State",
            fill="#334155",
            font=("Arial", 10, "bold")
        )

        for index, value in enumerate(arr):

            bar_height = (
                (value - min_value + 1)
                / (value_range + 1)
            ) * usable_height

            x1 = index * bar_width + 2
            x2 = (index + 1) * bar_width - 2

            y1 = baseline - bar_height

            if index in self.sorted_indices:
                color = "#55a868"

            elif index in self.active_indices:
                color = "#f4a340"

            elif index == self.pivot_index:
                color = "#9467bd"

            else:
                color = "#4c78a8"

            self.canvas.create_rectangle(
                x1,
                y1,
                x2,
                baseline,
                fill=color,
                outline="#263238"
            )

            if count <= 40:

                self.canvas.create_text(
                    (x1 + x2) / 2,
                    max(top_margin, y1 - 10),
                    text=str(value),
                    font=("Arial", 8)
                )

            if count <= 25:

                self.canvas.create_text(
                    (x1 + x2) / 2,
                    baseline + 13,
                    text=str(index),
                    fill="#64748b",
                    font=("Arial", 7)
                )


# =====================================================
# STANDALONE APPLICATION
# =====================================================

if __name__ == "__main__":

    root = tk.Tk()

    root.title("Sorting Algorithm Visualizer")
    root.geometry("1200x750")
    root.minsize(900, 600)

    app = SortingView(root)
    app.pack(fill="both", expand=True)

    root.mainloop()