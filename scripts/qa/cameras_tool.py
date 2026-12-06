#!/usr/bin/env python3
"""Machine-readable cameras for a film project (video-blender skill).

  python -I scripts/qa/cameras_tool.py check <project_dir>            validate 01_PRE_PRODUCTION/cameras.json against the shot list
  python -I scripts/qa/cameras_tool.py from-storyboard <project_dir>  bootstrap cameras.json from storyboard.md text (then a human or the cinematographer confirms)
  python -I scripts/qa/cameras_tool.py ruled <project_dir>            compare cameras.json with the camera values the rulings fixed (facts.json 'ruled_cameras')

cameras.json (owner: vb-cinematographer; units metres, Blender world axes, z absolute; template: templates/film/cameras.json):
{ "S01a": { "start": {"cam": [x, y, z], "aim": [x, y, z], "mm": 35},
            "end":   {"cam": [x, y, z], "aim": [x, y, z], "mm": 35},      # optional, for moves
            "room": false,                                                  # true: coordinates are room-local (set_design room origin)
            "note": "free text, e.g. 'bootstrapped from storyboard, unconfirmed'" } , ... }
facts.json 'ruled_cameras' (kept by the EP: add an entry whenever a ruling fixes a camera value; this is how a ruling and cameras.json are kept from drifting apart):
  "ruled_cameras": { "S06b": { "ruling": "director v11, ruling 59", "start": {"cam": [0.71,-2.53,1.5], "aim": [0.71,-0.5,0.5], "mm": 85}, "end": {...} }, ... }
  Any key may be left out (only cam, aim or mm of start or end that the ruling actually fixes). Tolerance 0.011 m, lens exact.
Rules checked: same shot IDs as the shot_list frame table (none missing, none extra); start has cam, aim and mm with 6 <= mm <= 400;
camera and aim at least 0.1 m apart; an 'end' block is complete if present. It cannot tell whether a camera is RIGHT: run the early checks
and the board render (film/PROTOCOL.md sections 13 and 20) for that."""
import json, re, sys
from pathlib import Path

def frame_ids(root):
    ids = []
    for line in (root / "01_PRE_PRODUCTION" / "shot_list.md").read_text(encoding="utf8").splitlines():
        m = re.match(r"\|\s*(\d+)\s*\|\s*(S\d+[a-g]\d?)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|", line)
        if m: ids.append(m[2])
    return ids

def triple(s):
    return [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", s)[:3]]

def from_storyboard(root):
    out, missing = {}, []
    for line in (root / "01_PRE_PRODUCTION" / "storyboard.md").read_text(encoding="utf8").splitlines():
        m = re.match(r"\|\s*(S\d+[a-g]\d?)\b[^|]*\|(.*)", line)
        if not m: continue
        sid, txt = m[1], m[2].split("|")[0]
        cam = re.search(r"[Cc]am(?:era)?\s*(\(\s*-?[\d.]+\s*,\s*-?[\d.]+\s*,\s*-?[\d.]+\s*\))(?:\s*(?:to|->)\s*(\(\s*-?[\d.]+\s*,\s*-?[\d.]+\s*,\s*-?[\d.]+\s*\)))?", txt)
        aim = re.search(r"[Aa][Ii][Mm]\s*(?:at [a-z ]*)?(\(\s*-?[\d.]+\s*,\s*-?[\d.]+\s*,\s*-?[\d.]+\s*\))(?:\s*(?:to|->)\s*(\(\s*-?[\d.]+\s*,\s*-?[\d.]+\s*,\s*-?[\d.]+\s*\)))?", txt)
        mm = re.search(r"(\d+)\s*mm", txt)
        room = bool(re.search(r"[Rr]oom-local|WIN_", txt))
        if not (cam and aim and mm):
            missing.append(sid); out[sid] = {"start": None, "room": room, "note": "NOT PARSED from storyboard: fill by hand"}; continue
        e = {"start": {"cam": triple(cam[1]), "aim": triple(aim[1]), "mm": int(mm[1])}, "room": room,
             "note": "bootstrapped from storyboard text; unconfirmed"}
        if cam[2] and aim[2]: e["end"] = {"cam": triple(cam[2]), "aim": triple(aim[2]), "mm": int(mm[1])}
        out[sid] = e
    return out, missing

def check(root):
    f = root / "01_PRE_PRODUCTION" / "cameras.json"
    data = json.loads(f.read_text(encoding="utf8")); ids = frame_ids(root); problems = []
    for sid in ids:
        if sid not in data: problems.append(f"{sid}: missing from cameras.json")
    for sid in data:
        if sid not in ids: problems.append(f"{sid}: in cameras.json but not in the shot list frame table")
    for sid, e in data.items():
        for key in ("start", "end"):
            b = e.get(key)
            if key == "end" and b is None: continue
            if b is None: problems.append(f"{sid}: no {key} block"); continue
            ok = all(isinstance(b.get(k), list) and len(b[k]) == 3 and all(isinstance(v, (int, float)) for v in b[k]) for k in ("cam", "aim"))
            if not ok or not isinstance(b.get("mm"), (int, float)): problems.append(f"{sid}.{key}: cam, aim (3 numbers) or mm missing"); continue
            if not 6 <= b["mm"] <= 400: problems.append(f"{sid}.{key}: lens {b['mm']} mm outside 6-400")
            if sum((a - c) ** 2 for a, c in zip(b["cam"], b["aim"])) ** 0.5 < 0.1: problems.append(f"{sid}.{key}: camera and aim closer than 0.1 m")
    unconfirmed = sum(1 for e in data.values() if "unconfirmed" in (e.get("note") or ""))
    print(f"cameras.json: {len(data)} shots, shot list {len(ids)}; unconfirmed notes: {unconfirmed}")
    for p in problems: print("PROBLEM", p)
    print("OK" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0

def ruled(root):
    f = root / "01_PRE_PRODUCTION" / "cameras.json"; facts_f = root / "00_PROJECT" / "facts.json"
    data = json.loads(f.read_text(encoding="utf8")); facts = json.loads(facts_f.read_text(encoding="utf8")); rc = facts.get("ruled_cameras", {})
    problems = []
    for sid, r in rc.items():
        if sid not in data: problems.append(f"{sid}: ruled in facts.json ({r.get('ruling','?')}) but missing from cameras.json"); continue
        for key in ("start", "end"):
            want = r.get(key)
            if not want: continue
            have = data[sid].get(key)
            if not have: problems.append(f"{sid}.{key}: ruled ({r.get('ruling','?')}) but cameras.json has no {key} block"); continue
            for k, v in want.items():
                got = have.get(k)
                ok = (got == v) if k == "mm" else (isinstance(got, list) and len(got) == len(v) and all(abs(a - b) < 0.011 for a, b in zip(got, v)))
                if not ok: problems.append(f"{sid}.{key}.{k}: cameras.json has {got}, ruling ({r.get('ruling','?')}) says {v}")
    print(f"ruled_cameras: {len(rc)} shot(s) with ruled values compared with cameras.json")
    for p in problems: print("MISMATCH", p)
    print("OK" if not problems else f"{len(problems)} mismatch(es)")
    return 1 if problems else 0

def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ("check", "from-storyboard", "ruled"):
        print(__doc__); return 2
    root = Path(sys.argv[2])
    if sys.argv[1] == "check": return check(root)
    if sys.argv[1] == "ruled": return ruled(root)
    data, missing = from_storyboard(root)
    dst = root / "01_PRE_PRODUCTION" / "cameras.json"
    if dst.exists(): print(f"{dst} exists: not overwritten; writing cameras_bootstrap.json next to it"); dst = dst.with_name("cameras_bootstrap.json")
    dst.write_text(json.dumps(data, indent=1), encoding="utf8")
    print(f"wrote {dst}: {len(data)} shots, {len(missing)} not parsed: {missing}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
