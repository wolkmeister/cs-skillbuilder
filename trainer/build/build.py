"""Build the trainer's course files from content/.

    python build/build.py            # check everything, write app/course and practice files
    python build/build.py --check    # check only, write nothing

For every problem this:
  1. assembles the practice stub (the file you edit) and the answer file,
  2. runs the answer under CPython and requires every test to pass,
  3. runs the stub and requires it to run cleanly without passing everything,
  4. runs each visualization tracer and pins every highlighted code line,
  5. writes app/course/*.json in the CS Skillbuilder module format, plus local
     practice files in practice/problems and practice/answers (cs-skillbuilder
     layout, git-ignored: they're regenerated from content/ on every build).
"""

import datetime
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import textwrap

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "build"))
from iclib import dumps  # noqa: E402

CONTENT = os.path.join(ROOT, "content")
COURSE = os.path.join(ROOT, "app", "course")

TRACK = {
    "id": "ic",
    "title": "Interview Cake",
    "courses": "Interview Cake weekly problems, worked in the cs-skillbuilder layout",
}


# ---------------------------------------------------------------------------
# File assembly
# ---------------------------------------------------------------------------

HARNESS = '''

# ---- Tests -----------------------------------------------------------------
# Ctrl+Enter runs these. Add your own cases to TESTS as (args, expected).
TESTS = [
{tests}
]


def _call(args):
{call}


def _same(got, want, args):
{same}


def _show(args):
{show}


def _short(x):
    r = repr(x)
    return r if len(r) <= 110 else r[:107] + "..."


if __name__ == "__main__":
    import copy
    import traceback
    passed = 0
    for args, want in TESTS:
        try:
            got = _call(copy.deepcopy(args))
            ok, err = bool(_same(got, want, args)), None
        except Exception as e:
            frames = traceback.extract_tb(e.__traceback__)
            here = [f for f in frames if f.filename == frames[0].filename]
            ok, err = False, f"{{type(e).__name__}} on line {{here[-1].lineno}}: {{e}}"
        passed += ok
        call = f"{func}({{_show(args)}})"
        if err:
            print(f"ERROR {{call}}\\n      {{err}}")
        elif ok:
            print(f"PASS  {{call}} -> {{_short(got)}}")
        else:
            print(f"FAIL  {{call}} -> {{_short(got)}}\\n      expected {{_short(want)}}")
    print(f"Passed {{passed}}/{{len(TESTS)}}")
'''

DEFAULT_SAME = """    try:
        return got == want
    except Exception:
        return False"""

DEFAULT_SHOW = """    s = ", ".join(repr(a) for a in args)
    return s if len(s) <= 70 else s[:67] + "..." """.rstrip()


def indent(code, n=4):
    return textwrap.indent(textwrap.dedent(code).strip("\n"), " " * n)


def comment_block(text, width=76):
    """Plain-text comment lines from a markdown-ish statement."""
    out = []
    for para in textwrap.dedent(text).strip().split("\n\n"):
        para = re.sub(r"\s+", " ", para.replace("**", "").replace("`", "")).strip()
        for line in textwrap.wrap(para, width):
            out.append("# " + line)
        out.append("#")
    return "\n".join(out[:-1])


def header(p, solved):
    lines = [f"# Problem: {p['title']} (Interview Cake, {p['difficulty'].lower()})"]
    if solved:
        lines.append(f"# Approach: {p['approach']}")
        lines.append(f"# Complexity: {p['complexity']}")
    else:
        lines.append("# Approach:")
        lines.append("# Complexity: O(?) time, O(?) space")
    lines.append("#")
    lines.append(comment_block(p["statement"]))
    if p["examples"]:
        lines.append("#")
        lines.append("# Examples:")
        for ex in p["examples"]:
            lines.append("#   " + ex)
    return "\n".join(lines)


def harness(p):
    fix = lambda r: re.sub(r"(?<![\w\"'])inf(?![\w\"'])", 'float("inf")', r)
    tests = "\n".join(f"    ({fix(repr(args))}, {fix(repr(want))})," for args, want in p["tests"])
    call = indent(p["call"]) if p["call"] else f"    return {p['func']}(*args)"
    same = indent(p["same"]) if p["same"] else DEFAULT_SAME
    show = indent(p["show"]) if p["show"] else DEFAULT_SHOW
    return HARNESS.format(tests=tests, call=call, same=same, show=show, func=p["func"])


def stub_code(p):
    if p["stub_code"]:
        return textwrap.dedent(p["stub_code"]).strip("\n")
    return f"def {p['func']}({p['params']}):\n    pass"


def assemble(p, solved):
    parts = [header(p, solved), ""]
    if p["helpers"].strip():
        parts += ["", textwrap.dedent(p["helpers"]).strip("\n"), ""]
    parts += ["", textwrap.dedent(p["solution"]).strip("\n") if solved else stub_code(p)]
    return "\n".join(parts) + harness(p)


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def run_py(code, timeout=60):
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
        f.write(code)
        path = f.name
    try:
        r = subprocess.run([sys.executable, "-I", path], capture_output=True, text=True,
                           timeout=timeout)
        return r.returncode, r.stdout, r.stderr
    finally:
        os.unlink(path)


def passed(out):
    m = re.findall(r"^Passed (\d+)/(\d+)\s*$", out, re.M)
    return (int(m[-1][0]), int(m[-1][1])) if m else None


def resolve_lines(p, scenario):
    sol = textwrap.dedent(p["solution"]).strip("\n").split("\n")
    for k, fr in enumerate(scenario["frames"]):
        at = fr.pop("at", None)
        if at is None:
            continue
        hits = [i for i, line in enumerate(sol) if at in line]
        if not hits:
            raise SystemExit(f"{p['pid']}: viz '{scenario['title']}' frame {k}: no line contains {at!r}")
        fr["line"] = hits[0] + 1
    return scenario


def card_id(q):
    return "ic" + hashlib.sha1(q.encode()).hexdigest()[:9]


def load_modules():
    mods = []
    for name in sorted(os.listdir(CONTENT)):
        if not re.match(r"p\d\d_.*\.py$", name):
            continue
        spec = importlib.util.spec_from_file_location(name[:-3], os.path.join(CONTENT, name))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        mods.append(m)
    return mods


def main():
    check_only = "--check" in sys.argv
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    mods = load_modules()
    index = {"version": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
             "tracks": [TRACK], "modules": []}
    files = {}
    problems_total = frames_total = 0
    seen_pids = set()
    for m in mods:
        M = m.MODULE
        out_probs = []
        for p in m.PROBLEMS:
            pid = p["pid"]
            if pid in seen_pids:
                raise SystemExit(f"duplicate pid {pid}")
            seen_pids.add(pid)
            if only and pid not in only and M["id"] not in only:
                continue
            path = f"{M['folder']}/{p['file']}"
            stub = assemble(p, solved=False)
            answer = assemble(p, solved=True)
            code, out, err = run_py(answer)
            got = passed(out)
            if code or not got or got[0] != got[1]:
                print(out[-3000:], err[-3000:])
                raise SystemExit(f"{pid}: reference answer does not pass ({got})")
            code, out, err = run_py(stub)
            got_stub = passed(out)
            if code or not got_stub:
                print(out[-2000:], err[-2000:])
                raise SystemExit(f"{pid}: stub does not run cleanly")
            if got_stub[0] == got_stub[1]:
                raise SystemExit(f"{pid}: the empty stub passes every test; tests are too weak")
            scen = p["viz"]() if callable(p["viz"]) else p["viz"]
            scen = scen if isinstance(scen, list) else [scen]
            scen = [resolve_lines(p, s) for s in scen]
            for s in scen:
                if len(s["frames"]) < 3:
                    raise SystemExit(f"{pid}: viz '{s['title']}' has too few frames")
            frames_total += sum(len(s["frames"]) for s in scen)
            problems_total += 1
            out_probs.append({
                "pid": pid, "title": p["title"], "kind": "code", "difficulty": p["difficulty"],
                "path": path, "stub": stub, "timeout": p["timeout"], "func": p["func"],
                "ic": p["issues"], "statement": textwrap.dedent(p["statement"]).strip(),
                "examples": p["examples"], "teach": textwrap.dedent(p["teach"]).strip(),
                "hints": [{"q": q, "a": a} for q, a in p["hints"]],
                "solution": textwrap.dedent(p["solution"]).strip("\n"),
                "approach": p["approach"], "complexity": p["complexity"],
                "viz": scen, "tests": len(p["tests"]),
            })
            files[f"practice/problems/{path}"] = stub + "\n\n# ---- Attempt log ----\n"
            files[f"practice/answers/{path}"] = answer + "\n\n# ---- Attempt log ----\n"
            print(f"  ok  {pid:38s} {got[1]:2d} tests  {sum(len(s['frames']) for s in scen):3d} frames")
        cards = [{"id": card_id(q), "q": q, "a": a} for q, a in M.get("cards", [])]
        for p in m.PROBLEMS:
            cards += [{"id": card_id(q), "q": q, "a": a, "pid": p["pid"]} for q, a in p["cards"]]
        primer = M.get("primer_viz")
        primer = primer() if callable(primer) else primer
        mod = {"id": M["id"], "track": "ic", "title": M["title"], "folder": M["folder"],
               "courses": TRACK["courses"], "lesson": textwrap.dedent(M["lesson"]).strip(),
               "problems": out_probs, "cards": cards}
        if primer:
            mod["viz"] = primer if isinstance(primer, list) else [primer]
        files[f"app/course/{M['id']}.json"] = dumps(mod)
        index["modules"].append({"id": M["id"], "track": "ic", "title": M["title"],
                                 "folder": M["folder"], "file": f"{M['id']}.json",
                                 "count": len(out_probs), "courses": TRACK["courses"],
                                 "cards": len(cards)})
    files["app/course/index.json"] = json.dumps(index, indent=1)
    print(f"{problems_total} problems, {frames_total} visualization frames, all checks passed")
    if check_only or only:
        return
    for rel, body in files.items():
        dest = os.path.join(ROOT, rel)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "w", encoding="utf-8", newline="\n") as f:
            f.write(body)
    print(f"wrote {len(files)} files")


if __name__ == "__main__":
    main()
