#!/usr/bin/env python3
"""Human-facing output of ``ftag watch``: plain lines, Rich live panel, event rendering."""

import os
import sys
import tempfile
import unittest
from unittest.mock import patch

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from filetagger.app.watch import handler  # noqa: E402
from filetagger.app.watch.service import WatchEvent  # noqa: E402


class _OneTickObserver:
    """Alive for one poll, then dead, so the watch loop runs once and exits."""

    def __init__(self):
        self._ticks = 1

    def is_alive(self):
        self._ticks -= 1
        return self._ticks >= 0

    def stop(self):
        pass

    def join(self, timeout=None):
        pass


def _fake_start_watching(root):
    def start(**kw):
        kw["on_event"](WatchEvent("created", os.path.join(root, "a.py"), True, tags=["python"]))
        kw["on_event"](WatchEvent("deleted", os.path.join(root, "b.txt"), False, reason="untracked"))
        return _OneTickObserver()
    return start


class TestRenderEventLine(unittest.TestCase):
    def test_moved_with_many_tags_shows_dest_and_ellipsis(self):
        ev = WatchEvent("moved", "/w/a.txt", True, tags=[f"t{i}" for i in range(8)], dest="/w/sub/a.txt")
        line = handler._render_event_line(ev, "/w")
        self.assertIn("a.txt  →  " + os.path.join("sub", "a.txt"), line)
        self.assertIn("t5, …]", line)
        self.assertIn("✓", line)

    def test_failure_shows_reason(self):
        ev = WatchEvent("deleted", "/w/x", False, reason="untracked")
        line = handler._render_event_line(ev, "/w")
        self.assertIn("✗", line)
        self.assertIn("(untracked)", line)

    def test_event_dict_carries_dest_and_reason(self):
        ev = WatchEvent("moved", "/w/a", False, dest="/w/b", reason="locked")
        d = handler._watch_event_to_dict(ev, "/w")
        self.assertEqual((d["path"], d["dest"], d["reason"]), ("a", "b", "locked"))


class TestHumanWatchOutput(unittest.TestCase):
    def _run(self, plain):
        with tempfile.TemporaryDirectory() as tmp, \
                patch.object(handler, "WATCHDOG_AVAILABLE", True), \
                patch.object(handler, "start_watching", _fake_start_watching(tmp)), \
                patch.object(handler.time, "sleep"), \
                patch("filetagger.runtime.json_mode", return_value=False):
            from rich.console import Console
            with patch("rich.console.Console", lambda *a, **k: Console(file=sys.stdout, width=120)):
                handler.handle_watch_command(
                    watch_path=tmp, recursive=True, extra_tags=["inbox"], preset_name="p",
                    auto_tag=True, content_tag=True, on_delete_clean=True,
                    ignore_patterns=["*.tmp"], plain=plain,
                )

    def test_plain_mode_prints_each_event_and_total(self):
        with patch("sys.stdout", new_callable=__import__("io").StringIO) as out:
            self._run(plain=True)
        text = out.getvalue()
        self.assertIn("Always add tags: ['inbox']", text)
        self.assertIn("a.py  [python]", text)
        self.assertIn("(untracked)", text)
        self.assertIn("Watch stopped. 2 events processed.", text)

    def test_rich_mode_renders_panel_and_total(self):
        with patch("sys.stdout", new_callable=__import__("io").StringIO) as out:
            self._run(plain=False)
        text = out.getvalue()
        self.assertIn("FileTagger Watch", text)
        self.assertIn("2 events processed", text)


if __name__ == "__main__":
    unittest.main()
