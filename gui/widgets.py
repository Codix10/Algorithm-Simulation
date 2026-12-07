"""Shared Tkinter widgets and animation playback controller for SortingView and GraphView."""

import tkinter as tk
from tkinter import ttk


class PlaybackController:
    """Drives step-by-step generator playback using non-blocking Tkinter after() scheduling."""

    def __init__(self, tk_root, on_step, on_finish=None, default_delay_ms=200):
        self._root = tk_root
        self._on_step = on_step
        self._on_finish = on_finish
        self._delay = max(1, int(default_delay_ms))
        self._generator = None
        self._after_id = None
        self._playing = False
        self._finished = False

    @property
    def is_playing(self):
        return self._playing

    @property
    def is_loaded(self):
        return self._generator is not None

    @property
    def is_finished(self):
        return self._finished

    def load(self, generator):
        """Stop any active playback and load a fresh step generator."""
        self.reset()
        self._generator = generator
        self._finished = False

    def play(self):
        """Start or resume animated playback."""
        if self._generator is None or self._finished or self._playing:
            return
        self._playing = True
        if self._after_id is None:
            self._after_id = self._root.after(1, self._tick)

    def pause(self):
        """Pause animated playback without discarding current progress."""
        self._playing = False
        self._cancel_pending()

    def step(self):
        """Advance playback by exactly one generator event."""
        if self._playing:
            self.pause()
        if self._generator is not None and not self._finished:
            self._advance_one()

    def set_delay(self, ms):
        """Set per-step delay in milliseconds (minimum 1 ms)."""
        self._delay = max(1, int(float(ms)))

    def reset(self):
        """Cancel any pending after() call and clear the active generator."""
        self._playing = False
        self._finished = False
        self._generator = None
        self._cancel_pending()

    def _cancel_pending(self):
        if self._after_id is not None:
            try:
                self._root.after_cancel(self._after_id)
            except tk.TclError:
                pass
            self._after_id = None

    def _tick(self):
        self._after_id = None
        if not self._playing or self._finished or self._generator is None:
            return
        self._advance_one()
        if self._playing and not self._finished and self._generator is not None:
            self._after_id = self._root.after(self._delay, self._tick)

    def _advance_one(self):
        if self._generator is None or self._finished:
            return
        try:
            event = next(self._generator)
        except StopIteration:
            self._finished = True
            self._playing = False
            if self._on_finish is not None:
                self._on_finish()
            return

        if self._on_step is not None:
            self._on_step(event)

        if isinstance(event, tuple) and event and event[0] == "done":
            self._finished = True
            self._playing = False
            if self._on_finish is not None:
                self._on_finish()


class InfoPanel(ttk.Frame):
    """Shared panel displaying complexity, problem class, live counters, and measured runtime."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, padding=8, **kwargs)
        self.columnconfigure(0, weight=1)

        self._complexity_vars = {
            "best": tk.StringVar(value="-"),
            "avg": tk.StringVar(value="-"),
            "worst": tk.StringVar(value="-"),
            "space": tk.StringVar(value="-"),
            "class": tk.StringVar(value="-"),
        }
        self._time_var = tk.StringVar(value="-")
        self._counter_rows = []

        self._build_ui()

    def _build_ui(self):
        # Complexity & problem class section
        comp_frame = ttk.LabelFrame(self, text="Complexity & Class", padding=8)
        comp_frame.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        comp_frame.columnconfigure(1, weight=1)

        fields = [
            ("Best Time:", "best"),
            ("Average Time:", "avg"),
            ("Worst Time:", "worst"),
            ("Space:", "space"),
            ("Problem Class:", "class"),
        ]
        self._class_label = None
        for row_idx, (label_text, key) in enumerate(fields):
            ttk.Label(comp_frame, text=label_text, font=("TkDefaultFont", 9, "bold")).grid(
                row=row_idx, column=0, sticky="w", padx=(0, 8), pady=2
            )
            lbl = ttk.Label(comp_frame, textvariable=self._complexity_vars[key])
            lbl.grid(row=row_idx, column=1, sticky="w", pady=2)
            if key == "class":
                self._class_label = lbl

        # Measured runtime section
        time_frame = ttk.LabelFrame(self, text="Measured Runtime (No Animation)", padding=8)
        time_frame.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        time_frame.columnconfigure(1, weight=1)

        ttk.Label(time_frame, text="Avg Time:", font=("TkDefaultFont", 9, "bold")).grid(
            row=0, column=0, sticky="w", padx=(0, 8)
        )
        ttk.Label(time_frame, textvariable=self._time_var).grid(row=0, column=1, sticky="w")

        # Counters section
        self._counters_frame = ttk.LabelFrame(self, text="Operation Counters", padding=8)
        self._counters_frame.grid(row=2, column=0, sticky="nsew")
        self._counters_frame.columnconfigure(1, weight=1)
        self._placeholder_label = ttk.Label(self._counters_frame, text="No run yet", foreground="#64748b")
        self._placeholder_label.grid(row=0, column=0, columnspan=2, sticky="w")

    def show_info(self, info_dict):
        """Display best/avg/worst time, space complexity, and P/NP class."""
        info = info_dict or {}
        for key, var in self._complexity_vars.items():
            var.set(str(info.get(key, "-")))

        cls_text = str(info.get("class", "-"))
        if self._class_label is not None:
            if cls_text.upper().startswith("NP"):
                self._class_label.configure(foreground="#b91c1c", font=("TkDefaultFont", 9, "bold"))
            elif cls_text.upper() == "P":
                self._class_label.configure(foreground="#15803d", font=("TkDefaultFont", 9, "bold"))
            else:
                self._class_label.configure(foreground="", font=("TkDefaultFont", 9))

    def update_counters(self, counters):
        """Render current operation counters cleanly."""
        for widget in self._counters_frame.winfo_children():
            widget.destroy()

        if not counters:
            ttk.Label(self._counters_frame, text="No counters", foreground="#64748b").grid(
                row=0, column=0, columnspan=2, sticky="w"
            )
            return

        for row_idx, (key, value) in enumerate(counters.items()):
            pretty_key = key.replace("_", " ").title() + ":"
            ttk.Label(
                self._counters_frame,
                text=pretty_key,
                font=("TkDefaultFont", 9, "bold"),
            ).grid(row=row_idx, column=0, sticky="w", padx=(0, 8), pady=2)
            ttk.Label(self._counters_frame, text=str(value)).grid(
                row=row_idx, column=1, sticky="w", pady=2
            )

    def show_time(self, seconds_text):
        """Display the measured runtime string (or numeric seconds)."""
        if isinstance(seconds_text, (int, float)) and not isinstance(seconds_text, bool):
            self._time_var.set(f"{seconds_text:.6f} s")
        else:
            self._time_var.set(str(seconds_text))

    def clear_run_stats(self):
        """Reset runtime and counter displays while keeping complexity metadata."""
        self._time_var.set("-")
        self.update_counters({})
