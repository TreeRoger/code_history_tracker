#!/usr/bin/env python3
"""
Export edit_history.json to a human-readable .txt file for easy reading by instructors.

Usage:
  python export_history_txt.py
  python export_history_txt.py --history edit_history.json --output history_report.txt
"""

import argparse
import json
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="Export edit history to a readable .txt file.")
    parser.add_argument("--history", "-H", default="edit_history.json", help="History JSON file")
    parser.add_argument("--output", "-o", default="edit_history.txt", help="Output .txt file")
    args = parser.parse_args()

    hist_path = Path(args.history)
    out_path = Path(args.output)

    if not hist_path.is_file():
        print(f"History file not found: {hist_path}")
        return

    with open(hist_path, encoding="utf-8") as f:
        data = json.load(f)

    events = data.get("events", [])
    lines = [
        "Edit History Report",
        "===================",
        "",
        f"Started: {data.get('started_at', 'N/A')}",
        f"Total events: {len(events)}",
        "",
    ]

    for i, e in enumerate(events, 1):
        lines.append(f"--- Event {i} ---")
        lines.append(f"  Time:   {e.get('timestamp', 'N/A')}")
        lines.append(f"  File:   {e.get('file', 'N/A')}")
        lines.append(f"  Event:  {e.get('event', 'N/A')}")
        if e.get("line_count") is not None:
            lines.append(f"  Lines:  {e['line_count']}")
        if "diff" in e and e["diff"] and e["diff"] != "(no change)":
            lines.append("  Diff:")
            for line in e["diff"].splitlines():
                lines.append("    " + line)
        if "preview" in e and e["preview"]:
            lines.append("  Preview:")
            for line in e["preview"].splitlines()[:20]:
                lines.append("    " + line)
        lines.append("")

    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {len(events)} events to {out_path}")


if __name__ == "__main__":
    main()
