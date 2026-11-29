"""Popup dialog hosting the full, unchanged RunsPanelView.

Replaces the former "Runs" tab. The persistent status rail shows a
CompactRunsView at all times; this dialog is opened on demand ("View All")
for the full history table with Open Folder/Cancel/Delete actions. Like
RunOverviewDialog, Tkinter can't reparent an existing widget into a new
Toplevel, so this owns its own RunsPanelView and the composition root seeds
it with the latest rows on open and forwards live updates while it stays open.
"""
from __future__ import annotations

import tkinter as tk
from typing import Callable, List, Optional

from seva.app.views.runs_panel_view import RunsPanelView

OnVoid = Optional[Callable[[], None]]


class RunsDialog(tk.Toplevel):
    """Popup wrapping RunsPanelView for on-demand run-history viewing."""

    def __init__(
        self,
        parent: tk.Widget,
        *,
        rows: Optional[List] = None,
        on_open: Optional[Callable[[str], None]] = None,
        on_cancel: Optional[Callable[[str], None]] = None,
        on_delete: Optional[Callable[[str], None]] = None,
        on_select: Optional[Callable[[str], None]] = None,
        on_close: OnVoid = None,
    ) -> None:
        """Build the dialog and its embedded RunsPanelView.

        Args:
            parent: Root window used for modality and centering.
            rows: Initial rows to seed the table with (latest known state).
            on_open: Forwarded to RunsPanelView.on_open.
            on_cancel: Forwarded to RunsPanelView.on_cancel.
            on_delete: Forwarded to RunsPanelView.on_delete.
            on_select: Forwarded to RunsPanelView.on_select.
            on_close: Callback invoked when the dialog closes, so the
                composition root can stop forwarding live updates to it.
        """
        super().__init__(parent)
        self.title("Runs")
        self.transient(parent)
        self.geometry("1000x480")
        self._on_close = on_close
        self.protocol("WM_DELETE_WINDOW", self._on_close_clicked)

        self.panel = RunsPanelView(self)
        self.panel.on_open = on_open
        self.panel.on_cancel = on_cancel
        self.panel.on_delete = on_delete
        self.panel.on_select = on_select
        self.panel.pack(fill="both", expand=True)
        if rows:
            self.panel.set_rows(rows)

        self.update_idletasks()
        self.geometry(self._center_over_parent(parent))
        self.focus_set()

    # ------------------------------------------------------------------
    def set_rows(self, rows: List) -> None:
        """Forward a rows refresh to the embedded panel."""
        self.panel.set_rows(rows)

    def select_group(self, group_id: Optional[str]) -> None:
        """Forward a selection change to the embedded panel."""
        self.panel.select_group(group_id)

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
            width, height = 1000, 480
            x = px + (pw - width) // 2
            y = py + (ph - height) // 2
            return f"{width}x{height}+{x}+{y}"
        except Exception:
            return "1000x480"
