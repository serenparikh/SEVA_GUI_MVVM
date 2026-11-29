"""Compact run-progress list for the persistent status rail.

Renders a short list of in-progress wells (well, phase, remaining time, and
a thin progress bar) plus a "View Details" action that opens the full
RunOverviewView (unchanged) inside a dialog. This view is read-only and
performs no I/O; it receives the same row shape RunOverviewView.set_well_rows
already uses so callers can feed both views from one source.
"""
from __future__ import annotations
import tkinter as tk
from tkinter import ttk
from typing import List, Optional, Tuple

from seva.app.views import view_utils

MAX_ROWS = 6


class CompactRunOverviewView(ttk.Frame):
    """Small sidebar summary of per-well run progress."""

    OnVoid = Optional[callable]

    def __init__(self, parent: tk.Widget, *, on_view_details: OnVoid = None) -> None:
        """Build the compact row list and "View Details" action.

        Args:
            parent: Parent container (the status rail).
            on_view_details: Callback invoked when the user asks to see the
                full run overview (opens RunOverviewDialog in the composition root).
        """
        super().__init__(parent)
        self._on_view_details = on_view_details
        self._rows_frame: Optional[ttk.Frame] = None

        header = ttk.Frame(self)
        header.pack(fill="x")
        ttk.Label(header, text="RUN OVERVIEW", font=("Segoe UI", 8, "bold")).pack(side="left")

        self._rows_frame = ttk.Frame(self)
        self._rows_frame.pack(fill="x", pady=(4, 2))

        ttk.Button(
            self, text="View Details", command=self._on_view_details
        ).pack(fill="x", pady=(2, 0))

    # ------------------------------------------------------------------
    def set_well_rows(self, rows: List[Tuple]) -> None:
        """Render the first few in-progress wells as compact rows.

        Args:
            rows: Same tuple shape as RunOverviewView.set_well_rows expects:
                (well, phase, current_mode, next_modes, progress, remaining, err, subrun).
        """
        for child in list(self._rows_frame.winfo_children()):
            child.destroy()

        for row in rows[:MAX_ROWS]:
            well, phase = row[0], row[1]
            progress, remaining = row[4], row[5]
            item = ttk.Frame(self._rows_frame)
            item.pack(fill="x", pady=1)

            top = ttk.Frame(item)
            top.pack(fill="x")
            ttk.Label(top, text=f"{well or ''} · {phase or ''}", font=("Segoe UI", 9)).pack(side="left")
            ttk.Label(top, text=self._format_remaining(remaining), font=("Segoe UI", 8)).pack(side="right")

            bar = ttk.Progressbar(item, mode="determinate", maximum=100, value=self._safe_pct(progress))
            bar.pack(fill="x", pady=(1, 0))

    @staticmethod
    def _format_remaining(remaining: object) -> str:
        """Normalize remaining-time values for compact display."""
        text = "" if remaining is None else str(remaining).strip()
        return text or "—"

    @staticmethod
    def _safe_pct(progress: object) -> float:
        """Clamp a progress value into the 0-100 range for the progress bar."""
        try:
            return max(0.0, min(100.0, float(progress)))
        except (TypeError, ValueError):
            return 0.0


if __name__ == "__main__":
    root = tk.Tk()
    view_utils.apply_theme(root)
    view = CompactRunOverviewView(root, on_view_details=lambda: print("[demo] view details"))
    view.pack(fill="x", padx=12, pady=12)
    view.set_well_rows(
        [
            ("A1", "Running", "CV", [], 40, "00:12:00", "", "runA-1123"),
            ("B16", "Running", "EIS", [], 85, "00:01:14", "", "runA-1323"),
        ]
    )
    root.mainloop()
