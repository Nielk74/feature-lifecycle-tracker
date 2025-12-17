from pathlib import Path

import pytest

from lifecycle_tracker.app import LifecycleTrackerApp


def test_snapshot_respects_dimensions():
    app = LifecycleTrackerApp()

    snapshot = app.render_snapshot(columns=80, rows=10)
    lines = snapshot.splitlines()

    assert len(lines) == 10
    assert all(len(line) == 80 for line in lines)


def test_screenshot_is_created(tmp_path: Path):
    app = LifecycleTrackerApp()

    target = tmp_path / "ui.png"
    app.save_screenshot(target=target, columns=100, rows=20)

    assert target.exists()
    assert target.stat().st_size > 0
