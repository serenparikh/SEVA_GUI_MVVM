"""Popup dialog hosting the full, unchanged RunOverviewView.

Replaces the former "Run Overview" tab. The persistent status rail shows a
CompactRunOverviewView at all times; this dialog is opened on demand ("View
Details") for the full per-well table and error-detail popups. Tkinter
cannot reparent an existing widget into a new Toplevel, so this dialog owns
its own RunOverviewView instance; the composition root (main.py) is
responsible for seeding it with the latest known data on open and for
forwarding live updates to it for as long as it stays open.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Iterable, List, Optional, Tuple

from seva.app.views.run_overview_view import RunOverviewView

BoxId = str


class RunOverviewDialog(tk.Toplevel):
    """Modal-ish popup wrapping RunOverviewView for on-demand detail viewing."""

    OnVoid = Optional[callable]
    OnBox = Optional[callable]

    def __init__(
        self,
        parent: tk.Widget,
        *,
        boxes: Iterable[BoxId] = ("A", "B", "C", "D"),
        on_cancel_group: OnVoid = None,
        on_download_group_results: OnVoid = None,
        on_download_box_results: OnBox = None,
        on_open_plot: OnVoid = None,
        on_close: OnVoid = None,
    ) -> None:
        """Build the dialog and its embedded RunOverviewView.

        Args:
            parent: Root window used for modality and centering.
            boxes: Ordered box ids to render summary cards for.
            on_cancel_group: Forwarded to RunOverviewView.
            on_download_group_results: Forwarded to RunOverviewView.
            on_download_box_results: Forwarded to RunOverviewView.
            on_open_plot: Forwarded to RunOverviewView.
            on_close: Callback invoked when the dialog closes, so the
                composition root can stop forwarding live updates to it.
        """
        super().__init__(parent)
        self.title("Run Overview")
        self.transient(parent)
        self.geometry("1000x600")
        self._on_close = on_close
        self.protocol("WM_DELETE_WINDOW", self._on_close_clicked)

        self.view = RunOverviewView(
            self,
            boxes=boxes,
            on_cancel_group=on_cancel_group,
            on_download_group_results=on_download_group_results,
            on_download_box_results=on_download_box_results,
            on_open_plot=on_open_plot,
        )
        self.view.pack(fill="both", expand=True)

        self.update_idletasks()
        self.geometry(self._center_over_parent(parent))
        self.focus_set()

    # ------------------------------------------------------------------
    # Pass-throughs so the composition root can keep this in sync while open.
    # ------------------------------------------------------------------
    def update_box_status(self, box_id: BoxId, *, phase: str, progress_pct: float, sub_run_id: Optional[str]) -> None:
        """Forward a per-box status update to the embedded view."""
        self.view.set_box_status(box_id, phase=phase, progress_pct=progress_pct, sub_run_id=sub_run_id)

    def update_well_rows(self, rows: List[Tuple]) -> None:
        """Forward a full well-rows refresh to the embedded view."""
        self.view.set_well_rows(rows)

    # ------------------------------------------------------------------
    def _on_close_clicked(self) -> None:
        """Notify the composition root and destroy the dialog."""
        if self._on_close:
            self._on_close()
        self.destroy()

    @staticmethod
    def _center_over_parent(parent: tk.Widget) -> str:
        """Return a geometry string centered over the parent window."""
        try:
            px = parent.winfo_rootx()
            py = parent.winfo_rooty()
            pw = parent.winfo_width()
            ph = parent.winfo_height()
            width, height = 1000, 600
            x = px + (pw - width) // 2
            y = py + (ph - height) // 2
            return f"{width}x{height}+{x}+{y}"
        except Exception:
            return "1000x600"
