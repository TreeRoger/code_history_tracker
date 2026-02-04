#!/usr/bin/env python3
"""
Edit History Tracker — Records file save history for student submissions.

Run this while working on your assignment. It writes a separate history file
(edit_history.json by default) that you can submit with your code so instructors
can see the progression of your work.

Usage:
  python tracker.py                    # watch current directory
  python tracker.py path/to/project    # watch a specific directory
  python tracker.py --output my_history.json
"""

import argparse
import difflib
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

try:
    from watchdog.observers import Observer
    from watchdog.observers.polling import PollingObserver
    from watchdog.events import FileSystemEvent, FileSystemEventHandler
except ImportError:
    print("Install the dependency: pip install watchdog", file=sys.stderr)
    sys.exit(1)


# File extensions to track (edit as needed)
DEFAULT_PATTERNS = ("*.py", "*.js", "*.ts", "*.tsx", "*.jsx", "*.java", "*.c", "*.cpp", "*.h", "*.rs", "*.go", "*.rb", "*.md", "*.txt", "*.r", "*.ipynb")


class EditHistoryHandler(FileSystemEventHandler):
    def __init__(self, history_path: Path, patterns: tuple, debounce_seconds: float = 0.5):
        super().__init__()
        self.history_path = history_path
        self.patterns = patterns
        self.debounce = debounce_seconds
        self._last_content: dict[str, str] = {}
        self._last_time: dict[str, float] = {}
        self._history: list[dict] = []
        self._load_existing()

    def _load_existing(self) -> None:
        if self.history_path.exists():
            try:
                with open(self.history_path, encoding="utf-8") as f:
                    data = json.load(f)
                    self._history = data.get("events", [])
            except (json.JSONDecodeError, KeyError):
                self._history = []

    def _save_history(self) -> None:
        with open(self.history_path, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "generated_by": "edit_history_tracker",
                    "started_at": self._history[0]["timestamp"] if self._history else None,
                    "events": self._history,
                },
                f,
                indent=2,
            )

    def _matches(self, path: str) -> bool:
        p = Path(path)
        if not p.is_file():
            return False
        return any(p.match(pat) for pat in self.patterns)

    def _read_text(self, path: str) -> str | None:
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                return f.read()
        except OSError:
            return None

    def on_modified(self, event: FileSystemEvent) -> None:
        if event.is_directory:
            return
        path = os.path.normpath(event.src_path)
        if not self._matches(path):
            return
        now = time.time()
        if path in self._last_time and (now - self._last_time[path]) < self.debounce:
            return
        self._last_time[path] = now

        content = self._read_text(path)
        if content is None:
            return

        prev = self._last_content.get(path)
        self._last_content[path] = content

        if prev is None:
            # First time we see this file: record as "initial" or "created"
            entry = {
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "file": path,
                "event": "created_or_opened",
                "line_count": content.count("\n") + (1 if content else 0),
                "preview": content[:500] + ("..." if len(content) > 500 else ""),
            }
        else:
            diff = list(
                difflib.unified_diff(
                    prev.splitlines(keepends=True),
                    content.splitlines(keepends=True),
                    fromfile=path,
                    tofile=path,
                    lineterm="",
                )
            )
            diff_text = "".join(diff) if diff else ""
            entry = {
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "file": path,
                "event": "modified",
                "line_count": content.count("\n") + (1 if content else 0),
                "diff": diff_text if diff_text else "(no change)",
            }

        self._history.append(entry)
        self._save_history()
        print(f"  recorded: {path} @ {entry['timestamp']}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Track edit history for files in a directory. Submit the generated history file with your assignment."
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="Directory to watch (default: current directory)",
    )
    parser.add_argument(
        "--output",
        "-o",
        default="edit_history.json",
        help="Output history file (default: edit_history.json)",
    )
    parser.add_argument(
        "--patterns",
        nargs="*",
        default=list(DEFAULT_PATTERNS),
        help="File patterns to track (e.g. *.py *.java)",
    )
    parser.add_argument(
        "--polling",
        action="store_true",
        help="Use polling instead of OS events (use if watching fails)",
    )
    args = parser.parse_args()

    watch_path = Path(args.path).resolve()
    if not watch_path.is_dir():
        print(f"Not a directory: {watch_path}", file=sys.stderr)
        sys.exit(1)

    history_path = Path(args.output).resolve()
    patterns = tuple(args.patterns)

    handler = EditHistoryHandler(history_path, patterns)
    observer = PollingObserver() if args.polling else Observer()
    observer.schedule(handler, str(watch_path), recursive=True)
    observer.start()

    print(f"Watching: {watch_path}")
    print(f"History file: {history_path}")
    print("Edit your files; press Ctrl+C to stop.\n")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        observer.stop()
        observer.join()
    print("\nStopped. Submit your code together with:", history_path.name)


if __name__ == "__main__":
    main()
