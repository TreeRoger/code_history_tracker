# Edit History Tracker

A small tool that records **edit history** on your computer while you work. You can submit the generated history file (or embed it into your code file) so instructors can see the progression of your work—useful when submissions are single files with no built-in version history.

## For students

### 1. Install

```bash
pip install -r requirements.txt
```

### 2. Start tracking before you code

From your project folder (or the folder you want to track):

```bash
python tracker.py
```

Or watch a specific directory:

```bash
python tracker.py path/to/assignment
```

Leave this running in a terminal while you edit your files in your usual editor. Each time you **save** a tracked file, the change is recorded.

### 3. Submit your work

You have two options:

**Option A — Submit two files (recommended)**  
Submit your code **and** the history file (default: `edit_history.json`):

- `assignment.py`
- `edit_history.json`

**Option B — Single file**  
Append the history as comments to your Python file so you only submit one file:

```bash
python bundle_history.py assignment.py
```

Then submit `assignment.py`; it will contain your code plus a comment block at the end with the edit history.

**Human-readable report (optional)**  
To give instructors a plain-text report instead of (or in addition to) JSON:

```bash
python export_history_txt.py
```

This creates `edit_history.txt`, which is easy to open and read.

### Tracked file types

By default, the tracker watches common source and text extensions: `.py`, `.js`, `.ts`, `.java`, `.c`, `.cpp`, `.go`, `.rb`, `.md`, `.txt`, `.r`, `.ipynb`, etc. To limit to specific patterns:

```bash
python tracker.py --patterns "*.py" "*.txt"
```

### Custom output file

```bash
python tracker.py --output my_history.json
```

### If watching fails (e.g. in some terminals or VMs)

Use polling mode:

```bash
python tracker.py --polling
```

---

## For instructors

### What you get

- **Timestamps** (UTC) for each save event.
- **Per-file history**: which file was modified and when.
- **Diffs** between consecutive saves (unified diff), so you can see how the code evolved.
- **Line counts** and optional previews for “created” events.

### Viewing the history

1. **JSON** (`edit_history.json`): machine-readable; `events` is a list of `{ timestamp, file, event, diff, ... }`.
2. **TXT** (`edit_history.txt`): run `python export_history_txt.py` (students can do this before submitting) for a readable report.
3. **Embedded in code**: if the student used `bundle_history.py`, the submission file ends with a comment block `# === EDIT HISTORY ... ===` containing the same information.

### Caveats

- History is **local and voluntary**: students must run the tracker and submit the file. It does not prove authorship, but it shows a timeline of edits.
- Only **saves** are recorded, not every keystroke.
- The tracker only sees changes **after** it is started; work done before starting is not in the history (the first save of each file is recorded as “created_or_opened”).

---

## Files in this repo

| File | Purpose |
|------|--------|
| `tracker.py` | Watches a directory and writes edit history to JSON. |
| `bundle_history.py` | Appends that history as comments to a source file (e.g. `.py`) for single-file submission. |
| `export_history_txt.py` | Exports the JSON history to a human-readable `.txt` report. |
| `requirements.txt` | Python dependency (`watchdog`). |

## License

Use and modify as you like (e.g. MIT or public domain).
