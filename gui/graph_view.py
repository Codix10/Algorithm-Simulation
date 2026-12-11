"""Tkinter GraphView for visualizing Kruskal, Dijkstra, Floyd-Warshall, and Brute-Force TSP."""

import math
import tkinter as tk
from tkinter import ttk

from algorithms.complexity_estimator import estimate_complexity
from algorithms.graph import GRAPH_INFO, dijkstra, floyd_warshall, kruskal, tsp_bruteforce
from algorithms.path_enumeration import possible_paths
from graph_generator import (
    generate_random_graph,
    is_connected,
    parse_graph_input,
    validate_graph_params,
)
from gui.widgets import InfoPanel, PlaybackController
from timing import measure_runtime

ALGO_NAMES = ("Kruskal", "Dijkstra", "Floyd-Warshall", "Brute-Force TSP")

MAX_GRAPH_ANIM_VERTICES = 15
MAX_FW_ANIM_VERTICES = 8
MAX_TSP_ANIM_VERTICES = 8
MAX_TSP_TIMED_VERTICES = 10

COLORS = {
    "canvas_bg": "#f8fafc",
    "node_default_fill": "#e2e8f0",
    "node_default_outline": "#334155",
    "node_source_fill": "#bfdbfe",
    "node_source_outline": "#1d4ed8",
    "node_active_fill": "#fde047",
    "node_active_outline": "#a16207",
    "node_visited_fill": "#86efac",
    "node_visited_outline": "#15803d",
    "edge_default": "#94a3b8",
    "edge_accept": "#16a34a",
    "edge_reject": "#dc2626",
    "edge_active": "#2563eb",
    "edge_tour": "#f59e0b",
    "preview_edge": "#9333ea",
    "preview_node_fill": "#e9d5ff",
    "preview_node_outline": "#7e22ce",
    "cell_bg": "#ffffff",
    "cell_border": "#cbd5e1",
    "cell_header": "#e2e8f0",
    "cell_k": "#fef08a",
    "cell_ij": "#dbeafe",
    "cell_updated": "#86efac",
}


class GraphView(ttk.Frame):
    """Standalone and embeddable view for graph generation, animation, and complexity display."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, padding=10, **kwargs)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        self._graph = None
        self._active_algo = ALGO_NAMES[0]
        self._anim_counters = {}
        self._visual_mode = "graph"  # "graph" or "matrix"
        self._visual_state = {}
        self._node_positions = []

        self._v_var = tk.StringVar(value="6")
        self._e_var = tk.StringVar(value="9")
        self._directed_var = tk.BooleanVar(value=False)
        self._algo_var = tk.StringVar(value=ALGO_NAMES[0])
        self._source_var = tk.StringVar(value="0")
        self._target_var = tk.StringVar(value="All")
        self._speed_var = tk.DoubleVar(value=65.0)
        self._speed_label_var = tk.StringVar(value="220 ms/step")
        self._validation_var = tk.StringVar(value="")
        self._status_var = tk.StringVar(value="Generate a graph and select an algorithm to run.")

        self._preview_after_id = None
        self._preview_request_id = 0
        self._preview_items = []
        self._selected_preview_item = None
        self._latest_estimate = None

        self._prev_header_var = tk.StringVar(value="No graph loaded.")
        self._prev_case_vars = {
            case: {
                "formula": tk.StringVar(value="-"),
                "expression": tk.StringVar(value="-"),
                "value": tk.StringVar(value="-"),
                "reason": tk.StringVar(value=""),
            }
            for case in ("best", "average", "worst", "space")
        }
        self._prev_paths_title_var = tk.StringVar(value="Possible Paths / Tours / Trees")
        self._prev_paths_count_var = tk.StringVar(value="Generate a graph to preview.")
        self._prev_paths_note_var = tk.StringVar(value="")
        self._comparison_var = tk.StringVar(value="")

        self._playback = PlaybackController(self, self._on_step, self._on_finish, default_delay_ms=220)

        self._build_ui()
        self._on_algo_changed()
        self.generate_graph(initial=True)

    # ------------------------------------------------------------------
    # UI Construction
    # ------------------------------------------------------------------
    def _build_ui(self):
        # Left controls column
        controls = ttk.Frame(self, width=270)
        controls.grid(row=0, column=0, sticky="ns", padx=(0, 10))
        controls.columnconfigure(0, weight=1)

        # 1. Graph Input Frame
        input_frame = ttk.LabelFrame(controls, text="Graph Input", padding=8)
        input_frame.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        input_frame.columnconfigure(1, weight=1)

        ttk.Label(input_frame, text="Vertices (V):").grid(row=0, column=0, sticky="w", pady=3)
        self._v_entry = ttk.Spinbox(input_frame, from_=1, to=50, textvariable=self._v_var, width=10)
        self._v_entry.grid(row=0, column=1, sticky="ew", pady=3, padx=(6, 0))

        ttk.Label(input_frame, text="Edges (E):").grid(row=1, column=0, sticky="w", pady=3)
        self._e_entry = ttk.Spinbox(input_frame, from_=0, to=500, textvariable=self._e_var, width=10)
        self._e_entry.grid(row=1, column=1, sticky="ew", pady=3, padx=(6, 0))

        ttk.Checkbutton(
            input_frame,
            text="Directed graph",
            variable=self._directed_var,
        ).grid(row=2, column=0, columnspan=2, sticky="w", pady=(2, 6))

        btn_row = ttk.Frame(input_frame)
        btn_row.grid(row=3, column=0, columnspan=2, sticky="ew")
        btn_row.columnconfigure(0, weight=1)
        btn_row.columnconfigure(1, weight=1)
        ttk.Button(btn_row, text="Generate", command=self.generate_graph).grid(
            row=0, column=0, sticky="ew", padx=(0, 4)
        )
        ttk.Button(btn_row, text="Custom Edges...", command=self._open_custom_edges_dialog).grid(
            row=0, column=1, sticky="ew"
        )

        self._validation_label = ttk.Label(
            input_frame,
            textvariable=self._validation_var,
            wraplength=235,
            foreground="#b91c1c",
        )
        self._validation_label.grid(row=4, column=0, columnspan=2, sticky="w", pady=(6, 0))

        # 2. Algorithm Frame
        algo_frame = ttk.LabelFrame(controls, text="Algorithm", padding=8)
        algo_frame.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        algo_frame.columnconfigure(1, weight=1)

        ttk.Label(algo_frame, text="Algorithm:").grid(row=0, column=0, sticky="w", pady=3)
        self._algo_combo = ttk.Combobox(
            algo_frame,
            textvariable=self._algo_var,
            values=ALGO_NAMES,
            state="readonly",
            width=18,
        )
        self._algo_combo.grid(row=0, column=1, sticky="ew", pady=3, padx=(6, 0))
        self._algo_combo.bind("<<ComboboxSelected>>", lambda _e: self._on_algo_changed())

        ttk.Label(algo_frame, text="Source / Start:").grid(row=1, column=0, sticky="w", pady=3)
        self._source_combo = ttk.Combobox(
            algo_frame,
            textvariable=self._source_var,
            values=("0",),
            state="readonly",
            width=18,
        )
        self._source_combo.grid(row=1, column=1, sticky="ew", pady=3, padx=(6, 0))
        self._source_combo.bind("<<ComboboxSelected>>", lambda _e: self._on_source_or_target_changed())

        ttk.Label(algo_frame, text="Target (Preview):").grid(row=2, column=0, sticky="w", pady=3)
        self._target_combo = ttk.Combobox(
            algo_frame,
            textvariable=self._target_var,
            values=("All", "0"),
            state="readonly",
            width=18,
        )
        self._target_combo.grid(row=2, column=1, sticky="ew", pady=3, padx=(6, 0))
        self._target_combo.bind("<<ComboboxSelected>>", lambda _e: self._on_source_or_target_changed())

        ttk.Button(algo_frame, text="Run Algorithm", command=self.run_algorithm).grid(
            row=3, column=0, columnspan=2, sticky="ew", pady=(6, 0)
        )

        # 3. Playback Controls Frame
        play_frame = ttk.LabelFrame(controls, text="Playback Controls", padding=8)
        play_frame.grid(row=2, column=0, sticky="ew", pady=(0, 8))
        for col in range(2):
            play_frame.columnconfigure(col, weight=1)

        ttk.Button(play_frame, text="Play", command=self._playback.play).grid(
            row=0, column=0, sticky="ew", padx=(0, 4), pady=2
        )
        ttk.Button(play_frame, text="Pause", command=self._playback.pause).grid(
            row=0, column=1, sticky="ew", pady=2
        )
        ttk.Button(play_frame, text="Step", command=self._playback.step).grid(
            row=1, column=0, sticky="ew", padx=(0, 4), pady=2
        )
        ttk.Button(play_frame, text="Reset", command=self.reset_animation).grid(
            row=1, column=1, sticky="ew", pady=2
        )

        speed_header = ttk.Frame(play_frame)
        speed_header.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(6, 0))
        speed_header.columnconfigure(0, weight=1)
        ttk.Label(speed_header, text="Speed:").grid(row=0, column=0, sticky="w")
        ttk.Label(speed_header, textvariable=self._speed_label_var, foreground="#475569").grid(
            row=0, column=1, sticky="e"
        )

        self._speed_scale = ttk.Scale(
            play_frame,
            from_=1.0,
            to=100.0,
            variable=self._speed_var,
            command=self._on_speed_changed,
        )
        self._speed_scale.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(2, 0))
        self._on_speed_changed(self._speed_var.get())

        # 4. Compact Legend
        legend_frame = ttk.LabelFrame(controls, text="Color Legend", padding=8)
        legend_frame.grid(row=3, column=0, sticky="ew")
        legend_items = [
            (COLORS["edge_accept"], "Accepted / Best / Visited"),
            (COLORS["edge_reject"], "Rejected edge (Kruskal)"),
            (COLORS["node_active_fill"], "Active node / k pivot"),
            (COLORS["edge_active"], "Relaxing / Candidate tour"),
            (COLORS["preview_edge"], "Preview path / tour / tree"),
        ]
        for idx, (swatch, desc) in enumerate(legend_items):
            box = tk.Canvas(legend_frame, width=14, height=14, highlightthickness=1, highlightbackground="#64748b")
            box.create_rectangle(0, 0, 14, 14, fill=swatch, outline="")
            box.grid(row=idx, column=0, padx=(0, 6), pady=2)
            ttk.Label(legend_frame, text=desc).grid(row=idx, column=1, sticky="w", pady=2)

        # Center Canvas Column
        center = ttk.Frame(self)
        center.grid(row=0, column=1, sticky="nsew", padx=(0, 10))
        center.columnconfigure(0, weight=1)
        center.rowconfigure(1, weight=1)

        self._status_label = ttk.Label(
            center,
            textvariable=self._status_var,
            font=("TkDefaultFont", 10, "bold"),
            foreground="#0f172a",
            wraplength=560,
        )
        self._status_label.grid(row=0, column=0, sticky="ew", pady=(0, 6))

        self._canvas = tk.Canvas(
            center,
            bg=COLORS["canvas_bg"],
            width=580,
            height=480,
            highlightthickness=1,
            highlightbackground="#cbd5e1",
        )
        self._canvas.grid(row=1, column=0, sticky="nsew")
        self._canvas.bind("<Configure>", lambda _e: self._redraw())

        # Right Preview + Run Info Column
        right = ttk.Frame(self, width=380)
        right.grid(row=0, column=2, sticky="nsew")
        right.columnconfigure(0, weight=1)
        right.rowconfigure(0, weight=1)

        self._right_notebook = ttk.Notebook(right)
        self._right_notebook.grid(row=0, column=0, sticky="nsew")

        preview_tab = ttk.Frame(self._right_notebook, padding=6)
        preview_tab.columnconfigure(0, weight=1)
        preview_tab.rowconfigure(1, weight=1)
        self._right_notebook.add(preview_tab, text="Pre-Run Preview")

        self._build_complexity_preview_panel(preview_tab)
        self._build_paths_preview_panel(preview_tab)

        info_tab = ttk.Frame(self._right_notebook, padding=6)
        info_tab.columnconfigure(0, weight=1)
        self._right_notebook.add(info_tab, text="Run Info")

        self._info_panel = InfoPanel(info_tab)
        self._info_panel.grid(row=0, column=0, sticky="new")
        ttk.Label(
            info_tab,
            textvariable=self._comparison_var,
            wraplength=340,
            foreground="#1e3a8a",
            font=("TkDefaultFont", 9, "bold"),
        ).grid(row=1, column=0, sticky="ew", padx=8, pady=(6, 0))

    def _build_complexity_preview_panel(self, parent):
        comp_box = ttk.LabelFrame(parent, text="Calculated Complexity (From Graph V & E)", padding=8)
        comp_box.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        comp_box.columnconfigure(1, weight=1)
        comp_box.columnconfigure(2, weight=1)
        comp_box.columnconfigure(3, weight=1)

        ttk.Label(
            comp_box,
            textvariable=self._prev_header_var,
            wraplength=350,
            font=("TkDefaultFont", 9, "bold"),
            foreground="#0f172a",
        ).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 6))

        headers = ("Case", "Big-O", "Substituted", "Est. Ops")
        for col_idx, title in enumerate(headers):
            ttk.Label(comp_box, text=title, font=("TkDefaultFont", 8, "bold"), foreground="#475569").grid(
                row=1, column=col_idx, sticky="w", padx=(0, 6), pady=(0, 2)
            )

        row_cursor = 2
        labels = [("Best", "best"), ("Average", "average"), ("Worst", "worst"), ("Space", "space")]
        for label_text, key in labels:
            cvars = self._prev_case_vars[key]
            ttk.Label(comp_box, text=f"{label_text}:", font=("TkDefaultFont", 8, "bold")).grid(
                row=row_cursor, column=0, sticky="w", padx=(0, 6)
            )
            ttk.Label(comp_box, textvariable=cvars["formula"], font=("TkDefaultFont", 8)).grid(
                row=row_cursor, column=1, sticky="w", padx=(0, 6)
            )
            ttk.Label(comp_box, textvariable=cvars["expression"], font=("TkDefaultFont", 8)).grid(
                row=row_cursor, column=2, sticky="w", padx=(0, 6)
            )
            ttk.Label(comp_box, textvariable=cvars["value"], font=("TkDefaultFont", 8, "bold")).grid(
                row=row_cursor, column=3, sticky="w"
            )
            row_cursor += 1
            ttk.Label(
                comp_box,
                textvariable=cvars["reason"],
                wraplength=350,
                font=("TkDefaultFont", 7),
                foreground="#64748b",
            ).grid(row=row_cursor, column=0, columnspan=4, sticky="w", pady=(0, 4))
            row_cursor += 1

        ttk.Label(
            comp_box,
            text="Estimates grow with the formula; Big-O ignores constant factors.",
            wraplength=350,
            font=("TkDefaultFont", 8, "italic"),
            foreground="#475569",
        ).grid(row=row_cursor, column=0, columnspan=4, sticky="w", pady=(2, 0))
        row_cursor += 1

        ttk.Label(
            comp_box,
            textvariable=self._comparison_var,
            wraplength=350,
            font=("TkDefaultFont", 8, "bold"),
            foreground="#1e3a8a",
        ).grid(row=row_cursor, column=0, columnspan=4, sticky="w", pady=(4, 0))

    def _build_paths_preview_panel(self, parent):
        paths_box = ttk.LabelFrame(parent, text="Possible Paths Preview", padding=8)
        paths_box.grid(row=1, column=0, sticky="nsew")
        paths_box.columnconfigure(0, weight=1)
        paths_box.rowconfigure(3, weight=1)

        ttk.Label(
            paths_box,
            textvariable=self._prev_paths_title_var,
            wraplength=350,
            font=("TkDefaultFont", 9, "bold"),
        ).grid(row=0, column=0, columnspan=2, sticky="w")

        ttk.Label(
            paths_box,
            textvariable=self._prev_paths_count_var,
            wraplength=350,
            font=("TkDefaultFont", 8),
            foreground="#1e293b",
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(2, 0))

        ttk.Label(
            paths_box,
            textvariable=self._prev_paths_note_var,
            wraplength=350,
            font=("TkDefaultFont", 8),
            foreground="#64748b",
        ).grid(row=2, column=0, columnspan=2, sticky="w", pady=(0, 6))

        self._paths_tree = ttk.Treeview(
            paths_box,
            columns=("entry",),
            show="headings",
            selectmode="browse",
            height=9,
        )
        self._paths_tree.heading("entry", text="Candidate (click to highlight on canvas)")
        self._paths_tree.column("entry", width=330, minwidth=240, stretch=True)
        self._paths_tree.grid(row=3, column=0, sticky="nsew")
        self._paths_tree.bind("<<TreeviewSelect>>", self._on_preview_item_selected)

        v_scroll = ttk.Scrollbar(paths_box, orient="vertical", command=self._paths_tree.yview)
        v_scroll.grid(row=3, column=1, sticky="ns")
        h_scroll = ttk.Scrollbar(paths_box, orient="horizontal", command=self._paths_tree.xview)
        h_scroll.grid(row=4, column=0, sticky="ew")
        self._paths_tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)

        ttk.Button(paths_box, text="Clear Highlight", command=self.clear_preview_highlight).grid(
            row=5, column=0, columnspan=2, sticky="ew", pady=(6, 0)
        )

    # ------------------------------------------------------------------
    # Input Validation & Graph Generation
    # ------------------------------------------------------------------
    def validate_counts(self):
        """Parse and validate V, E, and directed inputs; display inline validation message."""
        try:
            n = int(self._v_var.get().strip())
            e = int(self._e_var.get().strip())
        except ValueError:
            self._set_validation("Vertices (V) and Edges (E) must be integers.", is_error=True)
            return None

        directed = bool(self._directed_var.get())
        try:
            validate_graph_params(n, e, directed=directed)
        except ValueError as exc:
            self._set_validation(str(exc), is_error=True)
            return None

        self._set_validation("", is_error=False)
        return n, e, directed

    def _set_validation(self, message, is_error=True):
        self._validation_var.set(message)
        self._validation_label.configure(foreground="#b91c1c" if is_error else "#15803d")

    def _set_status(self, message, color="#0f172a"):
        self._status_var.set(message)
        self._status_label.configure(foreground=color)

    def _sync_source_choices(self):
        if not self._graph or self._graph["n"] <= 0:
            self._source_combo["values"] = ("0",)
            self._source_var.set("0")
            self._target_combo["values"] = ("All", "0")
            self._target_var.set("All")
            return
        values = tuple(str(i) for i in range(self._graph["n"]))
        self._source_combo["values"] = values
        if self._source_var.get() not in values:
            self._source_var.set("0")
        self._target_combo["values"] = ("All",) + values
        if self._target_var.get() not in self._target_combo["values"]:
            self._target_var.set("All")

    def generate_graph(self, initial=False):
        """Validate V/E counts and generate a new random connected weighted graph."""
        self._playback.reset()
        parsed = self.validate_counts()
        if parsed is None:
            return

        n, e, directed = parsed
        self._graph = generate_random_graph(n, e, directed=directed, min_weight=1, max_weight=20)
        self._sync_source_choices()
        self._info_panel.clear_run_stats()
        self._visual_mode = "graph"
        self._visual_state = {}
        self.clear_preview_highlight()
        self._schedule_preview_update()
        self._redraw()

        if not initial:
            self._set_validation(f"Generated connected graph: V={n}, E={e}.", is_error=False)
        self._set_status(f"Ready: graph with V={n}, E={e} ({'directed' if directed else 'undirected'}).")

    def _open_custom_edges_dialog(self):
        """Open a lightweight dialog to enter custom edges (one 'u v w' per line)."""
        dialog = tk.Toplevel(self)
        dialog.title("Enter Custom Edges")
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()
        dialog.resizable(False, False)

        container = ttk.Frame(dialog, padding=12)
        container.pack(fill="both", expand=True)

        ttk.Label(
            container,
            text="Enter one edge per line as: u v weight (vertices 0 to V-1)",
        ).pack(anchor="w", pady=(0, 6))

        text_box = tk.Text(container, width=36, height=10)
        text_box.pack(fill="both", expand=True)
        if self._graph:
            lines = [f"{u} {v} {w}" for u, v, w in self._graph["edges"]]
            text_box.insert("1.0", "\n".join(lines))

        err_var = tk.StringVar(value="")
        ttk.Label(container, textvariable=err_var, foreground="#b91c1c").pack(anchor="w", pady=(6, 0))

        def _apply():
            try:
                n = int(self._v_var.get().strip())
            except ValueError:
                err_var.set("Vertices (V) must be an integer >= 1.")
                return

            raw_edges = []
            for idx, line in enumerate(text_box.get("1.0", "end").splitlines(), start=1):
                stripped = line.strip()
                if not stripped:
                    continue
                parts = stripped.replace(",", " ").split()
                if len(parts) != 3:
                    err_var.set(f"Line {idx}: expected 'u v weight'.")
                    return
                try:
                    u, v = int(parts[0]), int(parts[1])
                    w = int(parts[2]) if "." not in parts[2] else float(parts[2])
                except ValueError:
                    err_var.set(f"Line {idx}: invalid numbers.")
                    return
                raw_edges.append((u, v, w))

            try:
                graph = parse_graph_input(n, raw_edges, directed=bool(self._directed_var.get()))
            except ValueError as exc:
                err_var.set(str(exc))
                return

            self._playback.reset()
            self._graph = graph
            self._e_var.set(str(len(raw_edges)))
            self._sync_source_choices()
            self._info_panel.clear_run_stats()
            self._visual_mode = "graph"
            self._visual_state = {}
            self.clear_preview_highlight()
            self._schedule_preview_update()
            self._redraw()
            conn_msg = "connected" if is_connected(graph) else "disconnected"
            self._set_validation(f"Loaded custom {conn_msg} graph (V={n}, E={len(raw_edges)}).", is_error=False)
            self._set_status(f"Ready: custom {conn_msg} graph with V={n}, E={len(raw_edges)}.")
            dialog.destroy()

        btn_bar = ttk.Frame(container)
        btn_bar.pack(fill="x", pady=(8, 0))
        ttk.Button(btn_bar, text="Apply", command=_apply).pack(side="right", padx=(6, 0))
        ttk.Button(btn_bar, text="Cancel", command=dialog.destroy).pack(side="right")

    # ------------------------------------------------------------------
    # Algorithm Selection, Execution & Limits
    # ------------------------------------------------------------------
    def _on_algo_changed(self):
        algo = self._algo_var.get()
        self._active_algo = algo
        self._info_panel.show_info(GRAPH_INFO.get(algo, {}))

        uses_source = algo in ("Dijkstra", "Brute-Force TSP")
        self._source_combo.configure(state="readonly" if uses_source else "disabled")
        uses_target = algo in ("Dijkstra", "Floyd-Warshall")
        self._target_combo.configure(state="readonly" if uses_target else "disabled")
        self._schedule_preview_update()

    def _on_source_or_target_changed(self):
        self._schedule_preview_update()

    def _schedule_preview_update(self):
        self._preview_request_id += 1
        request_id = self._preview_request_id
        if self._preview_after_id is not None:
            self.after_cancel(self._preview_after_id)
        self._preview_after_id = self.after(50, lambda: self._update_preview(request_id))

    def _update_preview(self, request_id):
        if request_id != self._preview_request_id:
            return
        self._preview_after_id = None
        if self._graph is None:
            return

        algorithm = self._algo_var.get()
        source = int(self._source_var.get())
        target_value = self._target_var.get()
        target = int(target_value) if target_value != "All" else None

        estimate = estimate_complexity(algorithm, self._graph)
        self._latest_estimate = estimate
        self._prev_header_var.set(
            f"{estimate['name']} | V={estimate['V']}, E={estimate['E']} | "
            f"{estimate['graph_type']} ({estimate['density']:.0%} density) | Class: {estimate['class']}"
        )
        for case_name, case in estimate["cases"].items():
            case_vars = self._prev_case_vars[case_name]
            case_vars["formula"].set(case["formula"])
            case_vars["expression"].set(case["expression"])
            case_vars["value"].set(case["value_text"])
            case_vars["reason"].set(case["reason"])
        space = estimate["space"]
        self._prev_case_vars["space"]["formula"].set(space["formula"])
        self._prev_case_vars["space"]["expression"].set(space["expression"])
        self._prev_case_vars["space"]["value"].set(space["value_text"])
        self._prev_case_vars["space"]["reason"].set(space["reason"])
        self._comparison_var.set(
            f"{estimate['name']} uses {estimate['cases']['average']['formula']} time "
            f"and {space['formula']} space."
        )

        if algorithm not in ("Dijkstra", "Floyd-Warshall"):
            target = None
        result = possible_paths(algorithm, self._graph, source=source, target=target, limit=200)
        self._preview_items = result["items"]
        self._selected_preview_item = None
        children = self._paths_tree.get_children()
        if children:
            self._paths_tree.delete(*children)
        for index, item in enumerate(self._preview_items):
            self._paths_tree.insert("", "end", iid=str(index), values=(item["label"],))

        self._prev_paths_title_var.set(result["title"])
        total_label = f"{result['total']:,}" if result["total_exact"] else f"at least {result['total']:,}"
        self._prev_paths_count_var.set(
            f"{total_label} candidate(s); showing {len(self._preview_items)}."
        )
        self._prev_paths_note_var.set(result["note"])
        self._redraw()

    def _on_preview_item_selected(self, _event=None):
        selection = self._paths_tree.selection()
        if not selection:
            self._selected_preview_item = None
        else:
            self._selected_preview_item = self._preview_items[int(selection[0])]
        self._redraw()

    def clear_preview_highlight(self):
        selection = self._paths_tree.selection()
        if selection:
            self._paths_tree.selection_remove(*selection)
        self._selected_preview_item = None
        self._redraw()

    def _on_speed_changed(self, value):
        # Map slider 1..100 (slow..fast) to delay 1000ms..20ms
        slider_val = float(value)
        delay_ms = int(round(1000 - ((slider_val - 1.0) / 99.0) * 980))
        delay_ms = max(20, min(1000, delay_ms))
        self._playback.set_delay(delay_ms)
        self._speed_label_var.set(f"{delay_ms} ms/step")

    def reset_animation(self):
        """Stop playback and restore clean graph view without discarding the graph."""
        self._playback.reset()
        self._anim_counters = {}
        self._visual_state = {}
        self._visual_mode = "matrix" if self._algo_var.get() == "Floyd-Warshall" else "graph"
        if self._visual_mode == "matrix" and self._graph:
            self._init_matrix_state()
        self._info_panel.clear_run_stats()
        self._redraw()
        self._set_status("Reset.")

    def _edge_key(self, u, v):
        if self._graph and self._graph.get("directed", False):
            return (u, v)
        return (u, v) if u < v else (v, u)

    def _init_matrix_state(self):
        n = self._graph["n"]
        directed = self._graph.get("directed", False)
        inf = float("inf")
        matrix = [[inf] * n for _ in range(n)]
        for i in range(n):
            matrix[i][i] = 0
        for u, v, w in self._graph["edges"]:
            if w < matrix[u][v]:
                matrix[u][v] = w
            if not directed and w < matrix[v][u]:
                matrix[v][u] = w
        self._visual_state = {
            "matrix": matrix,
            "k": None,
            "i": None,
            "j": None,
            "has_negative_cycle": False,
        }

    def _init_graph_state(self, algo_name, source):
        n = self._graph["n"]
        state = {
            "algo": algo_name,
            "source": source,
            "accepted_edges": set(),
            "rejected_edges": set(),
            "active_edge": None,
            "tour_edges": set(),
            "best_tour_edges": set(),
            "active_node": None,
            "visited_nodes": set(),
            "distances": None,
            "mst_weight": 0,
            "best_cost": None,
            "best_path": None,
        }
        if algo_name == "Dijkstra":
            dists = [float("inf")] * n
            if 0 <= source < n:
                dists[source] = 0
            state["distances"] = dists
        self._visual_state = state

    def run_algorithm(self):
        """Validate limits, perform timed run, and start animation or timed-only display."""
        if self._graph is None:
            self._set_validation("Generate or load a graph first.", is_error=True)
            return

        self._playback.reset()
        algo_name = self._algo_var.get()
        self._active_algo = algo_name
        n = self._graph["n"]

        try:
            source = int(self._source_var.get())
        except ValueError:
            source = 0

        if algo_name in ("Dijkstra", "Brute-Force TSP") and (source < 0 or source >= n):
            self._set_validation(f"Source vertex must be between 0 and {n - 1}.", is_error=True)
            return

        # Enforce TSP hard limit > 10
        if algo_name == "Brute-Force TSP" and n > MAX_TSP_TIMED_VERTICES:
            self._set_validation(
                f"Brute-force TSP refused for V={n} (limit is 10 vertices; 8 animated, 9-10 timed-only).",
                is_error=True,
            )
            self._set_status(
                f"Warning: Brute-force TSP refused for V={n} (> {MAX_TSP_TIMED_VERTICES} vertices).",
                color="#b91c1c",
            )
            return

        self._set_validation("", is_error=False)
        self._info_panel.show_info(GRAPH_INFO.get(algo_name, {}))

        # Timed run (headless, separate from animation)
        try:
            if algo_name == "Kruskal":
                summary = measure_runtime(kruskal, self._graph, runs=5)
            elif algo_name == "Dijkstra":
                summary = measure_runtime(dijkstra, self._graph, source, runs=5)
            elif algo_name == "Floyd-Warshall":
                summary = measure_runtime(floyd_warshall, self._graph, runs=5)
            else:
                tsp_runs = 1 if n >= 9 else 5
                summary = measure_runtime(
                    lambda g, c: tsp_bruteforce(g, c, start=source),
                    self._graph,
                    runs=tsp_runs,
                )
        except ValueError as exc:
            self._set_validation(str(exc), is_error=True)
            self._set_status(f"Error: {exc}", color="#b91c1c")
            return

        self._info_panel.show_time(f"{summary['avg_ms']:.3f} ms ({summary['runs']}x avg)")
        timed_result = summary["result"]
        timed_counters = summary["counters"]

        # Check animation limits per README
        timed_only_reason = None
        if algo_name in ("Kruskal", "Dijkstra") and n > MAX_GRAPH_ANIM_VERTICES:
            timed_only_reason = (
                f"Timed-only mode: V={n} exceeds animation limit of {MAX_GRAPH_ANIM_VERTICES} vertices."
            )
        elif algo_name == "Floyd-Warshall" and n > MAX_FW_ANIM_VERTICES:
            timed_only_reason = (
                f"Timed-only mode: Floyd-Warshall animates up to {MAX_FW_ANIM_VERTICES} vertices; showing final matrix."
            )
        elif algo_name == "Brute-Force TSP" and n > MAX_TSP_ANIM_VERTICES:
            timed_only_reason = (
                f"Timed-only mode: TSP animates up to {MAX_TSP_ANIM_VERTICES} vertices (V={n} ran timed-only)."
            )

        if timed_only_reason:
            self._info_panel.update_counters(timed_counters)
            self._apply_final_result(algo_name, source, timed_result, prefix=timed_only_reason)
            return

        # Prepare animated run
        self._anim_counters = {"operations": 0}
        if algo_name == "Floyd-Warshall":
            self._visual_mode = "matrix"
            self._init_matrix_state()
            gen = floyd_warshall(self._graph, self._anim_counters)
        else:
            self._visual_mode = "graph"
            self._init_graph_state(algo_name, source)
            if algo_name == "Kruskal":
                gen = kruskal(self._graph, self._anim_counters)
            elif algo_name == "Dijkstra":
                gen = dijkstra(self._graph, source, self._anim_counters)
            else:
                gen = tsp_bruteforce(self._graph, self._anim_counters, start=source)

        self._info_panel.update_counters(self._anim_counters)
        self._redraw()
        self._set_status(f"Running {algo_name} animation...")
        self._playback.load(gen)
        self._playback.play()

    def _apply_final_result(self, algo_name, source, result, prefix=""):
        """Render final state immediately for timed-only runs."""
        if algo_name == "Floyd-Warshall":
            self._visual_mode = "matrix"
            self._visual_state = {
                "matrix": result["dist_matrix"],
                "k": None,
                "i": None,
                "j": None,
                "has_negative_cycle": result["has_negative_cycle"],
            }
        else:
            self._visual_mode = "graph"
            self._init_graph_state(algo_name, source)
            if algo_name == "Kruskal":
                for u, v, _ in result["mst_edges"]:
                    self._visual_state["accepted_edges"].add(self._edge_key(u, v))
                self._visual_state["mst_weight"] = result["total_weight"]
            elif algo_name == "Dijkstra":
                self._visual_state["distances"] = list(result["distances"])
                for node, d in enumerate(result["distances"]):
                    if d != float("inf"):
                        self._visual_state["visited_nodes"].add(node)
                for node, parent in enumerate(result["parents"]):
                    if parent is not None:
                        self._visual_state["accepted_edges"].add(self._edge_key(parent, node))
            elif algo_name == "Brute-Force TSP":
                path = result["path"]
                self._visual_state["best_path"] = path
                self._visual_state["best_cost"] = result["cost"]
                if path:
                    self._visual_state["best_tour_edges"] = self._path_to_edge_set(path)

        self._redraw()
        summary_text = self._format_result_summary(algo_name, result)
        full_msg = f"{prefix} | {summary_text}" if prefix else summary_text
        self._set_status(full_msg, color="#b45309" if prefix else "#15803d")

    def _path_to_edge_set(self, path):
        edges = set()
        for idx in range(len(path) - 1):
            edges.add(self._edge_key(path[idx], path[idx + 1]))
        return edges

    # ------------------------------------------------------------------
    # Step Event Handling
    # ------------------------------------------------------------------
    def _on_step(self, event):
        kind = event[0]
        algo = self._active_algo

        if kind == "accept_edge":
            _, u, v = event
            key = self._edge_key(u, v)
            self._visual_state["accepted_edges"].add(key)
            self._visual_state["active_edge"] = key
            self._set_status(f"Kruskal: accepted edge ({u}, {v}).")

        elif kind == "reject_edge":
            _, u, v = event
            key = self._edge_key(u, v)
            self._visual_state["rejected_edges"].add(key)
            self._visual_state["active_edge"] = key
            self._set_status(f"Kruskal: rejected edge ({u}, {v}) (would form cycle).")

        elif kind == "visit":
            _, node = event
            prev_active = self._visual_state.get("active_node")
            if prev_active is not None:
                self._visual_state["visited_nodes"].add(prev_active)
            self._visual_state["active_node"] = node
            self._visual_state["active_edge"] = None
            self._set_status(f"Dijkstra: visiting vertex {node}.")

        elif kind == "relax":
            _, u, v, new_dist = event
            key = self._edge_key(u, v)
            self._visual_state["active_edge"] = key
            if self._visual_state["distances"] is not None:
                self._visual_state["distances"][v] = new_dist
            self._set_status(f"Dijkstra: relaxed edge ({u}, {v}) -> dist[{v}] = {new_dist}.")

        elif kind == "update_cell":
            _, i, j, k, value = event
            self._visual_state["matrix"][i][j] = value
            self._visual_state["k"] = k
            self._visual_state["i"] = i
            self._visual_state["j"] = j
            self._set_status(f"Floyd-Warshall (k={k}): updated dist[{i}][{j}] = {value}.")

        elif kind == "try_tour":
            _, path = event
            self._visual_state["tour_edges"] = self._path_to_edge_set(path)
            self._set_status(f"TSP: trying tour {' -> '.join(map(str, path))}.")

        elif kind == "best_tour":
            _, path, cost = event
            self._visual_state["best_path"] = path
            self._visual_state["best_cost"] = cost
            self._visual_state["best_tour_edges"] = self._path_to_edge_set(path)
            self._set_status(f"TSP: new best tour ({cost}) = {' -> '.join(map(str, path))}.")

        elif kind == "done":
            _, result = event
            if algo == "Kruskal":
                self._visual_state["active_edge"] = None
                self._visual_state["mst_weight"] = result["total_weight"]
            elif algo == "Dijkstra":
                prev_active = self._visual_state.get("active_node")
                if prev_active is not None:
                    self._visual_state["visited_nodes"].add(prev_active)
                self._visual_state["active_node"] = None
                self._visual_state["active_edge"] = None
                for node, parent in enumerate(result["parents"]):
                    if parent is not None:
                        self._visual_state["accepted_edges"].add(self._edge_key(parent, node))
            elif algo == "Floyd-Warshall":
                self._visual_state["k"] = None
                self._visual_state["i"] = None
                self._visual_state["j"] = None
                self._visual_state["has_negative_cycle"] = result["has_negative_cycle"]
            elif algo == "Brute-Force TSP":
                self._visual_state["tour_edges"] = set()
                if result["path"]:
                    self._visual_state["best_tour_edges"] = self._path_to_edge_set(result["path"])

            self._set_status(self._format_result_summary(algo, result), color="#15803d")

        self._info_panel.update_counters(self._anim_counters)
        self._redraw()

    def _on_finish(self):
        pass

    def _format_result_summary(self, algo_name, result):
        if algo_name == "Kruskal":
            status = "Spanning tree found" if result["is_spanning_tree"] else "Graph disconnected (forest)"
            return f"Kruskal done: {status}, MST Total Weight = {result['total_weight']}."
        if algo_name == "Dijkstra":
            formatted = [
                f"{idx}:{'∞' if d == float('inf') else d}"
                for idx, d in enumerate(result["distances"])
            ]
            return f"Dijkstra from {result['source']} done: distances [{', '.join(formatted)}]."
        if algo_name == "Floyd-Warshall":
            if result["has_negative_cycle"]:
                return "Floyd-Warshall done: negative-weight cycle detected!"
            return "Floyd-Warshall done: all-pairs shortest-path matrix computed."
        if result["path"] is None:
            return "Brute-Force TSP done: no valid Hamiltonian tour exists."
        return f"Brute-Force TSP done: best cost = {result['cost']}, tour = {' -> '.join(map(str, result['path']))}."

    # ------------------------------------------------------------------
    # Canvas Drawing (Circular Graph & Floyd-Warshall Matrix)
    # ------------------------------------------------------------------
    def _redraw(self):
        self._canvas.delete("all")
        if self._graph is None:
            return

        if self._visual_mode == "matrix":
            self._draw_matrix()
        else:
            self._draw_circular_graph()

    def _compute_circular_positions(self, n, width, height):
        cx = width / 2.0
        cy = height / 2.0
        if n == 1:
            return [(cx, cy)]

        margin = 54 if n <= 10 else 44
        radius = max(40.0, min(width, height) / 2.0 - margin)
        positions = []
        for idx in range(n):
            angle = -math.pi / 2.0 + (2.0 * math.pi * idx) / n
            x = cx + radius * math.cos(angle)
            y = cy + radius * math.sin(angle)
            positions.append((x, y))
        return positions

    def _draw_circular_graph(self):
        n = self._graph["n"]
        if n == 0:
            return

        width = max(self._canvas.winfo_width(), 320)
        height = max(self._canvas.winfo_height(), 280)
        self._node_positions = self._compute_circular_positions(n, width, height)
        node_r = 20 if n <= 10 else (16 if n <= 15 else 11)
        directed = self._graph.get("directed", False)

        accepted = self._visual_state.get("accepted_edges", set())
        rejected = self._visual_state.get("rejected_edges", set())
        active_edge = self._visual_state.get("active_edge")
        tour_edges = self._visual_state.get("tour_edges", set())
        best_tour_edges = self._visual_state.get("best_tour_edges", set())
        preview_item = self._selected_preview_item or {}
        preview_vertices = set(preview_item.get("vertices", ()))

        # Draw edges first
        for u, v, w in self._graph["edges"]:
            x1, y1 = self._node_positions[u]
            x2, y2 = self._node_positions[v]
            dx = x2 - x1
            dy = y2 - y1
            dist = math.hypot(dx, dy) or 1.0
            ux, uy = dx / dist, dy / dist

            sx, sy = x1 + ux * node_r, y1 + uy * node_r
            ex, ey = x2 - ux * node_r, y2 - uy * node_r

            key = self._edge_key(u, v)
            color = COLORS["edge_default"]
            line_w = 2
            dash = None

            if key in best_tour_edges or key in accepted:
                color = COLORS["edge_accept"]
                line_w = 4
            elif key in rejected:
                color = COLORS["edge_reject"]
                line_w = 2
                dash = (5, 4)

            if key == active_edge or key in tour_edges:
                color = COLORS["edge_active"] if key == active_edge else COLORS["edge_tour"]
                line_w = 3
                dash = None

            line_kwargs = {"fill": color, "width": line_w}
            if dash:
                line_kwargs["dash"] = dash
            if directed:
                line_kwargs["arrow"] = tk.LAST
                line_kwargs["arrowshape"] = (10, 12, 5)
            self._canvas.create_line(sx, sy, ex, ey, **line_kwargs)

            # Offset weight label slightly off-center (t=0.40) and perpendicular to avoid center clutter
            if n <= 20:
                t = 0.40 if u < v else 0.60
                lx = x1 + dx * t - uy * 9
                ly = y1 + dy * t + ux * 9
                bg = self._canvas.create_rectangle(
                    lx - 10, ly - 8, lx + 10, ly + 8, fill=COLORS["canvas_bg"], outline=""
                )
                txt = self._canvas.create_text(
                    lx,
                    ly,
                    text=str(w),
                    font=("TkDefaultFont", 8, "bold"),
                    fill="#334155",
                )
                self._canvas.tag_raise(txt, bg)

        preview_edges = preview_item.get("edges")
        if preview_edges is None:
            vertices = preview_item.get("vertices", ())
            preview_edges = zip(vertices, vertices[1:])
        for edge in preview_edges:
            u, v = edge[:2]
            x1, y1 = self._node_positions[u]
            x2, y2 = self._node_positions[v]
            dx, dy = x2 - x1, y2 - y1
            dist = math.hypot(dx, dy) or 1.0
            ux, uy = dx / dist, dy / dist
            kwargs = {"fill": COLORS["preview_edge"], "width": 5}
            if directed:
                kwargs["arrow"] = tk.LAST
                kwargs["arrowshape"] = (10, 12, 5)
            self._canvas.create_line(
                x1 + ux * node_r,
                y1 + uy * node_r,
                x2 - ux * node_r,
                y2 - uy * node_r,
                **kwargs,
            )

        # Draw vertices on top
        source = self._visual_state.get("source")
        active_node = self._visual_state.get("active_node")
        visited_nodes = self._visual_state.get("visited_nodes", set())
        distances = self._visual_state.get("distances")
        algo = self._visual_state.get("algo")

        for idx, (x, y) in enumerate(self._node_positions):
            fill = COLORS["node_default_fill"]
            outline = COLORS["node_default_outline"]
            outline_w = 2

            if idx == active_node:
                fill = COLORS["node_active_fill"]
                outline = COLORS["node_active_outline"]
                outline_w = 3
            elif idx in visited_nodes:
                fill = COLORS["node_visited_fill"]
                outline = COLORS["node_visited_outline"]
            elif algo in ("Dijkstra", "Brute-Force TSP") and idx == source:
                fill = COLORS["node_source_fill"]
                outline = COLORS["node_source_outline"]
                outline_w = 3
            if idx in preview_vertices:
                fill = COLORS["preview_node_fill"]
                outline = COLORS["preview_node_outline"]
                outline_w = 3

            self._canvas.create_oval(
                x - node_r,
                y - node_r,
                x + node_r,
                y + node_r,
                fill=fill,
                outline=outline,
                width=outline_w,
            )
            self._canvas.create_text(
                x,
                y,
                text=str(idx),
                font=("TkDefaultFont", 10 if n <= 15 else 8, "bold"),
                fill="#0f172a",
            )

            # Distance badge for Dijkstra
            if distances is not None and idx < len(distances):
                d_val = distances[idx]
                d_str = "∞" if d_val == float("inf") else str(d_val)
                cx, cy = width / 2.0, height / 2.0
                vx, vy = x - cx, y - cy
                vlen = math.hypot(vx, vy) or 1.0
                bx = x + (vx / vlen) * (node_r + 14)
                by = y + (vy / vlen) * (node_r + 14)
                self._canvas.create_text(
                    bx,
                    by,
                    text=f"d={d_str}",
                    font=("TkDefaultFont", 8, "bold"),
                    fill="#1d4ed8",
                )

    def _draw_matrix(self):
        matrix = self._visual_state.get("matrix")
        if not matrix:
            return

        n = len(matrix)
        width = max(self._canvas.winfo_width(), 320)
        height = max(self._canvas.winfo_height(), 280)

        pad = 24
        avail = min(width, height) - 2 * pad
        cell_size = max(24, min(58, avail // (n + 1)))
        grid_size = cell_size * (n + 1)
        start_x = max(12.0, (width - grid_size) / 2.0)
        start_y = max(28.0, (height - grid_size) / 2.0)

        k_idx = self._visual_state.get("k")
        i_idx = self._visual_state.get("i")
        j_idx = self._visual_state.get("j")

        title = (
            f"Floyd-Warshall Distance Matrix (k = {k_idx})"
            if k_idx is not None
            else "Floyd-Warshall Distance Matrix"
        )
        self._canvas.create_text(
            width / 2.0,
            max(14.0, start_y - 14.0),
            text=title,
            font=("TkDefaultFont", 10, "bold"),
            fill="#0f172a",
        )

        # Corner cell
        self._canvas.create_rectangle(
            start_x,
            start_y,
            start_x + cell_size,
            start_y + cell_size,
            fill=COLORS["cell_header"],
            outline=COLORS["cell_border"],
        )
        self._canvas.create_text(
            start_x + cell_size / 2.0,
            start_y + cell_size / 2.0,
            text="i\\j",
            font=("TkDefaultFont", 9, "bold"),
            fill="#334155",
        )

        # Column and row headers
        for idx in range(n):
            col_x = start_x + (idx + 1) * cell_size
            col_fill = COLORS["cell_k"] if idx == k_idx else COLORS["cell_header"]
            self._canvas.create_rectangle(
                col_x,
                start_y,
                col_x + cell_size,
                start_y + cell_size,
                fill=col_fill,
                outline=COLORS["cell_border"],
            )
            self._canvas.create_text(
                col_x + cell_size / 2.0,
                start_y + cell_size / 2.0,
                text=str(idx),
                font=("TkDefaultFont", 9, "bold"),
                fill="#0f172a",
            )

            row_y = start_y + (idx + 1) * cell_size
            row_fill = COLORS["cell_k"] if idx == k_idx else COLORS["cell_header"]
            self._canvas.create_rectangle(
                start_x,
                row_y,
                start_x + cell_size,
                row_y + cell_size,
                fill=row_fill,
                outline=COLORS["cell_border"],
            )
            self._canvas.create_text(
                start_x + cell_size / 2.0,
                row_y + cell_size / 2.0,
                text=str(idx),
                font=("TkDefaultFont", 9, "bold"),
                fill="#0f172a",
            )

        # Matrix cells
        for r in range(n):
            for c in range(n):
                x0 = start_x + (c + 1) * cell_size
                y0 = start_y + (r + 1) * cell_size
                fill = COLORS["cell_bg"]
                outline = COLORS["cell_border"]
                outline_w = 1

                if r == i_idx and c == j_idx:
                    fill = COLORS["cell_updated"]
                    outline = "#15803d"
                    outline_w = 2
                elif k_idx is not None and ((r == i_idx and c == k_idx) or (r == k_idx and c == j_idx)):
                    fill = COLORS["cell_k"]
                elif r == i_idx or c == j_idx:
                    fill = COLORS["cell_ij"]

                self._canvas.create_rectangle(
                    x0,
                    y0,
                    x0 + cell_size,
                    y0 + cell_size,
                    fill=fill,
                    outline=outline,
                    width=outline_w,
                )

                val = matrix[r][c]
                label = "∞" if val == float("inf") else str(val)
                self._canvas.create_text(
                    x0 + cell_size / 2.0,
                    y0 + cell_size / 2.0,
                    text=label,
                    font=("TkDefaultFont", 9 if n <= 10 else 7, "bold" if r == i_idx and c == j_idx else "normal"),
                    fill="#0f172a",
                )


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Graph Theory Algorithms — Standalone View")
    root.geometry("1120x640")
    root.minsize(920, 540)
    view = GraphView(root)
    view.pack(fill="both", expand=True)
    root.mainloop()
