"""Building blocks for trainer content.

Every problem in content/ is a plain dict made with problem(). Every
visualization is recorded by a tracer function that runs the algorithm for
real and calls Viz.frame() at each interesting step, so the pictures can never
drift away from what the code actually does.
"""

import copy
import json


# ---------------------------------------------------------------------------
# Panels: one picture inside a frame. Each returns a small JSON-able dict.
# The renderer in app/viz.js draws them; keys are kept short on purpose.
# ---------------------------------------------------------------------------

KEEP = {"items", "rows", "cells", "values", "nodes", "edges", "shapes", "next"}


def _clean(d):
    return {k: v for k, v in d.items() if k in KEEP or v not in (None, [], {}, "")}


def _plain(x):
    """Turn values into something JSON can hold and the renderer can print."""
    if isinstance(x, (str, int, float, bool)) or x is None:
        return x
    if isinstance(x, (list, tuple)):
        return [_plain(v) for v in x]
    if isinstance(x, (set, frozenset)):
        return sorted((_plain(v) for v in x), key=repr)
    if isinstance(x, dict):
        return {str(k): _plain(v) for k, v in x.items()}
    return repr(x)


def array(label, items, ptr=None, hl=None, ok=None, bad=None, dim=None, sel=None,
          rng=None, idx=True, note=None):
    """A row of boxes. ptr maps a pointer name to an index (or a list of names
    to one index). rng=(lo, hi) shades the live window, inclusive."""
    p = {}
    for name, i in (ptr or {}).items():
        if i is None:
            continue
        p[name] = i
    return _clean({"k": "array", "label": label, "items": _plain(list(items)),
                   "ptr": p, "hl": hl, "ok": ok, "bad": bad, "dim": dim, "sel": sel,
                   "rng": list(rng) if rng else None, "noidx": None if idx else True,
                   "note": note})


def table(label, rows, hl=None, ok=None, bad=None, cols=None, note=None):
    """A key/value table (a dict). rows is a dict or a list of (key, value)."""
    if isinstance(rows, dict):
        rows = list(rows.items())
    return _clean({"k": "map", "label": label,
                   "rows": [[_plain(k), _plain(v)] for k, v in rows],
                   "hl": _plain(hl or []), "ok": _plain(ok or []), "bad": _plain(bad or []),
                   "cols": cols, "note": note})


def chips(label, items, hl=None, ok=None, bad=None, note=None, keep_order=False):
    """A set, drawn as chips. Sorted unless keep_order."""
    items = list(items) if keep_order else sorted(items, key=lambda v: (str(type(v)), v))
    return _clean({"k": "set", "label": label, "items": _plain(items),
                   "hl": _plain(hl or []), "ok": _plain(ok or []), "bad": _plain(bad or []),
                   "note": note})


def stack(label, items, hl_top=False, ok=False, bad=False, note=None, top_label="top"):
    """A stack, bottom first in items, drawn with the top at the top."""
    return _clean({"k": "stack", "label": label, "items": _plain(list(items)),
                   "hl": True if hl_top else None, "ok": True if ok else None,
                   "bad": True if bad else None, "note": note, "top": top_label})


def variables(*pairs, label=None):
    """Named values. The renderer flags any value that changed since the last frame."""
    return _clean({"k": "vars", "label": label,
                   "items": [[str(n), _plain(v)] for n, v in pairs]})


def linked(label, values, nxt=None, ptr=None, hl=None, ok=None, bad=None, dim=None,
           note=None, head=0, sel=None):
    """A linked list. values[i] is node i. nxt[i] is the index node i points to
    (None for null); default is i+1 with the last pointing to null."""
    n = len(values)
    if nxt is None:
        nxt = [i + 1 if i + 1 < n else None for i in range(n)]
    return _clean({"k": "list", "label": label, "items": _plain(values), "next": nxt,
                   "ptr": {k: v for k, v in (ptr or {}).items()},
                   "hl": hl, "ok": ok, "bad": bad, "dim": dim, "sel": sel, "note": note,
                   "head": head})


def tree(label, nodes, root, hl=None, ok=None, bad=None, dim=None, notes=None,
         edge_hl=None, binary=True, note=None, sel=None):
    """A tree. nodes maps id -> (value, [child ids]). For a binary tree the
    child list is [left, right] with None for a missing child."""
    out = {str(i): {"v": _plain(v), "c": [None if c is None else str(c) for c in kids]}
           for i, (v, kids) in nodes.items()}
    return _clean({"k": "tree", "label": label, "nodes": out, "root": str(root),
                   "hl": [str(x) for x in (hl or [])], "ok": [str(x) for x in (ok or [])],
                   "bad": [str(x) for x in (bad or [])], "dim": [str(x) for x in (dim or [])],
                   "sel": [str(x) for x in (sel or [])],
                   "notes": {str(k): v for k, v in (notes or {}).items()},
                   "ehl": [[str(a), str(b)] for a, b in (edge_hl or [])],
                   "bin": True if binary else None, "note": note})


def graph(label, nodes, edges, pos=None, colors=None, hl=None, ok=None, bad=None,
          dim=None, notes=None, edge_hl=None, directed=False, note=None, sel=None):
    """An undirected (or directed) graph. pos maps node -> (x, y) in a 0..100 box."""
    return _clean({"k": "graph", "label": label, "nodes": [str(n) for n in nodes],
                   "edges": [[str(a), str(b)] for a, b in edges],
                   "pos": {str(k): list(v) for k, v in (pos or {}).items()},
                   "colors": {str(k): v for k, v in (colors or {}).items() if v is not None},
                   "hl": [str(x) for x in (hl or [])], "ok": [str(x) for x in (ok or [])],
                   "bad": [str(x) for x in (bad or [])], "dim": [str(x) for x in (dim or [])],
                   "sel": [str(x) for x in (sel or [])],
                   "notes": {str(k): v for k, v in (notes or {}).items()},
                   "ehl": [[str(a), str(b)] for a, b in (edge_hl or [])],
                   "dir": True if directed else None, "note": note})


def grid(label, cells, rows=None, cols=None, hl=None, ok=None, bad=None, dim=None,
         row_title=None, col_title=None, note=None):
    """A 2-D table such as a DP table. hl/ok/bad are lists of (r, c)."""
    return _clean({"k": "grid", "label": label, "cells": _plain(cells),
                   "rows": _plain(rows), "cols": _plain(cols),
                   "hl": [list(x) for x in (hl or [])], "ok": [list(x) for x in (ok or [])],
                   "bad": [list(x) for x in (bad or [])], "dim": [list(x) for x in (dim or [])],
                   "rt": row_title, "ct": col_title, "note": note})


def rects(label, shapes, note=None, span=None):
    """Rectangles on a grid. shapes: list of dicts x, y, w, h, name, tone."""
    return _clean({"k": "rects", "label": label, "shapes": shapes, "span": span, "note": note})


def bars(label, values, labels=None, hl=None, ok=None, note=None, target=None):
    """A bar chart, for counts and distributions."""
    return _clean({"k": "bars", "label": label, "values": _plain(values),
                   "labels": _plain(labels or list(range(len(values)))),
                   "hl": hl, "ok": ok, "target": target, "note": note})


def text(body, tone=None):
    """A callout box. tone: None, 'ok', 'bad' or 'hl'."""
    return _clean({"k": "text", "text": body, "tone": tone})


# ---------------------------------------------------------------------------
# A recorded walkthrough
# ---------------------------------------------------------------------------

class Viz:
    """Collects frames for one scenario. at= names a line of the reference
    solution by a substring; the build resolves it to a line number and fails
    loudly if the substring isn't found, so code highlights stay honest."""

    def __init__(self, title, intro=""):
        self.title = title
        self.intro = intro
        self.frames = []

    def frame(self, cap, *panels, at=None):
        self.frames.append({"cap": cap, "panels": copy.deepcopy(list(panels)), "at": at})
        return self

    def out(self):
        return {"title": self.title, "intro": self.intro, "frames": self.frames}


# ---------------------------------------------------------------------------
# Problems and modules
# ---------------------------------------------------------------------------

def problem(**kw):
    """One problem. Required: pid, title, file, difficulty, func, statement,
    tests, solution, teach, hints, viz. See content/p01_hashing.py for a full
    example of every field."""
    need = ["pid", "title", "file", "difficulty", "func", "statement", "tests",
            "solution", "teach", "hints", "viz"]
    miss = [k for k in need if k not in kw]
    if miss:
        raise ValueError(f"{kw.get('pid', '?')}: missing {miss}")
    kw.setdefault("params", None)
    kw.setdefault("stub_code", None)
    kw.setdefault("helpers", "")
    kw.setdefault("call", None)
    kw.setdefault("same", None)
    kw.setdefault("show", None)
    kw.setdefault("cards", [])
    kw.setdefault("approach", "")
    kw.setdefault("complexity", "")
    kw.setdefault("issues", [])
    kw.setdefault("timeout", 10)
    kw.setdefault("examples", [])
    return kw


def dumps(x):
    return json.dumps(x, ensure_ascii=False, separators=(",", ":"))
