"""Compare how much original wording survives in Brazil and Germany at the same age.

German versions: git clone https://github.com/c3e/grundgesetz-dev raw/grundgesetz (pinned below).
It holds the 1949 text and one patch per amending law up to the 63rd, 2019. Needs the `patch` program.
Run from the repository root: python3 scripts/brazil_germany.py raw/grundgesetz [raw/gg-2020.md]
The optional file is https://raw.githubusercontent.com/bundestag/gesetze/master/g/gg/index.md,
an independent copy of the September 2020 text. Writes data/brazil-germany-text-age.json.
"""
from collections import defaultdict
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

import brazil_provisions as bp

COMMIT = "dea0774d4fc049c7ef2a4b56c5757f66750bd89d"
OUT = Path("data/brazil-germany-text-age.json")


def german_words(text):
    text = re.sub(r"(?m)^#+ .*$", "", text)
    text = re.sub(r"\]\([^)]*\)", "] ", text)  # link targets
    text = re.sub(r"\[?\(?(aufgehoben|weggefallen|gestrichen)\)?\]?", "", text)
    text = re.sub(r"(?m)^\s*(\(\d+[a-z]?\)|\d+[a-z]?\.|[a-z]{1,2}\))\s", "", text)
    text = re.sub(r"\babs\.", "absatz", text.lower())
    return re.findall(r"\w+", text)


def german(folder):
    """article -> [(date, act, words)], from the 1949 text and the patch series."""
    folder = Path(folder)
    head = subprocess.run(["git", "-C", folder, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    assert head == COMMIT, head
    history = defaultdict(list)
    with tempfile.TemporaryDirectory() as tmp:
        for f in (folder / "src").glob("*.md"):
            (Path(tmp) / f.name).write_text(f.read_text())
        def snapshot(day, act):
            for f in Path(tmp).glob("*.md"):
                w = german_words(f.read_text())
                if not history[f.stem] or history[f.stem][-1][2] != w:
                    history[f.stem].append((day, act, w))
        snapshot("1949-05-23", "original")
        for n in (folder / "src/patches/series").read_text().split():
            subprocess.run(["patch", "-s", "-p1", "--no-backup-if-mismatch", "-i", (folder / "src/patches" / n).resolve()], cwd=tmp, check=True)
            day = re.search(r"^Date: (\S+)", (folder / "meta" / (n + ".meta")).read_text(), re.M)[1]
            snapshot(day, n)
    return history


def brazilian():
    """The same shape for the body of Brazil's Constitution. Whole articles, so both countries are aligned alike."""
    arts = defaultdict(list)
    for p in bp.load():
        if p["part"] == "body":
            arts[(p["article"] or "preamble").split(",")[0]].append(p)
    listed = bp.amendments_list()
    order = sorted(listed, key=lambda a: (listed[a]["date"], a.split()[0], int(a.split()[1])))
    history = {}
    for name, group in arts.items():
        state = {id(p): bp.words(p["versions"][0][4]) if p["versions"][0][1] == ["Original"] else [] for p in group}
        steps = [(bp.START, "original", [w for p in group for w in state[id(p)]])]
        for act in order:
            for p in group:
                for v in p["versions"]:
                    if v[2] == act:
                        state[id(p)] = bp.words(v[4])
            now = [w for p in group for w in state[id(p)]]
            if now != steps[-1][2]:
                steps.append((listed[act]["date"], act, now))
        history[name] = steps
    return history


def by_age(history, start, ages):
    traced, original = [], 0
    for steps in history.values():
        day, act, text = steps[0]
        births = [act] * len(text)
        original += len(text) if act == "original" else 0
        points = [(0 if act == "original" else bp.years(start, day), births)]
        for day, act, new in steps[1:]:
            births = bp.align(text, births, new, act)
            text = new
            points.append((bp.years(start, day), births))
        traced.append(points)
    out = []
    for age in ages:
        now = [next((b for t, b in reversed(p) if t <= age), []) for p in traced]
        kept = sum(x == "original" for b in now for x in b)
        total = sum(map(len, now))
        out.append(dict(age=age, original_words_kept=round(kept / original, 4), text_that_is_original=round(kept / total, 4), size=round(total / original, 4)))
    acts = {(d, a) for steps in history.values() for d, a, _ in steps if a != "original"}
    return dict(words_original=original, amending_laws=[sum(bp.years(start, d) <= age for d, _ in acts) for age in ages], ages=out)


def main(folder, later=None):
    de = german(folder)
    ages = [10, 20, 30, 38]
    out = dict(germany=by_age(de, "1949-05-23", ages + [50, 60, 69]), brazil=by_age(brazilian(), bp.START, ages))
    if later:
        # Amendments 64 and 65 came after the last patch. Only their articles should differ.
        text = Path(later).read_text().split("### Anhang EV")[0]
        parts = re.split(r"(?m)^#+ Art (\S+).*$", text)
        other = {parts[i].zfill(3) if parts[i].isdigit() else re.sub(r"^\d+", lambda m: m[0].zfill(3), parts[i]): german_words(re.sub(r"\\", "", parts[i + 1])) for i in range(1, len(parts) - 1, 2)}
        differ = sorted(k for k in other if k in de and de[k][-1][2] != other[k])
        new = {"072", "104a", "105", "125b", "143h"}
        total = sum(len(w) for k, w in other.items() if k not in new)
        lost = sum(x is None for k, w in other.items() if k not in new for x in bp.align(de[k][-1][2], [1] * len(de[k][-1][2]), w, None))
        out["germany_check"] = dict(words=total, words_not_in_patched_text=lost, share=round(lost / total, 4), articles=len(other), same=sum(k in de and de[k][-1][2] == other[k] for k in other), differ=differ, missing=sorted(set(other) - set(de)))
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out))


if __name__ == "__main__":
    main(*sys.argv[1:])
