"""Lint SKILL.md and agents/**/*.md frontmatter and relative links. Run: python -I scripts/lint_agents.py"""
import re, sys, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
bad = 0
def fm(p):
    t = p.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", t, re.S)
    if not m: return None, t
    d = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1); d[k.strip()] = v.strip()
    return d, t
names = {}
for p in [root/"SKILL.md", *sorted((root/"agents").rglob("*.md"))]:
    d, t = fm(p)
    if d is None: print("NO FRONTMATTER", p); bad += 1; continue
    for k in ("name", "description"):
        if not d.get(k): print("MISSING", k, p); bad += 1
    n = d.get("name", "")
    if p.name != "SKILL.md":
        if n != p.stem: print("NAME != FILENAME", p, n); bad += 1
        if not re.fullmatch(r"[a-z0-9-]+", n): print("BAD NAME", p); bad += 1
        if n in names: print("DUPLICATE", n); bad += 1
        names[n] = p
        for r in re.findall(r"`(vb-[a-z-]+)`", t):
            pass
all_names = set(names)
for p in (root/"agents").rglob("*.md"):
    for r in set(re.findall(r"`(vb-[a-z-]+)`", p.read_text(encoding="utf-8"))):
        if r not in all_names: print("UNKNOWN AGENT REF", r, "in", p.name); bad += 1
for p in [root/"SKILL.md", root/"film"/"PROTOCOL.md"]:
    for l in re.findall(r"\]\(([^)#]+)\)", p.read_text(encoding="utf-8")):
        if "://" in l: continue
        if not (p.parent/l).exists(): print("BROKEN LINK", l, "in", p.name); bad += 1
pat=re.compile(r"`((?:references|templates|scripts|cinema-library|visual-first|content|film|agents|anime)/[A-Za-z0-9_./-]+\.[a-z]+)`")
docs=[root/"SKILL.md"]+[q for d in ("agents","film","content","visual-first","cinema-library","anime") for q in (root/d).rglob("*.md")]
for q in docs:
    for ref in set(pat.findall(q.read_text(encoding="utf-8"))):
        if "<" in ref or "*" in ref: continue
        cands=[root/ref, q.parent/ref]
        if not any(c.exists() for c in cands): print("MISSING PATH", ref, "in", q.relative_to(root)); bad += 1
print(f"{len(names)} agents checked, {bad} problems")
sys.exit(1 if bad else 0)
