"""/anime time sheet (the X-sheet): which drawing, mouth, eye state, limb angle and position is on which frame. Plain Python, no dependencies.
A time sheet is data (templates/anime/timesheet.json). `expand()` turns it into one dict per frame with the 'on twos' (or threes) look applied:
poses are only recomputed every `on` frames and held in between, which is the core look of limited animation.
Usage as a tool:  python -I timesheet.py check TIMESHEET.json [character_spec.json]     -> validates, prints problems, exit 1 on any
                  python -I timesheet.py demo OUT.json [seconds]                         -> writes a demo sheet (blink, talk, walk) for tests
Schema:
 {"fps": 24, "on": 2, "frames": 72,
  "eyes":  [[frame, "open"|"closed"], ...],            drawing swaps (hold until the next entry)
  "mouth": [[frame, "closed"|"half"|"open"], ...],
  "walk":  [[f0, f1, {"cycle": 16, "swing": 28, "arm": 22, "bob": 0.012, "speed": 0.9}], ...],   metres per second along x
  "pose":  [[frame, {"head": 4.0, "torso": 0}], ...],   extra joint angles in degrees, linear between entries
  "root":  [[frame, x, y], ...]}                        explicit root position in metres, linear between entries
Mouth, eyes and root are held or interpolated per the rules above; the walk adds on top of 'pose' and 'root'."""
import sys, json, math, random

WALK_JOINTS = {"leg_u_L": 1, "leg_u_R": -1, "arm_u_L": -1, "arm_u_R": 1}      # sign: left leg forward while the right arm is forward
VOWEL_OPEN = {"a": "open", "o": "open", "e": "half", "i": "half", "u": "half"}


def blink_track(frames, fps=24, seed=1, mean_s=3.6, closed_frames=3):
    """Blink entries [[frame, 'closed'], [frame+closed_frames, 'open'], ...]: irregular gaps around mean_s seconds, never in the first second."""
    rng = random.Random(seed)
    out = [[1, "open"]]
    f = fps
    while True:
        f += int(rng.uniform(0.6, 1.4) * mean_s * fps)
        if f >= frames - closed_frames:
            break
        out += [[f, "closed"], [f + closed_frames, "open"]]
    return out


def mouth_track(words, fps=24, min_hold=2):
    """Few-shape lip sync (closed / half / open), the way TV anime does it: no phoneme set, just the vowel's openness on each syllable.
    words: [(start_seconds, end_seconds, 'text'), ...]. Between words the mouth is closed. Each vowel group in a word gets an equal slice of the word."""
    out = [[1, "closed"]]
    for (s, e, text) in words:
        groups, cur = [], ""
        for ch in text.lower():
            if ch in VOWEL_OPEN:
                cur = ch if not cur else cur
            elif cur:
                groups.append(cur); cur = ""
        if cur:
            groups.append(cur)
        if not groups:
            groups = ["a"]
        n = len(groups)
        f0, f1 = int(round(s * fps)) + 1, int(round(e * fps)) + 1
        step = max(min_hold, (f1 - f0) / n)
        for i, g in enumerate(groups):
            f = int(round(f0 + i * step))
            out.append([f, VOWEL_OPEN[g]])
        out.append([max(f1, out[-1][0] + min_hold), "closed"])
    return out


def walk_pose(t, w):
    """Joint angles (degrees) and bob (metres) at frame offset t inside a walk of cycle length w['cycle']."""
    ph = 2 * math.pi * (t % w["cycle"]) / w["cycle"]
    sw, ar = w.get("swing", 28), w.get("arm", 22)
    pose = {"leg_u_L": sw * math.sin(ph), "leg_u_R": -sw * math.sin(ph), "arm_u_L": -ar * math.sin(ph), "arm_u_R": ar * math.sin(ph),
            "leg_l_L": max(0.0, -sw * 0.9 * math.sin(ph + 0.6)), "leg_l_R": max(0.0, sw * 0.9 * math.sin(ph + 0.6)),
            "arm_l_L": 10 + 8 * math.sin(ph), "arm_l_R": 10 - 8 * math.sin(ph)}
    return pose, abs(math.sin(ph)) * w.get("bob", 0.01)


def _hold(entries, f, default=None):
    cur = default
    for e in entries:
        if e[0] <= f:
            cur = e[1]
        else:
            break
    return cur


def _lerp_entries(entries, f, ncomp):
    if not entries:
        return None
    if f <= entries[0][0]:
        return list(entries[0][1:1 + ncomp])
    for a, b in zip(entries, entries[1:]):
        if a[0] <= f <= b[0]:
            k = (f - a[0]) / max(1, b[0] - a[0])
            return [a[1 + i] + (b[1 + i] - a[1 + i]) * k for i in range(ncomp)]
    return list(entries[-1][1:1 + ncomp])


def expand(ts):
    """-> {frame: {'eyes': str, 'mouth': str, 'pose': {joint: deg}, 'root': (x, y)}} for frames 1..ts['frames'], with `on`-frame holds applied."""
    on = int(ts.get("on", 2))
    eyes = sorted(ts.get("eyes", []), key=lambda e: e[0])
    mouth = sorted(ts.get("mouth", []), key=lambda e: e[0])
    walks = ts.get("walk", [])
    poses = sorted(ts.get("pose", []), key=lambda e: e[0])
    root = sorted(ts.get("root", []), key=lambda e: e[0])
    fps = ts.get("fps", 24)
    out, last = {}, None
    for f in range(1, int(ts["frames"]) + 1):
        if (f - 1) % on == 0 or last is None:
            pose = {}
            # interpolated explicit poses
            if poses:
                names = sorted({k for p in poses for k in p[1]})
                for jn in names:
                    seq = [[p[0], p[1].get(jn, 0.0)] for p in poses]
                    pose[jn] = _lerp_entries(seq, f, 1)[0]
            r = _lerp_entries(root, f, 2) or [0.0, 0.0]
            bob = 0.0
            for (f0, f1, w) in walks:
                if f0 <= f <= f1:
                    wp, bob = walk_pose(f - f0, w)
                    for k, v in wp.items():
                        pose[k] = pose.get(k, 0.0) + v
                    r = [r[0] + w.get("speed", 0.9) * (f - f0) / fps, r[1]]
            last = {"pose": pose, "root": (r[0], r[1] + bob)}
        out[f] = {"eyes": _hold(eyes, f, "open"), "mouth": _hold(mouth, f, "closed"), "pose": last["pose"], "root": last["root"]}
    return out


def validate(ts, spec=None):
    """Returns a list of problem strings (empty = fine)."""
    pr = []
    n = ts.get("frames", 0)
    if n < 1:
        pr.append("frames missing or < 1")
    if ts.get("on", 2) not in (1, 2, 3, 4):
        pr.append("on must be 1, 2, 3 or 4 (animating on ones/twos/threes/fours)")
    for key in ("eyes", "mouth", "pose", "root"):
        es = ts.get(key, [])
        fr = [e[0] for e in es]
        if fr != sorted(fr):
            pr.append(f"{key}: entries not in frame order")
        if any(f < 1 or f > n for f in fr):
            pr.append(f"{key}: frame outside 1..{n}")
    for (f0, f1, w) in ts.get("walk", []):
        if not (1 <= f0 < f1 <= n):
            pr.append(f"walk {f0}-{f1}: bad range")
        if w.get("cycle", 16) < 8:
            pr.append(f"walk {f0}-{f1}: cycle under 8 frames")
    if spec:
        vs = {pn: set(p["variants"]) for pn, p in spec["parts"].items() if "variants" in p}
        for key, part in (("eyes", "eyes"), ("mouth", "mouth")):
            ok = vs.get(part, set())
            for e in ts.get(key, []):
                if e[1] not in ok:
                    pr.append(f"{key}: '{e[1]}' at frame {e[0]} is not a drawing of part '{part}' (has {sorted(ok)})")
        joints = set(spec["parts"])
        names = {k for p in ts.get("pose", []) for k in p[1]}
        for jn in names | set(WALK_JOINTS) | {"leg_l_L", "leg_l_R", "arm_l_L", "arm_l_R"}:
            if jn not in joints and (jn in names or "walk" in ts):
                pr.append(f"joint '{jn}' is not a part in the character spec")
                break
    return pr


def demo(seconds=3, fps=24):
    n = int(seconds * fps)
    return {"fps": fps, "on": 2, "frames": n, "eyes": blink_track(n, fps, seed=3, mean_s=1.2),
            "mouth": mouth_track([(0.2, 0.6, "hello"), (0.7, 1.2, "my name is"), (1.3, 1.9, "tej")], fps),
            "walk": [[int(1.9 * fps), n, {"cycle": 16, "swing": 28, "arm": 22, "bob": 0.012, "speed": 0.5}]],
            "pose": [[1, {"head": 0.0}], [int(0.8 * fps), {"head": 6.0}], [n, {"head": -3.0}]], "root": [[1, 0.0, 0.0]]}


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "check":
        ts = json.load(open(sys.argv[2], encoding="utf8"))
        spec = json.load(open(sys.argv[3], encoding="utf8")) if len(sys.argv) > 3 else None
        p = validate(ts, spec)
        print("OK" if not p else "\n".join(p))
        sys.exit(1 if p else 0)
    if len(sys.argv) >= 3 and sys.argv[1] == "demo":
        json.dump(demo(float(sys.argv[3]) if len(sys.argv) > 3 else 3), open(sys.argv[2], "w", encoding="utf8"))
        print("wrote", sys.argv[2])
    else:
        print(__doc__)
