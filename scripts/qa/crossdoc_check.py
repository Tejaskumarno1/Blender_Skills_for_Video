#!/usr/bin/env python3
"""Cross-document consistency check for a film or content project (video-blender skill).

Usage:  python -I scripts/qa/crossdoc_check.py <project_dir> [facts.json]
Default facts file: <project_dir>/00_PROJECT/facts.json

facts.json (kept by the Executive Producer, one entry per fact that has ever changed):
{
  "history_markers": "withdrawn|history|change log|superseded|replaced|\\[v\\d+\\]|\\bwas\\b",
  "frame_table": {"file": "01_PRE_PRODUCTION/shot_list.md", "total_frames": 2160, "shots": 43},
  "stale": [
    {"name": "train length", "canonical": "24.2 m", "owner": "set_design.md",
     "pattern": "\\b(22\\.5|23) ?m\\b.*(train|carriage)"}
  ]
}
What it does:
  1. Frame table: parses rows like '| 12 | S03c | 505 | 540 | 36 |' and checks they are contiguous (start = previous end + 1,
     length = end - start + 1), the shot count and the total.
  2. Stale values: greps every .md under the project for each 'stale' pattern; a hit on a line that matches history_markers is
     ignored (change logs and withdrawals may quote old values), any other hit is reported as LIVE with file and line.
It cannot know what is right: the canonical value and the stale patterns come from the facts file, which the EP updates
whenever a ruling changes a number. Exit code 1 if anything is reported."""
import json, re, sys
from pathlib import Path

def main():
    if len(sys.argv) < 2:
        print(__doc__); return 2
    root = Path(sys.argv[1])
    fp = Path(sys.argv[2]) if len(sys.argv) > 2 else root / "00_PROJECT" / "facts.json"
    facts = json.loads(fp.read_text(encoding="utf8"))
    problems = []
    ft = facts.get("frame_table")
    if ft and not (root / ft["file"]).exists():
        print(f"frame table: {ft['file']} does not exist yet, skipped"); ft = None
    if ft:
        rows = []
        for line in (root / ft["file"]).read_text(encoding="utf8").splitlines():
            m = re.match(r"\|\s*(\d+)\s*\|\s*(S?\w+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|", line)
            if m: rows.append((m[2], int(m[3]), int(m[4]), int(m[5])))
        prev = 0
        for sid, a, b, n in rows:
            if a != prev + 1 or b - a + 1 != n: problems.append(f"FRAME TABLE: {sid} {a}-{b} len {n} after end {prev}")
            prev = b
        if "shots" in ft and len(rows) != ft["shots"]: problems.append(f"FRAME TABLE: {len(rows)} shots, expected {ft['shots']}")
        if "total_frames" in ft and prev != ft["total_frames"]: problems.append(f"FRAME TABLE: total {prev}, expected {ft['total_frames']}")
        print(f"frame table: {len(rows)} shots, last frame {prev}")
    hist = re.compile(facts.get("history_markers", r"withdrawn|history|change log|superseded"), re.I)
    for fact in facts.get("stale", []):
        pat = re.compile(fact["pattern"], re.I); live = 0
        for md in sorted(root.rglob("*.md")):
            for i, line in enumerate(md.read_text(encoding="utf8").splitlines(), 1):
                if pat.search(line) and not hist.search(line):
                    live += 1; problems.append(f"STALE {fact['name']} (canonical {fact['canonical']}, owner {fact.get('owner','?')}): {md.relative_to(root)}:{i}")
        print(f"fact '{fact['name']}': {live} live stale line(s)")
    for p in problems: print(p)
    print("OK" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0

if __name__ == "__main__":
    sys.exit(main())
