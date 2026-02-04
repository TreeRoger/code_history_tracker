#!/usr/bin/env python3
"""
Append edit history to a source file as comments so you can submit a single file.

Usage:
  python bundle_history.py assignment.py
  python bundle_history.py assignment.py --history edit_history.json
"""

import argparse
import json
from pathlib import Path

MARKER_START = "\n# === EDIT HISTORY (submit with your file) ===\n"
MARKER_END = "# === END EDIT HISTORY ===\n"


def load_history(history_path: Path) -> list[dict]:
    with open(history_path, encoding="utf-8") as f:
        data = json.load(f)
    return data.get("events", [])


def history_to_comment_block(events: list[dict]) -> str:
    lines = [MARKER_START.strip(), ""]
    for e in events:
        ts = e.get("timestamp", "?")
        file_ = e.get("file", "?")
        ev = e.get("event", "?")
        lines.append(f"# {ts} | {file_} | {ev}")
        if e.get("line_count") is not None:
            lines.append(f"#   lines: {e['line_count']}")
        if "diff" in e and e["diff"] and e["diff"] != "(no change)":
            for line in e["diff"].splitlines():
                lines.append("#   " + line)
        if "preview" in e and e["preview"]:
            for line in e["preview"].splitlines()[:15]:
                lines.append("#   " + line)
        lines.append("")
    lines.append(MARKER_END.strip())
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Append edit history as comments to a source file.")
    parser.add_argument("source_file", help="e.g. assignment.py")
    parser.add_argument("--history", "-H", default="edit_history.json", help="History JSON file")
    args = parser.parse_args()

    src = Path(args.source_file)
    hist_path = Path(args.history)

    if not src.is_file():
        print(f"Not a file: {src}")
        return
    if not hist_path.is_file():
        print(f"History file not found: {hist_path}. Run tracker.py first.")
        return

    events = load_history(hist_path)
    block = history_to_comment_block(events)

    content = src.read_text(encoding="utf-8", errors="replace")
    if MARKER_START.strip() in content:
        content = content.split(MARKER_START.strip())[0].rstrip()
    content = content.rstrip() + block

    src.write_text(content, encoding="utf-8")
    print(f"Appended {len(events)} history events to {src}")


if __name__ == "__main__":
    main()
