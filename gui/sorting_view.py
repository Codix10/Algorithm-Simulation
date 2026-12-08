
"""Tkinter SortingView for visualizing six sorting algorithms."""

import os
import sys
import time
import tkinter as tk
from tkinter import ttk, messagebox

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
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

        self.playing = False
        self.after_id = None
        self.delay_ms = 220
        self.execution_ms = None

        self.algorithm_var = tk.StringVar(value="Bubble Sort")
        self.size_var = tk.StringVar(value="20")
        self.array_type_var = tk.StringVar(value="Random")
        self.custom_array_var = tk.StringVar(value="")
        self.speed_var = tk.DoubleVar(value=220)

        self.status_var = tk.StringVar(
            value="Generate an array, then run a sorting algorithm."
        )

        self.comparison_var = tk.StringVar(value="Comparisons: 0")
        self.swap_var = tk.StringVar(value="Swaps: 0")
        self.write_var = tk.StringVar(value="Writes: 0")
        self.runtime_var = tk.StringVar(value="Runtime: 0 ms")

        self._build_ui()
        self._show_algorithm_info()
        self.generate_array()

    # ---------------------------------------------------------
    # UI
    # ---------------------------------------------------------

    def _build_ui(self):

        controls = ttk.Frame(self, width=260)
        controls.grid(row=0, column=0, sticky="ns", padx=(0, 10))
        controls.columnconfigure(0, weight=1)

        array_box = ttk.LabelFrame(
            controls, text="Array Input", padding=8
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
            values=(
                "Random",
                "Reversed",
                "Nearly Sorted",
                "Custom"
            ),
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
            row=3, column=0, columnspan=2,
            sticky="ew", pady=8
        )

        algo_box = ttk.LabelFrame(
            controls, text="Sorting Algorithm", padding=8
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

        playback = ttk.LabelFrame(
            controls, text="Playback Controls", padding=8
        )
        playback.grid(row=2, column=0, sticky="ew", pady=5)

        ttk.Button(
            playback, text="Play", command=self.play
        ).pack(fill="x", pady=2)

        ttk.Button(
            playback, text="Pause", command=self.pause
        ).pack(fill="x", pady=2)

        ttk.Button(
            playback, text="Step", command=self.step
        ).pack(fill="x", pady=2)

        ttk.Button(
            playback, text="Reset", command=self.reset
        ).pack(fill="x", pady=2)

        ttk.Label(
            playback, text="Animation Speed"
        ).pack(pady=5)

        ttk.Scale(
            playback,
            from_=50,
            to=600,
            variable=self.speed_var,
            command=self._change_speed
        ).pack(fill="x")

        info_box = ttk.LabelFrame(
            controls, text="Algorithm Information", padding=8
        )
        info_box.grid(row=3, column=0, sticky="ew", pady=5)

        self.info_text = tk.Text(
            info_box,
            height=12,
            width=29,
            wrap="word",
            state="disabled"
        )
        self.info_text.pack(fill="both", expand=True)

        stats_box = ttk.LabelFrame(
            controls, text="Performance Statistics", padding=8
        )
        stats_box.grid(row=4, column=0, sticky="ew", pady=5)

        ttk.Label(
            stats_box, textvariable=self.comparison_var
        ).pack(anchor="w")

        ttk.Label(
            stats_box, textvariable=self.swap_var
        ).pack(anchor="w")

        ttk.Label(
            stats_box, textvariable=self.write_var
        ).pack(anchor="w")

        ttk.Label(
            stats_box, textvariable=self.runtime_var
        ).pack(anchor="w")

        visual_frame = ttk.Frame(self)
        visual_frame.grid(
            row=0, column=1, sticky="nsew"
        )

        visual_frame.columnconfigure(0, weight=1)
        visual_frame.rowconfigure(0, weight=1)

        self.canvas = tk.Canvas(
            visual_frame,
            background="white",
            highlightthickness=1,
            highlightbackground="gray"
        )

        self.canvas.grid(
            row=0, column=0, sticky="nsew"
        )

        ttk.Label(
            visual_frame,
            textvariable=self.status_var
        ).grid(
            row=1, column=0, sticky="w", pady=8
        )

        self.canvas.bind(
            "<Configure>",
            lambda event: self.draw_array()
        )

    # ---------------------------------------------------------
    # Array Generation
    # ---------------------------------------------------------

    def generate_array(self):

        self.pause()

        try:

            array_type = self.array_type_var.get()

            if array_type == "Random":

                size = int(self.size_var.get())

                if size < 1 or size > 100:
                    raise ValueError(
                        "Array size must be between 1 and 100."
                    )

                arr = generate_random_array(size)

            elif array_type == "Reversed":

                size = int(self.size_var.get())

                if size < 1 or size > 100:
                    raise ValueError(
                        "Array size must be between 1 and 100."
                    )

                arr = generate_reversed_array(size)

            elif array_type == "Nearly Sorted":

                size = int(self.size_var.get())

                if size < 1 or size > 100:
                    raise ValueError(
                        "Array size must be between 1 and 100."
                    )

                arr = generate_nearly_sorted_array(size)

            else:

                arr = parse_user_array(
                    self.custom_array_var.get()
                )

                if not arr:
                    raise ValueError(
                        "Please enter some array values."
                    )

                if len(arr) > 100:
                    raise ValueError(
                        "Maximum array size is 100."
                    )

            self.original_array = arr[:]
            self.display_array = arr[:]

            self.events = []
            self.event_index = 0
            self.sorted_indices = set()
            self.active_indices = ()

            self.execution_ms = None

            self._reset_statistics()
            self.draw_array()

            self.status_var.set(
                "New array generated successfully."
            )

        except (ValueError, TypeError) as error:

            messagebox.showerror(
                "Invalid Input", str(error)
            )

    # ---------------------------------------------------------
    # Algorithm Information
    # ---------------------------------------------------------

    def _show_algorithm_info(self):

        name = self.algorithm_var.get()

        info = SORTING_INFO.get(name, {})

        text = (
            f"Algorithm: {name}\n\n"
            f"Description:\n"
            f"{info.get('Description', 'Not available')}\n\n"
            f"Best Case: {info.get('Best', 'N/A')}\n\n"
            f"Average Case: {info.get('Average', 'N/A')}\n\n"
            f"Worst Case: {info.get('Worst', 'N/A')}\n\n"
            f"Space Complexity: {info.get('Space', 'N/A')}"
        )

        self.info_text.config(state="normal")
        self.info_text.delete("1.0", tk.END)
        self.info_text.insert("1.0", text)
        self.info_text.config(state="disabled")

    # ---------------------------------------------------------
    # Run Algorithm
    # ---------------------------------------------------------

    def run_algorithm(self):

        self.pause()

        if not self.original_array:
            messagebox.showwarning(
                "Warning", "Generate an array first."
            )
            return

        name = self.algorithm_var.get()

        algorithm = ALGORITHMS[name]

        counters = {
            "comparisons": 0,
            "swaps": 0,
            "writes": 0
        }

        start_time = time.perf_counter()

        generator = algorithm(
            self.original_array[:], counters
        )

        self.events = list(generator)

        end_time = time.perf_counter()

        self.execution_ms = (
            end_time - start_time
        ) * 1000

        self.event_index = 0

        self.display_array = self.original_array[:]

        self.sorted_indices = set()
        self.active_indices = ()

        self._update_statistics(counters)

        self.draw_array()

        self.status_var.set(
            f"{name} ready. Press Play or Step."
        )

    # ---------------------------------------------------------
    # Statistics
    # ---------------------------------------------------------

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

    # ---------------------------------------------------------
    # Playback
    # ---------------------------------------------------------

    def play(self):

        if not self.events:
            self.run_algorithm()

        if not self.events:
            return

        if self.event_index >= len(self.events):
            self.reset()

        self.playing = True
        self._play_next()

    def _play_next(self):

        if not self.playing:
            return

        if self.event_index >= len(self.events):

            self.playing = False

            self.status_var.set(
                "Sorting completed successfully!"
            )

            return

        self._process_next_event()

        self.after_id = self.after(
            self.delay_ms,
            self._play_next
        )

    def pause(self):

        self.playing = False

        if self.after_id is not None:

            self.after_cancel(self.after_id)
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
        self.sorted_indices = set()
        self.active_indices = ()

        self.draw_array()

        self.status_var.set(
            "Animation reset."
        )

    # ---------------------------------------------------------
    # Event Processing
    # ---------------------------------------------------------

    def _process_next_event(self):

        if self.event_index >= len(self.events):
            return

        event = self.events[self.event_index]

        self.event_index += 1

        event_type = event[0]

        if event_type == "compare":

            self.active_indices = (
                event[1], event[2]
            )

        elif event_type == "swap":

            i, j = event[1], event[2]

            self.display_array[i], self.display_array[j] = (
                self.display_array[j],
                self.display_array[i]
            )

            self.active_indices = (i, j)

        elif event_type == "overwrite":

            index, value = event[1], event[2]

            self.display_array[index] = value

            self.active_indices = (index,)

        elif event_type == "mark_sorted":

            self.sorted_indices.add(event[1])

            self.active_indices = ()

        elif event_type == "done":

            self.display_array = event[1][:]

            self.sorted_indices = set(
                range(len(self.display_array))
            )

            self.active_indices = ()

        self.draw_array()

        self.status_var.set(
            f"Animation step: {self.event_index}/{len(self.events)}"
        )

        if self.event_index >= len(self.events):

            self.status_var.set(
                "Sorting completed successfully!"
            )

    # ---------------------------------------------------------
    # Speed
    # ---------------------------------------------------------

    def _change_speed(self, value):

        self.delay_ms = int(float(value))

    # ---------------------------------------------------------
    # Drawing Array
    # ---------------------------------------------------------

    def draw_array(self):

        if not hasattr(self, "canvas"):
            return

        self.canvas.delete("all")

        if not self.display_array:
            return

        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()

        if width < 100 or height < 100:
            return

        arr = self.display_array

        max_value = max(arr)
        min_value = min(arr)

        value_range = max_value - min_value

        if value_range == 0:
            value_range = 1

        count = len(arr)

        bar_width = width / count

        for index, value in enumerate(arr):

            bar_height = (
                (value - min_value + 1)
                / (value_range + 1)
            ) * (height - 70)

            x1 = index * bar_width + 2
            x2 = (index + 1) * bar_width - 2

            y1 = height - bar_height - 35
            y2 = height - 30

            if index in self.sorted_indices:

                color = "green"

            elif index in self.active_indices:

                color = "orange"

            else:

                color = "steelblue"

            self.canvas.create_rectangle(
                x1, y1, x2, y2,
                fill=color,
                outline="black"
            )

            if count <= 30:

                self.canvas.create_text(
                    (x1 + x2) / 2,
                    y1 - 10,
                    text=str(value),
                    font=("Arial", 8)
                )


# ---------------------------------------------------------
# Standalone Application
# ---------------------------------------------------------

if __name__ == "__main__":

    root = tk.Tk()

    root.title("Sorting Algorithm Visualizer")

    root.geometry("1200x750")

    app = SortingView(root)

    app.pack(fill="both", expand=True)

    root.mainloop()
