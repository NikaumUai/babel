"""Compare the Senate's version history with the Chamber of Deputies' own texts and amendment notes.

Download the two Chamber pages first (see docs/BRAZIL-1988.md) and pass their folder:
python3 scripts/brazil_crosscheck.py raw/camara
Writes data/brazil-1988-crosscheck.json with counts and every disagreement.
"""
from collections import Counter
import html
import json
from pathlib import Path
import random
import re
import sys

import brazil_provisions as bp

OUT = Path("data/brazil-1988-crosscheck.json")
ORIGINAL, CURRENT = "publicacaooriginal-1-pl.html", "normaatualizada-pl.html"
ACT = r"Emendas? (?:Constitucional(?:is)?)(?P<rev> de Revisão)? nº (?P<n>\d+)"
LABELS = [("art", re.compile(r"^Art\. ?(\d+)\.?\s?[ºo°ª]?(?:\s?-\s?([A-Z]{1,2})\b)?\.?\s*")),
          ("par", re.compile(r"^§\s?(\d+)\.?\s?[ºo°ª]?(?:\s?-\s?([A-Z]{1,2})\b)?\.?\s*")),
          ("par", re.compile(r"^(Parágrafo único)()\.?\s*")),
          ("inc", re.compile(r"^([IVXLCDM]+)(?:\s?-\s?([A-Z]{1,2}))?\s?[-–.]\s*")),
          ("ali", re.compile(r"^([a-z]{1,2})()\)\s*"))]
DEPTH = dict(art=0, par=1, inc=2, ali=3)


def lines(path):
    text = Path(path).read_text(encoding="utf-8")
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"(?i)</p>|<br\s*/?>|</center>|</h\d>|</div>", "\n", text)
    text = html.unescape(re.sub(r"<[^>]+>", "", text)).replace("\xa0", " ")
    text = re.sub(r"(?<=[;.:]) +(?=(?:e )?[b-z]\) )", "\n", text)  # the 1988 page runs letters together
    return [re.sub(r"\s+", " ", x).strip() for x in text.split("\n") if x.strip()]


def label(text):
    for level, pattern in LABELS:
        m = pattern.match(text)
        if m:
            key = "u" if m[1] == "Parágrafo único" else m[1]
            return level, key + ("-" + m[2] if m[2] else ""), text[m.end():]
    return None


def split_notes(text):
    """Separate the trailing editorial notes from the legal text."""
    notes = []
    while text.endswith(")"):
        depth = 0
        for i in range(len(text) - 1, -1, -1):
            depth += (text[i] == ")") - (text[i] == "(")
            if depth == 0:
                break
        note = text[i:]
        if not re.match(r"\([“\"]?(Vide|Caput|Parágrafo|Inciso|Alínea|Artigo|Revogad|Primitiv|Expressão|Item|Numeração|Reincl|Dispositivo|Antig|Ver |Declarad|Suprimid|Prazo|Mantid)", note):
            break
        notes.insert(0, note)
        text = text[:i].strip()
    return text, notes


SCOPE = [("(Artigo", "art"), ("(Parágrafo", "par"), ("(Inciso", "inc"), ("(Alínea", "ali")]


def chamber(path):
    """Label path -> [text, notes]. A note about a whole article is kept under (part, article, "*", "", "").

    The Chamber prints a note after the last line of the part it speaks about, and its first word
    says which part that is.
    """
    part, where, out, last = "body", {}, {}, None
    for line in lines(path):
        if "DISPOSIÇÕES CONSTITUCIONAIS TRANSITÓRIAS" in line and line.upper() == line:
            part, where, last = "adct", {}, None
            continue
        found = label(line)
        if found and (found[0] == "art" or "art" in where):
            level, key, rest = found
            where = {k: v for k, v in where.items() if DEPTH[k] < DEPTH[level]} | {level: key}
            last = (part, *(where.get(k, "") for k in DEPTH))
            text, notes = split_notes(rest)
            if last not in out:
                out[last] = [text, notes]
        elif last and line.startswith("("):
            out[last][1] += split_notes(line)[1]
        elif last and line.upper() == line and len(line) > 3:
            last = None
    placed = {k: [text, []] for k, (text, _) in out.items()}
    for k, (_, notes) in out.items():
        for note in notes:
            level = next((x for start, x in SCOPE if note.startswith(start)), None)
            home = k
            if level == "art":
                home = (k[0], k[1], "*", "", "")
            elif level:
                home = tuple(v if i <= DEPTH[level] + 1 else "" for i, v in enumerate(k))
            placed.setdefault(home, ["", []])[1].append(note)
    return placed


def senate(rows, original):
    """The same label paths from the Senate file, at the start or today."""
    pick = 0 if original else -1
    index = {(r["part"], r["id"]): r for r in rows}
    out = {}
    for r in rows:
        if r["kind"] == "preamble" or (original and r["versions"][0][1] != ["Original"]):
            continue
        if not original and "Suppression_By_Moviment" in r["versions"][-1][1]:
            continue
        where, node = {}, r
        while node:
            v = node["versions"][pick]
            if node["kind"] != "caput":
                name = v[3] or node["versions"][0][3]
                if node["kind"] == "item" and not re.search(r"[-–.]\s*$", name):
                    name += " -"
                found = label(name)
                if found:
                    where[found[0]] = found[1]
            node = index.get((node["part"], node["parent"]))
        art = label(r["article_name"])
        where["art"] = art[1] if art else "?"
        out[r["part"], *(where.get(k, "") for k in DEPTH)] = r
    return out


def acts(note):
    return [("ECR " if m["rev"] else "EC ") + m["n"] for m in re.finditer(ACT, note)]


def expected(notes, above):
    """What the Chamber says: who added the provision and every act it names for its wording or repeal.

    A part without a note of its own follows the note of the nearest part above it that has one.
    """
    notes = [n for n in notes if not n.startswith("(Vide")]
    born, later = None, []
    for note in notes:
        body = re.split(r", (?:e )?declarad", note)[0]
        for piece in re.split(r"(?:, e |, | e )(?=(?:com |revogad|transformad|renumerad|acrescid|reposicionad))", body):
            a = acts(piece)
            if "mesma Emenda" in piece and born:
                later.append(born)
            elif a and "acrescid" in piece:
                born = a[0]
            elif a and ("redação" in piece or "evogad" in piece or "uprimid" in piece):
                later += a[:1]
    if not notes and above:
        return expected(above[0], above[1:])
    return born, later


def above(k, pages):
    """Notes on the parts that contain this one, nearest first."""
    part, art, par, inc, ali = k
    chain = [(part, art, par, inc, "")] if ali else []
    chain += [(part, art, par, "", "")] if (ali or inc) and par else []
    chain += [(part, art, "*", "", "")]
    return [pages[c][1] for c in chain if c != k and c in pages]


def main(folder):
    folder = Path(folder)
    rows = json.loads(bp.gzip.open(bp.ARCHIVE).read())["provisions"]
    traced = {(r["part"], r["versions"][-1][3], r["id"].split(",")[0], r["parent"]): r for r in map(bp.trace, bp.load())}
    find = lambda r: traced.get((r["part"], r["versions"][-1][3], r["id"].split(",")[0], r["parent"]))
    report = {}
    # 1. Two official copies of the same 1988 text.
    a, b = {k: v for k, v in chamber(folder / ORIGINAL).items() if k[2] != "*"}, senate(rows, True)
    same = set(a) & set(b)
    diff = [k for k in same if bp.words(a[k][0]) != bp.words(b[k]["versions"][0][4])]
    total = sum(len(bp.words(b[k]["versions"][0][4])) for k in same)
    changed = sum(sum(x == "new" for x in bp.align(bp.words(b[k]["versions"][0][4]), ["old"] * len(bp.words(b[k]["versions"][0][4])), bp.words(a[k][0]), "new")) for k in diff)
    report["original_text"] = dict(chamber=len(a), senate=len(b), matched=len(same), wording_differs=len(diff), words=total, words_that_differ=changed,
                                   only_chamber=sorted(map(list, set(a) - set(b))), only_senate=sorted(map(list, set(b) - set(a))),
                                   examples=[[list(k), a[k][0], b[k]["versions"][0][4]] for k in sorted(diff)])
    first_page = a
    # 2. Today's text and the Chamber's notes.
    a, b = chamber(folder / CURRENT), senate(rows, False)
    same = sorted(k for k in a if k in b)
    pages = {k: v for k, v in a.items() if k[2] != "*"}
    result, wrong, text_diff, checked = Counter(), [], [], []
    for k in same:
        r = find(b[k])
        if r is None:
            result["not traced"] += 1
            continue
        text, notes = a[k]
        born, later = expected(notes, above(k, a))
        mine_born = None if r["original"] else r["born_by"]
        mine = [x[2] for x in r["events"]]
        now, theirs = r["now"], bp.words(text)
        if now != theirs and (now or not notes):
            text_diff.append([list(k), text, r["versions"][-1][4]])
        latest_c = (later or [born])[-1]
        latest_s = (mine or [mine_born])[-1]
        ok = latest_c == latest_s
        result["agree" if ok else "disagree"] += 1
        if born:
            result["birth named by the Chamber"] += 1
            result["birth agrees"] += born == mine_born
        checked.append((k, notes or ["(from above)", *next((n for n in above(k, a) if any(not x.startswith("(Vide") for x in n)), [])], born, later, mine_born, mine, ok))
        if not ok and k in first_page and bp.words(first_page[k][0]) == theirs:
            result["disagree, but both Chamber pages show the same words"] += 1
            result["of these, 1988 provisions counted as intact"] += r["original"] and not mine
        if not ok:
            wrong.append([list(k), notes or ["(from above)", *sum(above(k, a), [])], [mine_born, mine]])
    with_note = [c for c in checked if c[2] or c[3] or c[4] or c[5]]
    births = [[list(c[0]), c[1], [c[4], c[5]]] for c in checked if c[2] and c[2] != c[4]]
    report["amendment_notes"] = dict(chamber=len(pages), senate=len(b), matched=len(same), **result,
                                     amended_provisions=len(with_note), amended_agree=sum(c[-1] for c in with_note),
                                     only_chamber=sorted(map(list, set(pages) - set(b))), only_senate=sorted(map(list, set(b) - set(pages))), disagreements=wrong, birth_disagreements=births)
    report["current_text"] = dict(matched=len(same), wording_differs=len(text_diff), examples=text_diff)
    random.seed(1988)
    report["sample_for_reading"] = [[list(c[0]), c[1], [c[4], c[5]]] for c in random.sample(with_note, 60)]
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n")
    for k, v in report.items():
        if isinstance(v, dict):
            print(k, {x: (y if not isinstance(y, list) else len(y)) for x, y in v.items()})


if __name__ == "__main__":
    main(sys.argv[1])
