"""Unified desktop entry point integrating SortingView and GraphView under Tkinter tabs."""

import os
import sys
import tkinter as tk
from tkinter import ttk

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from complexity_info import COMPLEXITY_INFO  # noqa: E402
from gui.graph_view import GraphView  # noqa: E402
from gui.sorting_view import SortingView  # noqa: E402


class AlgorithmAnalyzerApp(ttk.Frame):
    """Main application container hosting Sorting and Graph Theory sections in a Notebook."""

    def __init__(self, root, **kwargs):
        super().__init__(root, padding=6, **kwargs)
        self.root = root
        self.pack(fill="both", expand=True)

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True)

        self.sorting_view = SortingView(self.notebook)
        self.graph_view = GraphView(self.notebook)

        self.notebook.add(self.sorting_view, text="Sorting")
        self.notebook.add(self.graph_view, text="Graph Theory")
        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)

        self._build_menu()

    def _build_menu(self):
        menubar = tk.Menu(self.root)

        file_menu = tk.Menu(menubar, tearoff=False)
        file_menu.add_command(label="Sorting Tab", command=lambda: self.notebook.select(self.sorting_view))
        file_menu.add_command(label="Graph Theory Tab", command=lambda: self.notebook.select(self.graph_view))
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.shutdown)
        menubar.add_cascade(label="File", menu=file_menu)

        ref_menu = tk.Menu(menubar, tearoff=False)
        ref_menu.add_command(label="Complexity & Class Reference", command=self.open_complexity_reference)
        menubar.add_cascade(label="Reference", menu=ref_menu)

        self.root.configure(menu=menubar)

    def _on_tab_changed(self, _event=None):
        selected = self.notebook.select()
        if selected == str(self.sorting_view):
            self.graph_view._playback.pause()
            self.after_idle(self.sorting_view.draw_array)
        elif selected == str(self.graph_view):
            self.sorting_view.pause()
            self.after_idle(self.graph_view._redraw)

    def open_complexity_reference(self):
        """Display a unified complexity & P/NP class reference table for all 10 algorithms."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Algorithm Complexity & Problem Class Reference")
        dialog.transient(self.root)
        dialog.geometry("760x340")
        dialog.minsize(640, 260)

        frame = ttk.Frame(dialog, padding=12)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)

        columns = ("section", "algorithm", "best", "avg", "worst", "space", "class")
        tree = ttk.Treeview(frame, columns=columns, show="headings", height=11)
        headings = {
            "section": ("Section", 100),
            "algorithm": ("Algorithm", 145),
            "best": ("Best", 105),
            "avg": ("Average", 105),
            "worst": ("Worst", 105),
            "space": ("Space", 90),
            "class": ("Class", 80),
        }
        for col, (title, width) in headings.items():
            tree.heading(col, text=title)
            tree.column(col, width=width, anchor="w")

        for name, info in COMPLEXITY_INFO.items():
            tree.insert(
                "",
                "end",
                values=(
                    info["section"],
                    name,
                    info["best"],
                    info["avg"],
                    info["worst"],
                    info["space"],
                    info["class"],
                ),
            )

        tree.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=0, column=1, sticky="ns")

        ttk.Button(frame, text="Close", command=dialog.destroy).grid(
            row=1, column=0, columnspan=2, sticky="e", pady=(10, 0)
        )
        return dialog

    def shutdown(self):
        """Safely cancel pending animations in both views before closing the window."""
        try:
            self.sorting_view.pause()
        except Exception:
            pass
        try:
            self.graph_view._playback.reset()
        except Exception:
            pass
        self.root.destroy()


def main():
    """Launch the integrated Algorithm Analyzer desktop application."""
    root = tk.Tk()
    root.title("Algorithm Analyzer — Sorting & Graph Theory")
    root.geometry("1240x760")
    root.minsize(980, 600)

    app = AlgorithmAnalyzerApp(root)
    root.protocol("WM_DELETE_WINDOW", app.shutdown)
    root.mainloop()


if __name__ == "__main__":
    main()
