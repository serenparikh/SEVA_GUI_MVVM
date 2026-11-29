"""Compact recent-runs list for the persistent status rail.

Shows the last few run groups (name, status, started_at) plus a "View All"
action that opens the full RunsPanelView (unchanged) inside a dialog. This
view is read-only; it accepts the same row DTOs RunsPanelView.set_rows
already expects, so one data source can feed both views.
"""
from __future__ import annotations
import tkinter as tk
from tkinter import ttk
from typing import List, Optional

MAX_ROWS = 6

_STATUS_DOT = {
    "Running": "#1F9254",
    "Done": "#1F9254",
    "Done (Downloaded)": "#1F9254",
    "Queued": "#C07A1E",
    "Cancelled": "#C7CBD4",
    "Failed": "#B23B3B",
}


class CompactRunsView(ttk.Frame):
    """Small sidebar summary of recent run groups."""

    OnVoid = Optional[callable]

    def __init__(self, parent: tk.Widget, *, on_view_all: OnVoid = None) -> None:
        """Build the compact row list and "View All" action.

        Args:
            parent: Parent container (the status rail).
            on_view_all: Callback invoked when the user asks to see full
                run history (opens RunsDialog in the composition root).
        """
        super().__init__(parent)
        self._on_view_all = on_view_all
        self._rows_frame: Optional[ttk.Frame] = None

        header = ttk.Frame(self)
        header.pack(fill="x")
        ttk.Label(header, text="RECENT RUNS", font=("Segoe UI", 8, "bold")).pack(side="left")

        # The host frame (see main_window.py) pins this view to a fixed
        # height matching the Run Overview card, so rows beyond that height
        # need a scrollbar rather than being silently clipped.
        scroll_wrap = ttk.Frame(self)
        scroll_wrap.pack(fill="both", expand=True, pady=(4, 2))
        canvas = tk.Canvas(scroll_wrap, highlightthickness=0)
        vbar = ttk.Scrollbar(scroll_wrap, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vbar.set)
        # Pack the scrollbar BEFORE the canvas: pack() carves out space in
        # packing order, so an expand=True canvas packed first would claim
        # the whole cavity and leave the scrollbar zero width.
        vbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        self._rows_frame = ttk.Frame(canvas)
        inner_id = canvas.create_window((0, 0), window=self._rows_frame, anchor="nw")

        def _on_rows_configure(_event):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def _on_canvas_configure(event):
            canvas.itemconfigure(inner_id, width=event.width)

        def _on_mousewheel(event):
            delta = -1 * (event.delta // 120) if event.delta else 0
            canvas.yview_scroll(delta, "units")

        def _bind_wheel(_event):
            canvas.bind_all("<MouseWheel>", _on_mousewheel)

        def _unbind_wheel(_event):
            canvas.unbind_all("<MouseWheel>")

        self._rows_frame.bind("<Configure>", _on_rows_configure)
        canvas.bind("<Configure>", _on_canvas_configure)
        canvas.bind("<Enter>", _bind_wheel)
        canvas.bind("<Leave>", _unbind_wheel)

        ttk.Button(self, text="View All", command=self._on_view_all).pack(fill="x", pady=(2, 0))

    # ------------------------------------------------------------------
    def set_rows(self, rows: List) -> None:
        """Render the most recent run groups as compact rows.

        Args:
            rows: Same DTO shape as RunsPanelView.set_rows (attrs: name,
                status, started_at).
        """
        for child in list(self._rows_frame.winfo_children()):
            child.destroy()

        for row in list(rows)[:MAX_ROWS]:
            item = ttk.Frame(self._rows_frame)
            item.pack(fill="x", pady=1)

            dot = tk.Label(item, text="●", fg=_STATUS_DOT.get(row.status, "#C7CBD4"), font=("Segoe UI", 8))
            dot.pack(side="left", padx=(0, 4))

            text = ttk.Frame(item)
            text.pack(side="left", fill="x", expand=True)
            ttk.Label(text, text=row.name, font=("Segoe UI", 9)).pack(anchor="w")
            ttk.Label(text, text=row.started_at, font=("Segoe UI", 8)).pack(anchor="w")


if __name__ == "__main__":
    from dataclasses import dataclass

    @dataclass
    class _DemoRow:
        name: str
        status: str
        started_at: str

    root = tk.Tk()
    view = CompactRunsView(root, on_view_all=lambda: print("[demo] view all"))
    view.pack(fill="x", padx=12, pady=12)
    view.set_rows(
        [
            _DemoRow("SGP-test_21-47-51Z", "Done", "21:47"),
            _DemoRow("SGP-test_22-09-46Z", "Done", "22:09"),
            _DemoRow("SGP-test_22-22-53Z", "Running", "22:22"),
        ]
    )
    root.mainloop()
