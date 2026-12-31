"""How much did a text change by copying, and how much by translation?

  python3 scripts/text_change.py report     rebuild results.json offline from the stored tables, about 10 seconds
  python3 scripts/text_change.py fetch      download the sources at fixed versions to raw/text-change, needs git
  python3 scripts/text_change.py collate    compare every copy with the reference, word by word
  python3 scripts/text_change.py translate  play the careful reader on every translation
  python3 scripts/text_change.py tables     write the word list with the printed texts and one grade per translation
  python3 scripts/text_change.py verify     second transcriptions, planted changes and the two-Bible test
  python3 scripts/text_change.py sample     draw the rows for rereading
  python3 scripts/text_change.py page       write the data of the public word pages

Only report runs without raw/text-change. Only numpy is needed. The spelling and transcription code is shared with scripts/family_tree.py on
a sister branch. The rules follow research/how-texts-changed/PLAN.md.
"""
import collections
import csv
import gzip
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
import unicodedata
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "raw/text-change"
OUT = ROOT / "research/how-texts-changed"
TEI = "{http://www.tei-c.org/ns/1.0}"
LETTERS = {"Romans": ("ROM", 45), "Galatians": ("GAL", 48), "Ephesians": ("EPH", 49)}
SEED = 20261230

# ---------------------------------------------------------------- spelling

# Sacred names are written as first and last letters. Endings follow the full word.
SACRED = dict(p.split(":") for p in """
θσ:θεοσ θυ:θεου θω:θεω θν:θεον θε:θεε κσ:κυριοσ κυ:κυριου κω:κυριω κν:κυριον κε:κυριε
χσ:χριστοσ χυ:χριστου χω:χριστω χν:χριστον χρσ:χριστοσ χρυ:χριστου χρω:χριστω χρν:χριστον
υσ:υιοσ υυ:υιου υω:υιω υν:υιον υισ:υιοσ υιυ:υιου υιν:υιον υιω:υιω
ισ:ιησουσ ιυ:ιησου ιν:ιησουν ιησ:ιησουσ ιηυ:ιησου ιην:ιησουν
πνα:πνευμα πνσ:πνευματοσ πνοσ:πνευματοσ πνατοσ:πνευματοσ πνι:πνευματι πνατι:πνευματι πντα:πνευματα
πνατα:πνευματα πνων:πνευματων πνατων:πνευματων πνασι:πνευμασι πνασιν:πνευμασιν πνικοι:πνευματικοι
πνικοσ:πνευματικοσ πνικον:πνευματικον πνικη:πνευματικη πνικησ:πνευματικησ πνικην:πνευματικην
πνικα:πνευματικα πνικοισ:πνευματικοισ πνικαισ:πνευματικαισ
πηρ:πατηρ πρσ:πατροσ πρι:πατρι πρα:πατερα περ:πατερ πρεσ:πατερεσ πρων:πατερων πρασ:πατερασ πρικων:πατρικων
πρ:πατηρ πρια:πατρια ιημ:ιερουσαλημ ιηα:ισραηλ σριου:σωτηριου επουνιοισ:επουρανιοισ επουνιοσ:επουρανιοσ επουνιων:επουρανιων επουνιον:επουρανιον ουνιω:ουρανιω επουνια:επουρανια
ανινον:ανθρωπινον ιηλιτησ:ισραηλιτησ ιηλιται:ισραηλιται ισηλ:ισραηλ χωι:χριστω θωι:θεω κωι:κυριω ανινοσ:ανθρωπινοσ ανινωσ:ανθρωπινωσ
μηρ:μητηρ μρσ:μητροσ μρι:μητρι μρα:μητερα σηρ:σωτηρ σρσ:σωτηροσ σρι:σωτηρι σρα:σωτηρα σρια:σωτηρια σριαν:σωτηριαν σριασ:σωτηριασ
ανοσ:ανθρωποσ ανσ:ανθρωποσ ανου:ανθρωπου ανω:ανθρωπω ανον:ανθρωπον ανοι:ανθρωποι ανων:ανθρωπων ανοισ:ανθρωποισ ανουσ:ανθρωπουσ ανε:ανθρωπε
ουνοσ:ουρανοσ ουνου:ουρανου ουνω:ουρανω ουνον:ουρανον ουνοι:ουρανοι ουνων:ουρανων ουνοισ:ουρανοισ ουνουσ:ουρανουσ
στροσ:σταυροσ στρου:σταυρου στρω:σταυρω στρον:σταυρον εστρωσαν:εσταυρωσαν εστρωται:εσταυρωται
εστρωμενοσ:εσταυρωμενοσ συνεστρωμαι:συνεσταυρωμαι συνεστρωθη:συνεσταυρωθη
δαδ:δαυιδ ιηλ:ισραηλ ισλ:ισραηλ ιλημ:ιερουσαλημ ιηλμ:ιερουσαλημ ιηλημ:ιερουσαλημ ιω:ιωαννησ ιωησ:ιωαννησ
""".split())
SHORT = {w: full for full, forms in {
    "αλλα": "αλλ", "δε": "δ", "δια": "δι", "απο": "απ αφ", "επι": "επ εφ", "μετα": "μετ μεθ", "κατα": "κατ καθ",
    "παρα": "παρ", "υπο": "υπ υφ", "ουδε": "ουδ", "μηδε": "μηδ", "ουτε": "ουτ", "τε": "τ", "ουκ": "ου ουχ ουχι",
    "εκ": "εξ εγ", "ουτωσ": "ουτω", "ινα": "ιν", "αχρι": "αχρισ", "μεχρι": "μεχρισ"}.items() for w in forms.split()}


def plain(text):
    """Lower case, no accents or breathings, one form of sigma, final line read as nu."""
    text = text.replace("¯", "ν")
    text = "".join(c for c in unicodedata.normalize("NFD", text) if not unicodedata.combining(c))
    return re.sub(r"[^α-ωϛϙϡ]", "", text.lower().replace("ς", "σ").replace("ϲ", "σ"))


def level(word):
    """Remove spelling habits that carry no meaning."""
    word = SHORT.get(word, word)
    word = re.sub(r"(ω|η)ι$", r"\1", word)
    word = word.replace("ει", "ι").replace("αι", "ε").replace("ττ", "σσ")
    if len(word) > 3 and re.search(r"([σξψ]ι|(?<![ιο])εστι|ε)ν$", word):
        word = word[:-1]
    word = re.sub("^(συ|παλι)ν(?=[σζρ])", r"\1", word)
    word = re.sub("(?<=.)ν(?=[κγχ])", "γ", word)
    word = re.sub("(?<=.)ν(?=[πβφμψ])", "μ", word)
    word = re.sub("(?<=.)ν(?=λ)", "λ", word)
    return re.sub(r"(.)\1+", r"\1", word)


def loose(word):
    """Collapse all sounds that late Greek merged. Used only when the result is not a known word."""
    return re.sub("οι|η|υ", "ι", word.replace("ω", "ο").replace("ου", "U"))



# ---------------------------------------------------------------- transcriptions

SKIP = {TEI + t for t in ("note", "fw", "surplus", "pc")}


def word(node):
    """(plain word, preserved?). A word is lost when an editor supplied half of it or more."""
    letters, lost, sacred = [], 0, False

    def walk(n, supplied):
        nonlocal lost, sacred
        if n.tag in SKIP:
            return
        supplied = supplied or n.tag == TEI + "supplied"
        if n.tag == TEI + "gap":
            lost += 2
        sacred = sacred or (n.tag == TEI + "abbr" and n.get("type") == "nomSac")
        for text, inner in [(n.text, supplied)] + [(c, None) for c in n]:
            if isinstance(text, str):
                letters.append(text)
                lost += len(plain(text)) if inner else 0
            elif text is not None:
                walk(text, supplied)
                if text.tail:
                    letters.append(text.tail)
                    lost += len(plain(text.tail)) if supplied else 0
    walk(node, False)
    out = plain("".join(letters))
    if sacred:
        out = SACRED.get(out, out)
    return out, bool(out) and lost * 2 < len(out)


def words(node, corrected):
    """Words of one verse as first written, or after the last correction. None marks a gap."""
    if node.tag in SKIP or (not corrected and node.tag == TEI + "seg" and node.get("type") == "margin"):   # notes in the margin, not text
        return
    if node.tag == TEI + "w":
        yield word(node)
        return
    if node.tag == TEI + "gap":
        yield None
        return
    if node.tag == TEI + "app":
        first = [r for r in node if r.get("type") == "orig"]
        later = [r for r in node if r.get("type") == "corr"]
        for reading in (later[-1:] if corrected and later else first[:1]):
            for child in reading:
                yield from words(child, corrected)
        return
    for child in node:
        yield from words(child, corrected)


def verses(data, corrected=False):
    """{verse: [(word, preserved)], or None at gaps} for one transcription."""
    data = re.sub(rb"<!DOCTYPE[^\[>]*(\[.*?\])?\s*>", b"", data, count=1, flags=re.S)
    data = re.sub(rb"&(?!amp;|lt;|gt;|quot;|apos;|#)\w+;", b"", data)
    out = {}
    for ab in ET.fromstring(data).iter(TEI + "ab"):
        name = ab.get("n") or ""
        match = re.fullmatch(r"(?:\w+\.|B\d+K)(\d+)(?:\.|V)(\d+)", name)
        if not match:
            continue
        key = tuple(map(int, match.groups()))
        found = list(words(ab, corrected))
        if ab.get("part") in ("M", "F") and key in out:
            out[key] = out[key] + found
        elif key not in out or len(found) > len(out[key]):
            out[key] = found
    return out


# ---------------------------------------------------------------- pairing words

def edits(a, b, cache={}):
    """Edit distance as a share of the longer word."""
    if (a, b) not in cache:
        row = list(range(len(b) + 1))
        for i, x in enumerate(a, 1):
            last, row[0] = row[0], i
            for j, y in enumerate(b, 1):
                last, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, last + (x != y))
        cache[a, b] = row[-1] / max(len(a), len(b), 1)
    return cache[a, b]


def align(copy, base):
    """Cheapest pairing of two word lists. Returns [(copy index or None, base index or None)]."""
    n, m = len(copy), len(base)
    cost = np.zeros((n + 1, m + 1))
    cost[:, 0], cost[0] = np.arange(n + 1), np.arange(m + 1)
    step = lambda i, j: 0 if copy[i] == base[j] else 0.4 + 1.4 * edits(copy[i], base[j])
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost[i, j] = min(cost[i - 1, j - 1] + step(i - 1, j - 1), cost[i - 1, j] + 1, cost[i, j - 1] + 1)
    i, j, pairs = n, m, []
    while i or j:
        if i and j and abs(cost[i, j] - cost[i - 1, j - 1] - step(i - 1, j - 1)) < 1e-9:
            i, j = i - 1, j - 1
            pairs.append((i, j))
        elif i and abs(cost[i, j] - cost[i - 1, j] - 1) < 1e-9:
            i -= 1
            pairs.append((i, None))
        else:
            j -= 1
            pairs.append((None, j))
    return pairs[::-1]


# ---------------------------------------------------------------- the reference and the word lists

CONTENT = {"noun", "verb", "adj", "adv", "num"}
NEGATIVE = {"ου", "μη", "ουχι", "ουδε", "μηδε", "ουκετι", "μηκετι", "ουτε", "μητε", "ουδεισ", "μηδεισ", "ουδεποτε", "μηδεποτε"}
BLANK = ("", "", "")


def grammar(code):
    """'V-AAP-GSM' becomes (person, number, mood, rest). Only the first three can change the meaning rule."""
    parts = code.upper().split("-")
    person = number = mood = ""
    rest = []
    if parts[0] == "V" and len(parts) > 1:
        tense = parts[1].lstrip("2")
        mood = tense[2:3]
        rest.append(tense[:2])
        if len(parts) > 2:
            tail = parts[2]
            if tail[:1] in "123":
                person, number = tail[0], tail[1:2]
            else:
                number = tail[1:2]
                rest.append(tail[:1] + tail[2:3])
    elif len(parts) > 1:
        tail = parts[1]
        if tail[:1] in "123":
            person, tail = tail[0], tail[1:]
        number = tail[1:2]
        rest.append(tail[:1] + tail[2:3] + ("" if len(parts) < 3 or parts[2] not in "CS" else parts[2]))
    return person, number, mood, "".join(rest)


def reference():
    """Every word of the SBL Greek New Testament as a dict, in order."""
    with open(RAW / "macula/SBLGNT/tsv/macula-greek-SBLGNT.tsv", encoding="utf8") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE))
    mixed = {plain(r["lemma"]) for r in rows if r["class"] in ("conj", "prep", "ptcl")}
    words = []
    for r in rows:
        lemma, kind = plain(r["lemma"].split("(")[0]), r["class"]
        words.append({"id": r["xml:id"][1:], "text": r["text"], "after": r["after"], "form": plain(r["text"]), "lemma": lemma,
                      "head": r["lemma"], "kind": kind, "code": r["morph"], "strong": int(re.match(r"\d+", r["strong"] or "0").group()),
                      "groups": tuple(r["domain"].split()), "gloss": r["gloss"], "name": r["type"] == "proper", "sense": r["english"],
                      "content": kind in CONTENT and lemma not in NEGATIVE and not (kind == "adv" and lemma in mixed)})
        words[-1]["level"] = level(words[-1]["form"])
    return words


class Lexicon:
    """Known Greek forms, from three printed texts with grammar. Levelled spelling -> {(dictionary form, code)}."""

    def __init__(self, words):
        self.forms = collections.defaultdict(set)
        self.kind, self.groups = {}, collections.defaultdict(set)
        number = {}
        kinds = collections.defaultdict(collections.Counter)
        for w in words:
            self.forms[w["level"]].add((w["lemma"], w["code"]))
            kinds[w["lemma"]][w["kind"]] += 1
            self.groups[w["lemma"]].update(w["groups"])
            number.setdefault(w["strong"], w["lemma"])
        self.kind = {k: c.most_common(1)[0][0] for k, c in kinds.items()}
        first = {"N": "noun", "V": "verb", "A": "adj", "T": "det", "P": "pron", "R": "pron", "D": "pron", "I": "pron", "X": "pron", "F": "pron",
                 "K": "pron", "Q": "pron", "C": "pron", "S": "pron", "ADV": "adv", "CONJ": "conj", "PREP": "prep", "PRT": "ptcl", "COND": "conj",
                 "INJ": "intj", "HEB": "noun", "ARAM": "noun"}
        for path in sorted((RAW / "byz").glob("*.csv")):
            for text in path.read_text(encoding="utf8").splitlines()[1:]:
                for form, strong, code in re.findall(r"([α-ωςϲ]+) (?:\d+ )*?(\d+) (?:\d+ )*\{([^}]+)\}", text):
                    lemma = number.get(int(strong))
                    if lemma:
                        self.forms[level(plain(form))].add((lemma, code))
        for path in sorted((RAW / "tagnt").glob("*.txt")):
            for line in path.read_text(encoding="utf8").splitlines():
                cells = line.split("\t")
                if len(cells) < 5 or "#" not in cells[0] or "=" not in cells[3]:
                    continue
                strong, code = cells[3].split("=", 1)
                digits = re.match(r"G(\d+)", strong)
                if not digits:
                    continue
                own = plain(cells[4].split("=")[0].split(",")[0])
                lemma = number.get(int(digits.group(1)), own)
                code = code.split("+")[0].strip()
                self.forms[level(plain(cells[1].split("(")[0]))].add((lemma, code))
                self.kind.setdefault(lemma, first.get(code.split("-")[0], "noun"))

        path = OUT / "forms.tsv"   # attested forms missing from the printed texts, looked up one by one
        for line in path.read_text(encoding="utf8").splitlines()[1:] if path.exists() else []:
            form, lemma, code = line.split("\t")[:3]
            self.forms[level(form)].add((lemma, code))
            self.kind.setdefault(lemma, first.get(code.split("-")[0], "noun"))

    def near(self, a, b):
        return bool(self.groups.get(a, set()) & self.groups.get(b, set()))

    def is_content(self, lemma):
        return self.kind.get(lemma) in CONTENT and lemma not in NEGATIVE


# ---------------------------------------------------------------- rules for one word

RULES = ["same", "spelling", "order", "article", "connective", "shade", "meaning", "unknown"]
KEPT, NEAR, OTHER, MISSING, UNKNOWN = range(5)
GRADES = ["kept", "near", "different", "missing", "unknown"]


PRONOUNS = {"ημετεροσ", "υμετεροσ"}   # "our" and "your" sounded alike and both make sense


def lost_word(lemma, kind, content):
    """Rule for a word that was dropped or added."""
    if kind == "det":
        return 3
    if content or lemma in NEGATIVE:
        return 6
    if kind in ("conj", "ptcl", "intj") or kind == "adv":
        return 4
    return 5


def judge(base, reading, lexicon):
    """(rule, grade) for a reading that stands where the reference has the word `base`."""
    if reading == base["level"]:
        return 0, KEPT
    if not reading:
        return lost_word(base["lemma"], base["kind"], base["content"]), MISSING
    options = lexicon.forms.get(reading)
    alike = loose(reading) == loose(base["level"])
    if not options:
        return (1, KEPT) if alike else (7, UNKNOWN)
    if alike and base["kind"] != "pron" and base["lemma"] not in PRONOUNS | {l for l, _ in options}:
        return 1, KEPT   # it sounded like the reference word and is another dictionary word: a misspelling
    best = None
    for lemma, code in [o for o in options if o[0] == base["lemma"]] or options:
        if lemma == base["lemma"]:
            a, b = grammar(code), grammar(base["code"])
            rule = 3 if base["kind"] == "det" else 1 if a == b else 6 if any(x and y and x != y for x, y in zip(a[:3], b[:3])) else 5
            found = (rule, KEPT)
        elif base["kind"] == "det" and not lexicon.is_content(lemma):
            found = (3, OTHER)
        elif base["kind"] in ("conj", "ptcl") and lexicon.kind.get(lemma) in ("conj", "ptcl", "adv") and not {lemma, base["lemma"]} & NEGATIVE:
            found = (4, NEAR if lexicon.near(lemma, base["lemma"]) else OTHER)
        elif lexicon.near(lemma, base["lemma"]):
            found = (5, NEAR)
        elif base["content"]:
            found = (6, OTHER if lexicon.is_content(lemma) else MISSING)
        elif lexicon.is_content(lemma) or lemma in NEGATIVE or base["lemma"] in NEGATIVE:
            found = (6, OTHER)
        elif base["kind"] == "pron" and lexicon.kind.get(lemma) == "pron":
            found = (6, OTHER)
        elif base["kind"] in ("prep", "pron") or lexicon.kind.get(lemma) in ("prep", "pron"):
            found = (5, OTHER)
        else:
            found = (4, OTHER)
        best = min(best, found) if best else found
    return best


BEHOLD = level("ιδε")  # Romans 2:17: "behold" and "but if" (ει δε) sound alike, and the King James translates "behold".


def respaced(kept, target):
    """Read the letters with the word breaks of the reference: "ουκ ετι" as "ουκετι", and "καθεισ" as "καθ εισ". Early copies have no spaces, so the break is a later choice."""
    kept = list(kept)
    levels = [level(w) for w, _ in kept]
    for i in range(len(kept) - 1, 0, -1):
        one = level(kept[i - 1][0] + kept[i][0])
        if (one in target and one != BEHOLD and one not in levels[i - 1:i + 1] and kept[i - 1][0][-1:] != kept[i][0][:1]
                and (levels.count(one) < target.count(one) or not {levels[i - 1], levels[i]} <= set(target))):
            kept[i - 1:i + 1] = [(kept[i - 1][0] + kept[i][0], kept[i - 1][1] and kept[i][1])]
            levels[i - 1:i + 1] = [one]
    pairs = [(a, b) for a, b in zip(target, target[1:]) if levels.count(a) < target.count(a) and levels.count(b) < target.count(b)]
    for i in range(len(kept) - 1, -1, -1):
        text = kept[i][0]
        cut = next((k for a, b in pairs for k in range(1, len(text)) if text[k - 1] != text[k] and level(text[:k]) == a and level(text[k:]) == b), 0)
        if cut and levels[i] not in target and levels[i] != BEHOLD:
            kept[i:i + 1] = [(text[:cut], kept[i][1]), (text[cut:], kept[i][1])]
            levels[i:i + 1] = [level(text[:cut]), level(text[cut:])]
    return kept


BEFORE_WHOM = {"δι", "αφ", "εξ", "εφ", "υφ", "περι", "παρ", "υπερ", "μεχρι", "μεχρισ", "αχρι", "αχρισ", "εωσ"}


def says_not(kept, i, verse):
    """Is this ου "not"? Without accents it is also "whose" or "whom": after a preposition, before a vowel (where "not" is ουκ or ουχ), and in Ephesians 2:5."""
    if kept[i][0] in ("ουκ", "ουχ"):
        return True
    return (kept[i][0] == "ου" and verse != "49002005" and not (i and kept[i - 1][0] in BEFORE_WHOM)
            and not (i + 1 < len(kept) and kept[i + 1][0][:1] in tuple("αεηιουω")))


def compare(tokens, base, lexicon, cache={}):
    """Grade one verse of one copy.

    tokens: [(plain word, preserved)] with None at gaps. base: reference words.
    Returns ([(rule, grade, reading)] per reference word, [(place, word, rule)] for added words). None marks lost text.
    """
    damaged = any(t is None for t in tokens)
    kept = respaced([t for t in tokens if t], [w["level"] for w in base])
    copy = tuple(level(w) for w, _ in kept)
    target = tuple(w["level"] for w in base)
    if (copy, target) not in cache:
        cache[copy, target] = align(copy, target)
    pairs = cache[copy, target]
    at, place, spare = {}, {}, {}
    last = 0
    for i, j in pairs:
        if j is not None:
            last = j + 1
            at[j] = i
        else:
            spare[i] = last
        if i is not None:
            place[i] = last
    known = lambda i: {l for l, _ in lexicon.forms.get(copy[i], ())}
    loose_ends = [j for j, i in at.items() if i is None or (copy[i] != target[j] and base[j]["lemma"] not in known(i)
                                                             and loose(copy[i]) != loose(target[j]))]
    moved = {}
    for test in (lambda i, j: copy[i] == target[j], lambda i, j: base[j]["lemma"] in known(i)):
        for j in loose_ends:
            if j in moved:
                continue
            free = [i for i in list(spare) + [at[k] for k in loose_ends if at[k] is not None and at[k] not in spare]
                    if i not in moved.values() and test(i, j)]
            if free:
                moved[j] = min(free, key=lambda i: abs(place[i] - j))
    for j, i in moved.items():
        spare.pop(i, None)
    for j in loose_ends:   # a word paired by the aligner loses its partner when that partner moved elsewhere
        i = at[j]
        if i is None:
            continue
        if j in moved and i not in moved.values():
            spare[i] = j
        elif j not in moved and i in moved.values():
            at[j] = None   # its place in the copy now belongs to another word
    out = []
    for j, w in enumerate(base):
        i = moved.get(j, at[j])
        if i is None:
            out.append(None if damaged else judge(w, "", lexicon) + ("",))
        elif not kept[i][1]:
            out.append(None)
        else:
            rule, grade = judge(w, copy[i], lexicon)
            out.append((max(rule, 2) if j in moved else rule, grade, kept[i][0]))
    added = []
    for i, where in sorted(spare.items()):
        if kept[i][1]:
            options = lexicon.forms.get(copy[i])
            rule = min(lost_word(l, lexicon.kind.get(l), lexicon.is_content(l)) for l, _ in options) if options else 7
            if says_not(kept, i, base[0]["id"][:8]):
                rule = 6
            added.append((where, kept[i][0], rule))
    return out, added


# ---------------------------------------------------------------- copies

COMMENTED = set()


def copies(letter):
    """Yield (name, {verse: tokens}) for every manuscript of a letter."""
    archive = zipfile.ZipFile(RAW / f"{letter}.zip")
    for path in sorted(archive.namelist()):   # copies with a running commentary are listed in COMMENTED
        match = re.search(r"/NT_GRC_(\w+)_\w+\.xml$", path)
        if match and "MACOSX" not in path and match.group(1) != "basetext":
            data = archive.read(path)
            if data.count(b'type="commentary"') >= 100:
                COMMENTED.add(match.group(1))
            yield match.group(1), verses(data)


def printed_letter(number, cache={}):
    """TR, RP and WH as if they were copies, named =TR, =RP and =WH."""
    if not cache:
        cache.update(printed(None))
    for name, text in cache.items():
        yield "=" + name, {(int(v[2:5]), int(v[5:])): t for v, t in text.items() if v.startswith(str(number))}


def skipped(text, order):
    """Whole verses that a copy leaves out: it has the end of the verse before and the start of the one after, and no gap between."""
    out = []
    sound = lambda t: bool(t and t[1])
    for before, verse, after in zip(order, order[1:], [*order[2:], (order[-1][0], order[-1][1] + 1)]):
        a, b = text.get(before), text.get(after)
        if not text.get(verse) and a and b and sound(a[-1]) and sound(b[0]):
            out.append(verse)
    return out


def collate(only=None):
    words = reference()
    lexicon = Lexicon(words)
    for letter, (short, number) in LETTERS.items():
        if only and letter not in only:
            continue
        COMMENTED.clear()
        base = collections.defaultdict(list)
        for w in words:
            if w["id"].startswith(str(number)):
                base[int(w["id"][2:5]), int(w["id"][5:8])].append(w)
        order = [w["id"] for ws in base.values() for w in ws]
        index = {k: n for n, k in enumerate(order)}
        names, rows, extra = [], [], []
        readings = collections.defaultdict(list)
        for name, text in [*copies(letter), *printed_letter(number)]:
            row = np.full((2, len(order)), -1, np.int8)
            left_out = skipped(text, list(base))
            for verse, tokens in [*text.items(), *((v, []) for v in left_out)]:
                if verse not in base or not (verse in left_out or any(t and t[1] for t in tokens)):
                    continue
                graded, added = compare(tokens, base[verse], lexicon)
                for w, g in zip(base[verse], graded):
                    if g:
                        row[:, index[w["id"]]] = g[:2]
                        if g[0]:
                            readings[w["id"], g[2], g[0], g[1]].append(len(names))
                for where, form, rule in added:
                    key = "%02d%03d%03d+%03d" % (number, *verse, where)
                    readings[key, form, rule, -1].append(len(names))
            if (row[0] >= 0).any():
                names.append(name)
                rows.append(row)
            else:
                assert not any(len(names) in v for v in readings.values())
        store(letter, names, order, np.array(rows), readings)
        print(letter, len(names), "copies", len(order), "words", len(readings), "readings", flush=True)


def store(letter, names, order, rows, readings):
    """One small text file per letter: names, preserved words of each copy, and every reading that differs."""
    lines = ["#copies\t" + " ".join(names), "#words\t" + str(len(order)), "#commentary\t" + " ".join(n for n in names if n in COMMENTED)]
    for name, row in zip(names, rows):   # preserved stretches as start-length
        have = np.flatnonzero(np.diff(np.concatenate([[0], (row[0] >= 0).astype(int), [0]])))
        lines.append("#has\t" + name + "\t" + " ".join(f"{a}-{b - a}" for a, b in have.reshape(-1, 2)))
    for (place, form, rule, grade), who in sorted(readings.items()):
        lines.append("\t".join([place, form, RULES[rule], GRADES[grade] if grade >= 0 else "added", " ".join(names[i] for i in who)]))
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / f"copies-{letter.lower()}.tsv.gz", "wb") as handle:
        with gzip.GzipFile("", "wb", 9, handle, 0) as packed:
            packed.write(("\n".join(lines) + "\n").encode())

# ---------------------------------------------------------------- translations

HAND = {"YLT": ("eng/alignments/YLT/SBLGNT-YLT-manual", "Young, English", 1862), "BSB": ("eng/alignments/BSB/SBLGNT-BSB-manual", "Berean, English", 2022),
        "LSG": ("fra/alignments/LSG/SBLGNT-LSG-manual", "Segond, French", 1910), "RV09": ("spa/alignments/RV09/SBLGNT-RV09-manual", "Reina-Valera, Spanish", 1909),
        "RUSSYN": ("rus/alignments/RUSSYN/SBLGNT-RUSSYN-manual", "Synodal, Russian", 1876), "AVD": ("arb/alignments/AVD/SBLGNT-AVD-manual", "Van Dyck, Arabic", 1865),
        "ONAV": ("arb/alignments/ONAV/SBLGNT-ONAV-manual", "New Arabic", 2012), "IRVHin": ("hin/alignments/IRVHin/SBLGNT-IRVHin-manual", "Revised, Hindi", 2019),
        "IRVBen": ("ben/alignments/IRVBen/SBLGNT-IRVBen-manual", "Revised, Bengali", 2019), "IRVAsm": ("asm/alignments/IRVAsm/SBLGNT-IRVAsm-manual", "Revised, Assamese", 2019),
        "OHCB": ("hau/alignments/OHCB/SBLGNT-OHCB-manual", "Contemporary, Hausa", 2020), "JFA11": ("por/alignments/JFA11/SBLGNT-JFA11-transfer", "Almeida, Portuguese", 1911)}
ANCIENT = {"VULG": ("latin-nt", "Vulgate, Latin", 400), "GOTH": ("gothic-nt", "Gothic", 350), "ARM": ("armenian-nt", "Armenian", 420), "OCS": ("marianus", "Old Church Slavonic", 1000)}
# First printed in 1611. The file holds the text as revised in 1769.
KJV = {"KJV": ("kjv", "King James, English", 1611)}
# Strong's list gives some inflected forms their own number. The King James file uses them.
SAME_NUMBER = {n: k for k, ns in {
    1510: "1488 1498 1511 1526 2070 2071 2075 2076 2077 2252 2258 2277 2468 5600 5607", 1473: "1691 1698 1700 3165 3427 3450 2248 2249 2254 2257",
    4771: "4571 4671 4675 5209 5210 5213 5216", 3004: "2036 2046 4483 5346", 846: "848", 3778: "5023 5024 5025 5026 5123 5124 5125 5126 5127 5128 5129 5130 3778",
    3708: "1492 3700", 2192: "2192", 3588: "3588 5120", 5101: "5101", 3173: "3187 3176", 4183: "4119 4118", 2570: "2566", 18: "2908 2909"}.items() for n in map(int, ns.split())}
BOOKS = {b: i + 40 for i, b in enumerate("MAT MRK LUK JHN ACT ROM 1CO 2CO GAL EPH PHP COL 1TH 2TH 1TI 2TI TIT PHM HEB JAS 1PE 2PE 1JN 2JN 3JN JUD REV".split())}
PROIEL_BOOKS = dict(zip("MATT MARK LUKE JOHN ACTS ROM 1COR 2COR GAL EPH PHIL COL 1THESS 2THESS 1TIM 2TIM TIT PHILEM HEB JAS 1PET 2PET 1JOHN 2JOHN 3JOHN JUDE REV".split(), range(40, 67)))


def tidy(text):
    """Lower case, vowel points and accents of Arabic removed, letters only."""
    text = unicodedata.normalize("NFKC", text).lower()
    text = "".join(c for c in text if not "\u064b" <= c <= "\u065f" and c not in "\u0670\u0640")
    return "".join(c for c in text.replace("\u0671", "\u0627") if unicodedata.category(c)[0] in "LM")


def by_hand(key):
    """{word id: rendering} from a word-by-word alignment file."""
    base = RAW / "alignments/data" / HAND[key][0]
    language = HAND[key][0].split("/")[0]
    with open(RAW / f"alignments/data/{language}/targets/{key}/nt_{key}.tsv", encoding="utf8") as handle:
        target = {r["id"]: tidy(r["text"]) for r in csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE)}
    records = json.loads(Path(f"{base}.json").read_text(encoding="utf8"))["records"]
    found = collections.defaultdict(set)
    for r in records:
        for s in r["source"]:
            found[s.lstrip("n")].update(t for t in r["target"] if target.get(t))
    return {s: tuple(target[t] for t in sorted(ts)) for s, ts in found.items() if ts}


def king_james(words):
    """{word id: rendering} from Strong's numbers, matched in order within a verse."""
    archive = zipfile.ZipFile(RAW / "kjv.zip")
    tagged = {}
    for name in archive.namelist():
        match = re.search(r"-(\w{3})eng", name)
        if not match or match.group(1) not in BOOKS:
            continue
        chapter = verse = 0
        for part in re.split(r"(?=\\[cv] \d)", archive.read(name).decode("utf8")):
            head = re.match(r"\\([cv]) (\d+)", part)
            if not head:
                continue
            if head.group(1) == "c":
                chapter = int(head.group(2))
                continue
            verse = int(head.group(2))
            runs = collections.defaultdict(list)
            last = None
            for text, numbers in re.findall(r'\\\+?w ([^|\\]*)\|strong="([^"]*)"', part):
                for number in re.findall(r"G(\d+)", numbers):
                    number = SAME_NUMBER.get(int(number), int(number))
                    if number == last or (number not in (3588, 2532, 1510, 846) and runs[number] and len(runs[number]) >= 1 and number == last):
                        runs[number][-1] += " " + text
                    else:
                        runs[number].append(text)
                    last = number
            tagged["%02d%03d%03d" % (BOOKS[match.group(1)], chapter, verse)] = runs
    want = collections.defaultdict(list)
    for w in words:
        want[w["id"][:8], SAME_NUMBER.get(w["strong"], w["strong"])].append(w["id"])
    out, verses_seen = {}, set(tagged)
    for (verse, number), ids in want.items():
        runs = tagged.get(verse, {}).get(number, [])
        # One Greek word may be split around another English word ("are ... removed"): share extra pieces out in order.
        for n, piece in enumerate(runs):
            target = ids[min(n * len(ids) // len(runs), len(ids) - 1)] if len(runs) > len(ids) else ids[n]
            out[target] = out.get(target, ()) + tuple(filter(None, map(tidy, piece.split())))
    return {k: v for k, v in out.items() if v}, verses_seen


def shifted(rendered, words, machine=False):
    """Places where the word match itself looks wrong: (whole verses, single words).

    A word is out of place when its rendering is almost never used for it elsewhere but is often used for a neighbour in the verse,
    or when a noun, verb, adjective or adverb carries nothing but little words. Two such words, or one phrase under four different
    Greek words, condemn the verse. In a file linked by computer, so do renderings that are unusual for two words in five.
    """
    info = {w["id"]: w for w in words}
    pairs, forms, tokens, content = (collections.Counter() for _ in range(4))
    for k, r in rendered.items():
        if k in info:
            forms[info[k]["lemma"]] += 1
            for t in set(r):
                pairs[info[k]["lemma"], t] += 1
                tokens[t] += 1
                content[t] += info[k]["content"]

    def usual(lemma, r, own):   # how often this dictionary form gets one of these words, leaving this place out
        return max(((pairs[lemma, t] - own) / max(1, forms[lemma] - 1) for t in set(r)), default=0) if forms[lemma] >= 6 else None
    verses, single = set(), set()
    for verse, ws in verse_table(words).items():
        if verse[:2] not in ("45", "48", "49"):
            continue
        wrong, odd, given = set(), 0, 0
        phrases = collections.defaultdict(set)
        for j, w in enumerate(ws):
            r = rendered.get(w["id"])
            if not r or w["kind"] == "det":
                continue
            given += 1
            phrases[r].add(w["lemma"])
            own = usual(w["lemma"], r, 1)
            if own is not None and own < 0.03:
                odd += 1
                reach = [usual(w["lemma"], rendered.get(v["id"], ()), 0) or 0 for v in ws[max(0, j - 5):j + 6] if v["lemma"] != w["lemma"]]
                if max(reach, default=0) >= 0.2:
                    wrong.add(w["id"])
            if w["content"] and all(content[t] / tokens[t] < 0.4 for t in r) and (own or 0) < 0.2:
                wrong.add(w["id"])
        if len(wrong) >= 2 or max(map(len, phrases.values()), default=0) >= 4 or (machine and odd >= 0.4 * given and odd >= 2):
            verses.add(verse)
        single |= wrong
    return verses, single


SMOOTH = 10   # chosen on chapters of the Gospels and Acts, with three other settings and two other readers within 2 points


class Reader:
    """Guess the Greek word behind a rendering from how the same translator worked in every other chapter."""

    def __init__(self, items, prefix=0, exact=True):
        # items: [(chapter, dictionary form, rendering)] for every rendered word of the New Testament
        self.prefix, self.exact = prefix, exact
        self.total = collections.Counter()
        self.by_feature = collections.defaultdict(collections.Counter)
        self.whole = collections.defaultdict(collections.Counter)
        self.chapter = collections.defaultdict(list)
        for chapter, lemma, rendering in items:
            self.total[lemma] += 1
            self.whole[rendering][lemma] += 1
            for f in self.features(rendering):
                self.by_feature[f][lemma] += 1
            self.chapter[chapter].append((lemma, rendering))
        self.size = len(items)
        self.away = None

    def features(self, rendering):
        out = set(rendering)
        if self.prefix:
            out |= {"~" + w[:self.prefix] for w in rendering if len(w) >= self.prefix}
        return out

    def leave(self, chapter):
        """Hide one chapter from the reader."""
        total, features, whole = collections.Counter(), collections.Counter(), collections.Counter()
        for lemma, rendering in self.chapter[chapter]:
            total[lemma] += 1
            whole[rendering, lemma] += 1
            for f in self.features(rendering):
                features[f, lemma] += 1
        self.away, self.cache = (total, features, whole), {}

    def guess(self, rendering):
        """The likeliest dictionary form, or None when no part of the rendering occurs in another chapter."""
        total, features, whole = self.away
        if self.exact:
            seen = {l: n - whole[rendering, l] for l, n in self.whole[rendering].items() if n > whole[rendering, l]}
            if sum(seen.values()) >= 3:
                return max(seen, key=lambda l: (seen[l], l))
        # Naive Bayes. Common little words such as "of" fit every dictionary form and so count for little.
        parts = []
        for f in sorted(self.features(rendering)):
            if f not in self.cache:
                counts = {l: n - features[f, l] for l, n in self.by_feature[f].items() if n > features[f, l]}
                self.cache[f] = counts, sum(counts.values()) / self.size, sorted(counts, key=lambda l: (-counts[l], l))[:60]
            if self.cache[f][0]:
                parts.append(self.cache[f])
        if not parts:
            return None
        best = {}
        for l in {l for part in parts for l in part[2]}:
            size = self.total[l] - total[l]
            best[l] = math.log(size) + sum(math.log((counts.get(l, 0) / share + SMOOTH) / (size + SMOOTH)) for counts, share, _ in parts)
        return max(best, key=lambda l: (best[l], l))


class Bible:
    """One translation: its renderings, the verses it covers, and the Greek words they answer to."""

    def __init__(self, key, name, year, words, rendered, seen):
        self.key, self.name, self.year, self.words, self.rendered, self.seen = key, name, year, words, rendered, seen


def ancient(key, lexicon):
    """A PROIEL text with its own Greek words. Readers may use both the form and the dictionary form."""
    source, name, year = ANCIENT[key]
    words, place, rendered, seen = [], {}, collections.defaultdict(tuple), set()

    def tokens(path):
        for token in ET.parse(path).getroot().iter("token"):
            match = re.fullmatch(r"(\w+) (\d+)\.(\d+)", token.get("citation-part") or "")
            if match and match.group(1) in PROIEL_BOOKS and token.get("form") and token.get("lemma"):
                yield token, "%02d%03d%03d" % (PROIEL_BOOKS[match.group(1)], int(match.group(2)), int(match.group(3)))
    for token, verse in tokens(RAW / "proiel/greek-nt.xml"):
        lemma, part = plain(token.get("lemma")), token.get("part-of-speech")
        word = {"id": verse + token.get("id"), "lemma": lemma, "level": level(plain(token.get("form"))), "name": part == "Ne",
                "content": part in ("Nb", "Ne", "V-", "A-", "Ma", "Mo") or (part == "Df" and lexicon.is_content(lemma))}
        words.append(word)
        place[token.get("id")] = word["id"]
    for token, verse in tokens(RAW / f"proiel/{source}.xml"):
        target = place.get(token.get("alignment-id"))
        if target:
            rendered[target] += (token.get("form").lower(), "=" + token.get("lemma"))
            seen.add(target[:8])
    return Bible(key, name, year, words, dict(rendered), seen)


def bible(key, words, lexicon):
    if key in ANCIENT:
        return ancient(key, lexicon)
    if key == "KJV":
        return Bible(key, *KJV[key][1:], words, *king_james(words))
    found = by_hand(key)
    return Bible(key, *HAND[key][1:], words, found, {k[:8] for k in found})


def grade_translation(rendered, seen, words, lexicon, scope, **settings):
    """{word id: (grade letter, guess)}. k kept, n near, d different, m missing, u cannot be tested."""
    items = [(w["id"][:5], w["lemma"], rendered[w["id"]]) for w in words if w["content"] and w["id"] in rendered]
    reader = Reader(items, **settings)
    out = {}
    chapter = None
    for w in words:
        if not w["content"] or not scope(w) or w["id"][:8] not in seen:
            continue
        if w["id"][:5] != chapter:
            chapter = w["id"][:5]
            reader.leave(chapter)
        if w["id"] not in rendered:
            out[w["id"]] = ("m", None)
        elif not reader.total[w["lemma"]] - reader.away[0][w["lemma"]]:
            out[w["id"]] = ("u", None)
        else:
            guess = reader.guess(rendered[w["id"]])
            out[w["id"]] = ("u" if guess is None else "k" if guess == w["lemma"] else "n" if lexicon.near(guess, w["lemma"]) else "d", guess)
    return out


def tally(grades):
    counts = collections.Counter(g for g, _ in grades.values())
    return {name: counts[letter] for name, letter in (("kept", "k"), ("near", "n"), ("different", "d"), ("missing", "m"), ("untestable", "u"))}


def tested(counts):
    return max(1, sum(counts.values()) - counts["untestable"])


PAIRS = [p.split("/") for p in """γεεννα/αδησ αγαπαω/φιλεω ψυχη/πνευμα σαρξ/σωμα ανθρωποσ/ανηρ δουλοσ/διακονοσ οιδα/γινωσκω ετεροσ/αλλοσ καινοσ/νεοσ νομοσ/εντολη
ιερον/ναοσ ζωη/βιοσ λογοσ/ρημα πρεσβυτεροσ/επισκοποσ εκκλησια/συναγωγη κυριοσ/δεσποτησ θεοσ/κυριοσ σημειον/δυναμισ ποιμαινω/βοσκω κοσμοσ/αιων
καιροσ/χρονοσ παιδιον/τεκνον λαοσ/οχλοσ μετανοεω/μεταμελομαι αποστελλω/πεμπω θαλασσα/λιμνη κρινω/κατακρινω δαιμονιον/διαβολοσ""".split()]


def tell_apart(first, second):
    """How often two sets of renderings can be told apart, each word judged from all the others. 0.5 is a coin toss."""
    sides = [collections.Counter(f for r in group for f in set(r)) for group in (first, second)]
    score = []
    for side, group in enumerate((first, second)):
        right = 0.0
        for r in group:
            odds = 0.0
            for f in set(r):
                own = (sides[side][f] - 1 + 0.5) / len(group)
                other = (sides[1 - side][f] + 0.5) / (len((first, second)[1 - side]) + 1)
                odds += math.log(own / other)
            right += 1 if odds > 0.4 else 0 if odds < -0.4 else 0.5
        score.append(right / len(group))
    return max(0.5, sum(score) / 2)


def distinctions(b):
    """The listed pairs, plus 'you' to one person against 'you' to several."""
    groups = collections.defaultdict(list)
    for w in b.words:
        if w["id"] in b.rendered:
            groups[w["lemma"]].append(b.rendered[w["id"]])
            if w["lemma"] == "συ" and w.get("code"):
                groups["συ " + grammar(w["code"])[1]].append(b.rendered[w["id"]])
    out = {}
    for one, two in PAIRS + [["συ S", "συ P"]]:
        if len(groups[one]) >= 5 and len(groups[two]) >= 5:
            out[one + "/" + two] = [round(tell_apart(groups[one], groups[two]), 3), len(groups[one]), len(groups[two])]
    return out


def score_bible(key, words, lexicon):
    """Everything we need from one translation, as plain numbers and one grade per word of the three letters."""
    b = bible(key, words, lexicon)
    trial = lambda w: w["id"][:2] < "45" and int(w["id"][2:5]) % 6 == 1
    # The better of two readers is chosen on chapters of the Gospels and Acts, never on the letters.
    options = []
    for prefix in (0, 5):
        c = tally(grade_translation(b.rendered, b.seen, b.words, lexicon, trial, prefix=prefix))
        options.append((c["kept"] / tested(c), -prefix))
    prefix = -max(options)[1]
    grades = grade_translation(b.rendered, b.seen, b.words, lexicon, lambda w: True, prefix=prefix)
    letters = {k: v for k, v in grades.items() if k[:2] in ("45", "48", "49")}
    names = {w["id"] for w in b.words if w.get("name")}
    rng = np.random.default_rng(SEED)
    ids = [w["id"] for w in b.words if w["content"] and w["id"] in b.rendered]
    mixed = dict(zip(ids, [b.rendered[ids[i]] for i in rng.permutation(len(ids))]))
    placebo = tally(grade_translation(mixed, b.seen, b.words, lexicon, lambda w: w["id"][:2] == "48" or (key in ANCIENT and trial(w)), prefix=prefix))
    content = [w for w in b.words if w["content"] and w["id"][:8] in b.seen]
    inside = [w for w in content if w["id"][:2] in ("45", "48", "49")]
    letter_verses = {w["id"][:8] for w in words if w["id"][:2] in ("45", "48", "49")}
    return {"key": key, "name": b.name, "year": b.year, "prefix": prefix, "books": {k: tally({i: g for i, g in grades.items() if i[:2] == k}) for k in sorted({i[:2] for i in grades})},
            "letters": tally(letters), "names": tally({k: v for k, v in grades.items() if k in names}), "placebo": placebo,
            "letter verses covered": round(len(b.seen & letter_verses) / len(letter_verses), 3),
            "content words linked in the letters": round(sum(w["id"] in b.rendered for w in inside) / max(1, len(inside)), 3),
            "pairs": distinctions(b)}, {k: v for k, v in letters.items()}


def translate(only=None):
    words = reference()
    lexicon = Lexicon(words)
    (RAW / "scored").mkdir(exist_ok=True)
    greek = Bible("GREEK", "Greek itself", 0, words, {w["id"]: (w["level"],) for w in words}, {w["id"][:8] for w in words})
    global bible
    plain_bible = bible
    bible = lambda key, *rest: greek if key == "GREEK" else plain_bible(key, *rest)
    for key in ["GREEK", *KJV, *HAND, *ANCIENT]:
        path = RAW / f"scored/{key}.json"
        if path.exists() or (only and key not in only):
            continue
        summary, letters = score_bible(key, words, lexicon)
        path.write_text(json.dumps([summary, letters], ensure_ascii=False))
        c = summary["letters"]
        print(key, prefix_note(summary), {k: round(v / tested(c), 3) for k, v in c.items()}, "names", round(summary["names"]["kept"] / tested(summary["names"]), 3),
              "placebo", round(summary["placebo"]["kept"] / tested(summary["placebo"]), 3), flush=True)


def prefix_note(summary):
    return f"covered {summary['letter verses covered']} linked {summary['content words linked in the letters']}"

# ---------------------------------------------------------------- printed Greek texts, stored tables

def printed(words):
    """Three printed Greek texts, collated like copies: the text behind the King James (TR), Byzantine (RP), Westcott and Hort (WH)."""
    out = {"TR": {}, "RP": {}, "WH": {}}
    for name, file in (("TR", "KJTR"), ("WH", "WH")):
        for line in (RAW / f"cntr/critical texts/{file}.txt").read_text(encoding="utf8").splitlines():
            match = re.match(r"(\d{2})(\d{3})(\d{3})\t(.*)", line.lstrip("\ufeff"))
            if match:
                book = int(match.group(1))   # books are numbered from 40, Romans is 45
                text = re.sub(r"\{[^}]*\}|\[\[.*?\]\]", " ", match.group(4))
                out[name][f"{book}{match.group(2)}{match.group(3)}"] = [(w, True) for w in map(plain, text.split()) if w]
    codes = dict(zip("MAT MAR LUK JOH ACT ROM 1CO 2CO GAL EPH PHP COL 1TH 2TH 1TI 2TI TIT PHM HEB JAM 1PE 2PE 1JO 2JO 3JO JUD REV".split(), range(40, 67)))
    for path in (RAW / "byz").glob("*.csv"):
        if path.stem in codes:
            for line in path.read_text(encoding="utf8").splitlines()[1:]:
                chapter, verse, text = line.split(",", 2)
                out["RP"]["%d%03d%03d" % (codes[path.stem], int(chapter), int(verse))] = [(plain(w), True) for w in re.findall(r"[α-ωςϲ]+", text)]
    return out


def verse_table(words):
    base = collections.defaultdict(list)
    for w in words:
        base[w["id"][:8]].append(w)
    return base


def tables():
    """The word list for the three letters: Greek word, meaning group flags, printed texts, and one grade per translation."""
    words = reference()
    lexicon = Lexicon(words)
    base = verse_table(words)
    marks = collections.defaultdict(dict)
    whole = {}
    for name, text in printed(words).items():
        counts = collections.Counter()
        for verse, tokens in text.items():
            if verse not in base:
                continue
            graded, added = compare(tokens, base[verse], lexicon)
            for w, g in zip(base[verse], graded):
                marks[name][w["id"]] = g[:2]
                counts[RULES[g[0]]] += 1
            for a in added:
                counts["added " + RULES[a[2]]] += 1
        whole[name] = dict(counts)
    (RAW / "printed.json").write_text(json.dumps([whole, marks]))
    scored = {key: json.loads((RAW / f"scored/{key}.json").read_text()) for key in ["GREEK", *KJV, *HAND, *ANCIENT]}
    keys = ["GREEK", *KJV, *HAND]
    lines = ["\t".join(["id", "word", "head", "kind", "content", "TR", "RP", "WH", *keys])]
    for w in words:
        if w["id"][:2] in ("45", "48", "49"):
            lines.append("\t".join([w["id"], w["text"], w["head"], w["kind"], "1" if w["content"] else "0",
                                    *(str(marks[n].get(w["id"], (9,))[0]) for n in ("TR", "RP", "WH")),
                                    *(scored[k][1].get(w["id"], ("-",))[0] for k in keys)]))
    with open(OUT / "words.tsv.gz", "wb") as handle:
        with gzip.GzipFile("", "wb", 9, handle, 0) as packed:
            packed.write(("\n".join(lines) + "\n").encode())
    slipped = {k: " ".join(sorted(shifted(king_james(words)[0] if k == "KJV" else by_hand(k), words, k == "JFA11")[0])) for k in [*KJV, *HAND]}
    summary = {"printed texts, whole New Testament": whole, "translations": {k: v[0] for k, v in scored.items()}, "verses where the word match looks wrong": slipped}
    (OUT / "translations.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf8")
    print({n: {k: v for k, v in c.items()} for n, c in whole.items()})


# ---------------------------------------------------------------- report

def load_words():
    with gzip.open(OUT / "words.tsv.gz", "rt", encoding="utf8") as handle:
        return list(csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE))


def load_copies(letter, order):
    """Names, rule and grade of every reference word (-1 where lost), and added words."""
    index = {k: n for n, k in enumerate(order)}
    names, rules, grades, readings, added = [], None, None, [], []
    with gzip.open(OUT / f"copies-{letter.lower()}.tsv.gz", "rt", encoding="utf8") as handle:
        for line in handle:
            cells = line.rstrip("\n").split("\t")
            if cells[0] == "#copies":
                names = cells[1].split()
                rules = np.full((len(names), len(order)), -1, np.int8)
                grades = rules.copy()
                place = {n: i for i, n in enumerate(names)}
            elif cells[0] == "#has":
                for run in cells[2].split():
                    start, size = map(int, run.split("-"))
                    rules[place[cells[1]], start:start + size] = 0
                    grades[place[cells[1]], start:start + size] = 0
            elif cells[0] == "#commentary":
                COMMENTED.update(cells[1].split())
            elif not cells[0].startswith("#"):
                spot, form, rule, grade, who = cells
                who = [place[n] for n in who.split()]
                readings.append((spot, form, rule, grade, who))
                if grade != "added":
                    rules[who, index[spot]] = RULES.index(rule)
                    grades[who, index[spot]] = GRADES.index(grade)
    return names, rules, grades, readings


def centuries():
    with open(OUT / "witnesses.tsv", encoding="utf8") as handle:
        return {k: None if v == "-" else float(v) for k, v in (line.rstrip("\n").split("\t")[:2] for line in list(handle)[1:])}

# ---------------------------------------------------------------- a second set of transcriptions, and the Bible test

def cntr_verses(path):
    """First hand of one CNTR transcription in the form that compare() expects."""
    out = {}
    for line in path.read_text(encoding="utf8").splitlines():
        match = re.match(r"(\d{8})\t(.*)", line.lstrip("\ufeff"))
        if not match or match.group(2).startswith("-"):
            continue
        text = re.sub(r"\b0?[1-9a-z]\{[^}]*\}", " ", re.sub(r"\b0\{([^}]*)\}", r"\1", match.group(2)))
        text = re.sub(r"[/|\\]\d*", "", text)
        tokens = []
        for raw in text.split():
            letters = re.findall(r"([α-ωςϲ¯])([%^]?)", raw.lower())
            word = plain("".join(l for l, _ in letters))
            if "=" in raw:
                word = SACRED.get(word, word)
            lost = "~" in raw or sum(m == "^" for _, m in letters) * 2 >= max(1, len(letters))
            if word:
                tokens.append((word, not lost))
            if raw.strip("+-~") in ("&", "*"):
                tokens.append(None)
        out[match.group(1)] = tokens
    return out


def second_transcription():
    """Grade CNTR copies for the whole New Testament, and compare them with IGNTP where both have the same book."""
    words = reference()
    lexicon = Lexicon(words)
    base = verse_table(words)
    igntp = {}
    for letter, (short, number) in LETTERS.items():
        for name, text in copies(letter):
            for (c, v), tokens in text.items():
                igntp.setdefault(name, {})["%d%03d%03d" % (number, c, v)] = tokens
    rows, agreement = {}, {}
    swaps = collections.Counter()
    for path in sorted((RAW / "cntr/manuscripts").glob("*.txt")):
        name = path.stem
        text = cntr_verses(path)
        count, same = collections.Counter(), collections.Counter()
        for verse, tokens in text.items():
            if verse not in base or not any(t and t[1] for t in tokens):
                continue
            graded, _ = compare(tokens, base[verse], lexicon)
            other = igntp.get(name, {}).get(verse)
            other = compare(other, base[verse], lexicon)[0] if other else [None] * len(graded)
            for w, g, h in zip(base[verse], graded, other):
                if g and w["content"]:
                    count[GRADES[g[1]]] += 1
                    if g[2] and g[1] != KEPT:
                        for lemma, _ in lexicon.forms.get(level(g[2]), ()):
                            swaps[w["lemma"] + "/" + lemma] += 1
                    if g[1] != UNKNOWN:
                        swaps[w["lemma"]] += 1
                if g and h:
                    same["both"] += 1
                    same["differ"] += level(g[2] or "") != level(h[2] or "") if (g[0] or h[0]) else 0
        if sum(count.values()) >= 100:
            rows[name] = dict(count)
        if same["both"] >= 100:
            agreement[name] = dict(same)
    return {"whole New Testament": rows, "same copy, two transcriptions": agreement}, swaps


def two_bibles(words, other_text, printed_other, reader):
    """Content words of the Berean Bible missing from another English Bible: how often does the Greek differ there?

    A word counts as present when the same verse of the other Bible has a word with the same first five letters.
    """
    found = by_hand("BSB")
    common = collections.Counter(t for r in found.values() for t in r)
    base = verse_table(words)
    rows = []
    for verse, ws in base.items():
        if verse not in other_text or verse not in printed_other or ws[0]["id"] not in found:
            continue
        have = {t[:5] for t in other_text[verse]}
        marks = printed_other[verse]
        for w, mark in zip(ws, marks):
            if w["content"] and w["id"] in found:
                main = max(found[w["id"]], key=lambda t: (len(t), -common[t]))   # the longest word carries the sense
                rows.append((verse[:5], main[:5] in have, mark >= 5))
    return rows


def plant(words, lexicon, rounds=6000):
    """Make known changes in the reference and see whether the collation reports exactly those."""
    rng = np.random.default_rng(SEED)
    base = verse_table([w for w in words if w["id"][:2] in ("45", "48", "49")])
    keys = sorted(base)
    pool = [w for w in words if w["content"]]
    hits = collections.Counter()
    kinds = ("dropped", "added", "swapped", "moved", "two words trade places", "three changes at once")
    for n in range(rounds):
        ws = base[keys[rng.integers(len(keys))]]
        j, k = (int(x) for x in rng.integers(len(ws), size=2))
        kind = kinds[n % len(kinds)]
        text = [w["form"] for w in ws]
        if len(ws) < 9:
            continue
        spare, other = pool[rng.integers(len(pool))], pool[rng.integers(len(pool))]
        same = lambda a, b: a["level"] == b["level"] or a["lemma"] == b["lemma"]
        if kind == "dropped":
            text.pop(j)
        elif kind == "added":
            text.insert(j, spare["form"])
        elif kind == "swapped":
            text[j] = spare["form"]
        elif kind == "moved":
            text.insert(int(rng.integers(len(ws) - 1)), text.pop(j))
        elif kind == "two words trade places":
            text[j], text[k] = text[k], text[j]
        else:
            text[j] = spare["form"]
            text.insert(k, other["form"])
            text.pop(int(rng.integers(len(text))))
        graded, added = compare([(t, True) for t in text], ws, lexicon)
        wrong = [i for i, g in enumerate(graded) if g[0] > 2]
        ok = {"dropped": len(added) == 0 and len(wrong) == 1 and ws[wrong[0]]["level"] == ws[j]["level"], "added": len(added) == 1 and not wrong,
              "swapped": (wrong == [j] and not added) or same(spare, ws[j]), "moved": not wrong and not added, "two words trade places": not wrong and not added,
              "three changes at once": 1 <= len(wrong) + len(added) <= 3}[kind]
        hits[kind, bool(ok)] += 1
    return {k: [hits[k, True], hits[k, True] + hits[k, False]] for k in kinds}


def verify():
    """Second transcription, planted changes and the two-Bible test. Writes checks.json."""
    words = reference()
    lexicon = Lexicon(words)
    base = verse_table(words)
    twice, swaps = second_transcription()
    greek = printed(words)
    marks = {}
    for name in ("TR", "WH"):
        marks[name] = {v: [g[0] for g in compare(t, base[v], lexicon)[0]] for v, t in greek[name].items() if v in base}
    english = {"King James": (kjv_text(), "TR"), "Young": (plain_text("YLT"), "TR")}
    bibles = {}
    for name, (text, source) in english.items():
        rows = two_bibles(words, text, marks[source], None)
        table = collections.defaultdict(collections.Counter)
        for chapter, present, differs in rows:
            table[chapter]["words"] += 1
            table[chapter]["absent"] += not present
            table[chapter]["greek differs"] += differs
            table[chapter]["both"] += differs and not present
        bibles[name] = {c: dict(t) for c, t in table.items()}
    pairs = {f"{a}/{b}": [swaps[f"{a}/{b}"] + swaps[f"{b}/{a}"], swaps[a], swaps[b]] for a, b in PAIRS}
    out = {"cntr": twice, "planted": plant(words, lexicon), "two bibles": bibles, "pairs in early copies": pairs}
    (OUT / "checks.json").write_text(json.dumps(out, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n", encoding="utf8")
    print(out["planted"], pairs)
    for name, table in bibles.items():
        total = collections.Counter()
        for t in table.values():
            total.update(t)
        print(name, dict(total))


def plain_text(key):
    out = collections.defaultdict(list)
    language = HAND[key][0].split("/")[0]
    with open(RAW / f"alignments/data/{language}/targets/{key}/nt_{key}.tsv", encoding="utf8") as handle:
        for r in csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE):
            if tidy(r["text"]):
                out[r["id"][:8]].append(tidy(r["text"]))
    return out


def kjv_text():
    data = json.loads((ROOT / "research/editions/KJV.json").read_text())
    names = "Matthew Mark Luke John Acts Romans I_Corinthians II_Corinthians Galatians Ephesians Philippians Colossians I_Thessalonians II_Thessalonians I_Timothy II_Timothy Titus Philemon Hebrews James I_Peter II_Peter I_John II_John III_John Jude Revelation_of_John"
    number = {n.replace("_", " "): i for i, n in enumerate(names.split(), 40)}
    out = {}
    for book in data["books"]:
        if book["name"] in number:
            for chapter in book["chapters"]:
                for verse in chapter["verses"]:
                    out["%d%03d%03d" % (number[book["name"]], chapter["chapter"], verse["verse"])] = [tidy(w) for w in re.findall(r"[^\W\d_]+", verse["text"])]
    return out


TRUSTED = "names kept in 80% or more, and 90% or more of content words linked"


def trusted(summary):
    names = summary["names"]
    return names["kept"] / tested(names) >= 0.8 and summary["content words linked in the letters"] >= 0.9 and summary["letter verses covered"] >= 0.9


class Copies:
    """The three letters side by side. A copy that has several letters fills several stretches of one row."""

    def __init__(self):
        self.words = load_words()
        self.order = [w["id"] for w in self.words]
        self.index = {k: n for n, k in enumerate(self.order)}
        parts, self.readings = [], []
        for letter, (short, number) in LETTERS.items():
            order = [k for k in self.order if k.startswith(str(number))]
            names, rules, grades, readings = load_copies(letter, order)
            half = (rules >= 0).mean(1) >= 0.5
            parts.append((letter, number, names, rules, grades, half))
            self.readings += [(spot, form, rule, grade, [names[i] for i in who]) for spot, form, rule, grade, who in readings]
        self.names = sorted({n for p in parts for n in p[2]})
        self.row = {n: i for i, n in enumerate(self.names)}
        self.rules = np.full((len(self.names), len(self.order)), -1, np.int8)
        self.grades = self.rules.copy()
        self.whole = np.zeros((len(self.names), len(self.order)), bool)   # letters of which the copy has at least half
        for letter, number, names, rules, grades, half in parts:
            columns = [n for n, k in enumerate(self.order) if k.startswith(str(number))]
            for i, name in enumerate(names):
                self.rules[self.row[name], columns], self.grades[self.row[name], columns] = rules[i], grades[i]
                self.whole[self.row[name], columns] = half[i]
        dates = centuries()
        self.century = np.array([dates.get(n) or np.nan for n in self.names])
        self.content = np.array([w["content"] == "1" for w in self.words])
        self.verse = np.unique([k[:8] for k in self.order], return_inverse=True)[1]
        self.read = np.zeros(self.rules.shape, np.int32)   # which reading a copy has: 0 is the reference word
        forms = collections.defaultdict(dict)
        for spot, form, rule, grade, who in self.readings:
            if grade != "added":
                n = forms[spot].setdefault(level(form), len(forms[spot]) + 1)
                self.read[[self.row[w] for w in who], self.index[spot]] = n

    def lost(self, ruler=None):
        """Two matrices, lost and tested, against the reference or against another copy or printed text."""
        lost, tested = np.isin(self.grades, (NEAR, OTHER, MISSING)), np.isin(self.grades, (KEPT, NEAR, OTHER, MISSING))
        if ruler:
            r = self.row[ruler]
            tested = tested & tested[r]
            lost = (lost | lost[r]) & (self.read != self.read[r]) & tested
        return lost, tested

    def by_verse(self, matrix, columns):
        out = np.zeros((len(self.names), self.verse.max() + 1), np.float32)
        for v in range(out.shape[1]):
            pick = columns & (self.verse == v)
            if pick.any():
                out[:, v] = matrix[:, pick].sum(1)
        return out


def share(values, digits=2):
    return [round(100 * float(v), digits) for v in values]


def middle(values):
    return share(np.percentile(values, (50, 2.5, 97.5)))


def early_witnesses(c):
    """First hands to the end of the 9th century. 010 and 012 were copied from one source and share one vote."""
    return {n: ("010+012" if n in ("010", "012") else n) for n, date in zip(c.names, c.century) if date <= 9}


def sound_alikes():
    """{(place, levelled reading)}: words that sounded alike and cannot change the sense in their sentence. Read one by one."""
    path = OUT / "sound-alikes.tsv"
    rows = [line.split("\t") for line in path.read_text(encoding="utf8").splitlines()[1:]] if path.exists() else []
    return {(r[0], level(plain(r[2]))) for r in rows if r[5] == "same sense"}


def lists(c, votes=None):
    """Secure, open or disputed for every word, with the readings that decide it."""
    early = votes or early_witnesses(c)
    harmless = sound_alikes()
    have = np.zeros(len(c.order), int)
    for vote in set(early.values()):
        have += (c.rules[[c.row[n] for n in early if early[n] == vote]] >= 0).any(0)
    readings = collections.defaultdict(lambda: collections.defaultdict(lambda: [collections.Counter(), set(), set()]))
    for spot, form, rule, grade, who in c.readings:
        where = int(spot[9:]) if grade == "added" else None
        place = spot if where is None else spot[:8] + "%03d" % max(1, where)
        if place not in c.index:
            continue
        if where is None and (place, level(form)) in harmless:
            rule = "spelling"
        key = ("+" if where is not None else "", level(form), rule if grade == "added" else "")
        entry = readings[place][key]
        entry[0][form, rule] += len(who)
        entry[1].update(early[w] for w in who if w in early)
        entry[2].update(who)
    status, strict = {}, {}
    for n, place in enumerate(c.order):
        if have[n] < 3:
            continue
        split = {need: [entry[0].most_common(1)[0][0][1] for entry in readings[place].values() if len(entry[1]) >= need] for need in (1, 2)}
        for need, out in ((2, status), (1, strict)):
            rules = split[need]
            out[place] = "disputed" if {"meaning", "unknown"} & set(rules) else "open" if rules else "secure"
            if need == 2:
                status[place, "shade"] = "shade" in rules
    # A phrase that the same early copies leave out is one dispute, so its little words share the label of the word beside them.
    gone, heavy = {}, set()
    for place in status:
        entry = readings[place].get(("", "", "")) if isinstance(place, str) else None
        if entry:
            gone[place] = {early[w] for w in entry[2] if w in early}
            if entry[0].most_common(1)[0][0][1] == "meaning":
                heavy.add(place)
    for need, out in ((2, status), (1, strict)):
        drop = {k for k in heavy if len(gone[k]) >= need}
        for order in (c.order, c.order[::-1]):
            for one, two in zip(order, order[1:]):
                if one[:8] == two[:8] and one in drop and two in gone and len(gone[one] & gone[two]) >= need:
                    drop.add(two)
        for place in drop:
            out[place] = "disputed"
    return status, strict, readings, have


def chart(out):
    """docs/how-texts-changed.svg: every group of copies and every translation on one scale."""
    x = lambda v: round(236 + v * 8.1, 1)
    ink, soft, blue, rust = "#17202e", "#626c7a", "#2045aa", "#b64d1a"
    body, y = [], 0

    def text(px, py, words, size=15, fill=ink, anchor="start", weight="normal"):
        body.append(f'<text x="{px}" y="{py}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}">{words}</text>')

    def row(name, value, low, high, colour):
        text(24, y + 5, name)
        if high > low:
            body.append(f'<line x1="{x(low)}" x2="{x(high)}" y1="{y}" y2="{y}" stroke="{colour}" stroke-width="3" stroke-linecap="round"/>')
        body.append(f'<circle cx="{x(value)}" cy="{y}" r="5.5" fill="{colour}"/>')
        text(696, y + 5, f"{value:.1f}%", anchor="end")
    text(24, 38, "Greek manuscript differences and translation predictions", 18, weight="bold")
    text(24, 62, "Two measures for nouns, verbs, adjectives and adverbs", 14, soft)
    y = 98
    text(24, y, "Words differing from the Greek reference, by century", 15, blue, weight="bold")
    for r in out["copies by century"]:
        if r["copies"] < 5:
            continue
        y += 26
        name = f"{r['from']}th" if r["from"] == r["to"] else ("2nd" if r["from"] == 2 else f"{r['from']}th") + f"–{r['to']}th"
        row(f"{name} century, {r['copies']} copies", *r["content words not kept"], blue)
    y += 44
    text(24, y, "Greek words the program missed, by translation", 15, rust, weight="bold")
    for t in sorted((t for t in out["each translation"].values() if t["in main figure"]), key=lambda t: -t["kept"]):
        y += 26
        row(f"{t['name'].split(',')[0]}, {t['name'].split(', ')[-1]} {t['year']}" if ", " in t["name"] else f"{t['name']} {t['year']}", 100 - t["kept"], 0, 0, rust)
    y += 44
    text(24, y, "Exploratory adjustment after AI review of 100 failed predictions", 15, rust, weight="bold")
    y += 26
    row("Typical translation", *out["after rereading"]["translation"], rust)
    y += 34
    lines = [f'<line x1="{x(v)}" x2="{x(v)}" y1="110" y2="{y - 14}" stroke="#dfe3e9" stroke-width="1"/>' for v in range(0, 51, 10)]
    for v in range(0, 51, 10):
        text(x(v), y + 4, f"{v}%", 13, soft, "middle")
    text(24, y + 32, "Lines show 95% ranges. Romans, Galatians and Ephesians.", 13, soft)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 {y + 50}" font-family="Helvetica, Arial, sans-serif">',
           "<title>How much copying and translation changed three New Testament letters</title>", f'<rect width="720" height="{y + 50}" fill="#ffffff"/>', *lines, *body, "</svg>"]
    (ROOT / "docs/how-texts-changed.svg").write_text("\n".join(svg) + "\n", encoding="utf8")


def report():
    """Everything the page quotes, from the stored tables alone."""
    c = Copies()
    data = json.loads((OUT / "translations.json").read_text(encoding="utf8"))
    printed_counts = data["printed texts, whole New Testament"]
    checks = json.loads((OUT / "checks.json").read_text(encoding="utf8"))
    rng = np.random.default_rng(SEED)
    out = {}
    lost, seen = c.lost()
    use = c.whole & c.content
    real = np.array([not n.startswith("=") for n in c.names])
    enough = (seen & use).sum(1) > 0
    late = np.flatnonzero(real & enough & (c.century >= 12))
    rate = lambda l, s, rows, cols=None: np.array([(l[i] & use[i] & (True if cols is None else cols)).sum() / max(1, (s[i] & use[i] & (True if cols is None else cols)).sum()) for i in rows])

    # 1. Copying, by century
    kinds = {name: k for k, name in enumerate(GRADES)}
    table = []
    votes = collections.defaultdict(lambda: np.zeros(len(c.names)))
    whole = {k: {"45": 0, "48": 1, "49": 2}[k[:2]] for k in c.order}
    letters_of = np.array([[c.whole[i, c.index[first]] for first in ("45001001001", "48001001001", "49001001001")] for i in range(len(c.names))])
    for spot, form, rule, grade, who in c.readings:
        if grade == "added":
            part = {"45": 0, "48": 1, "49": 2}[spot[:2]]
            for w in who:
                votes[rule][c.row[w]] += letters_of[c.row[w], part]
    for low, high in [(2, 6), (6, 9), (9, 10), (10, 11), (11, 12), (12, 13), (13, 14), (14, 15), (15, 16), (16, 18)]:
        rows = np.flatnonzero(real & enough & (c.century >= low) & (c.century < high))
        size = np.array([((c.rules[i] >= 0) & c.whole[i]).sum() for i in rows])
        content = rate(lost, seen, rows)
        draws = np.median(content[rng.integers(len(rows), size=(2000, len(rows)))], 1)
        entry = {"from": low, "to": high - 1, "copies": len(rows), "content words not kept": share([np.median(content), *np.percentile(draws, (2.5, 97.5))])}
        for name in ("near", "different", "missing", "unknown"):
            entry[name] = share([np.median([((c.grades[i] == kinds[name]) & use[i]).sum() / ((c.grades[i] >= 0) & use[i]).sum() for i in rows])])[0]
        entry["per 100 words"] = {}
        for k, rule in enumerate(RULES[1:], 1):
            found = np.array([((c.rules[i] == k) & c.whole[i]).sum() + votes[rule][i] for i in rows])
            entry["per 100 words"][rule] = share([np.median(found / size)])[0]
        table.append(entry)
    out["copies by century"] = table
    dated = np.flatnonzero(real & enough & (c.century >= 9) & (c.century < 18))
    x, y = c.century[dated], rate(lost, seen, dated)
    slopes = [np.polyfit(x[p], y[p], 1)[0] for p in rng.integers(len(dated), size=(2000, len(dated)))]
    out["change per century, 9th to 17th"] = share([np.polyfit(x, y, 1)[0], *np.percentile(slopes, (2.5, 97.5))], 3)

    # 2. The comparison
    words = c.words
    keys = [k for k in words[0] if k in {**KJV, **HAND}]
    good = [k for k in keys if trusted(data["translations"][k])]
    letters = {k: np.array([w[k] for w in words]) for k in keys + ["GREEK"]}
    cells = {k: {g: letters[k] == g for g in "kndmu"} for k in letters}
    loss = lambda k, cols=None: float((~cells[k]["k"] & (cells[k]["n"] | cells[k]["d"] | cells[k]["m"]) & (True if cols is None else cols)).sum() / ((cells[k]["k"] | cells[k]["n"] | cells[k]["d"] | cells[k]["m"]) & (True if cols is None else cols)).sum())
    verse_lost, verse_seen = c.by_verse(lost & use, c.content), c.by_verse(seen & use, c.content)
    many = verse_lost.shape[1]
    t_lost = np.array([np.bincount(c.verse, (cells[k]["n"] | cells[k]["d"] | cells[k]["m"]).astype(float), many) for k in keys])
    t_seen = np.array([np.bincount(c.verse, (cells[k]["k"] | cells[k]["n"] | cells[k]["d"] | cells[k]["m"]).astype(float), many) for k in keys])

    def draw(rows, bibles, rounds=2000):
        spots = [keys.index(k) for k in bibles]
        got = []
        for _ in range(rounds):
            w = np.bincount(rng.integers(many, size=many), minlength=many).astype(np.float32)
            r, b = rng.choice(rows, len(rows)), rng.choice(spots, len(spots))
            copy = np.median(verse_lost[r] @ w / np.maximum(1, verse_seen[r] @ w))
            bible = np.median(t_lost[b] @ w / (t_seen[b] @ w))
            got.append((copy, bible, bible / copy))
        return np.array(got)
    found = draw(late, good)
    copy, translation = float(np.median(rate(lost, seen, late))), float(np.median([loss(k) for k in good]))
    out["main"] = {"late copies": len(late), "translations": good, "copy": share([copy, *np.percentile(found[:, 0], (2.5, 97.5))], 3),
                   "translation": share([translation, *np.percentile(found[:, 1], (2.5, 97.5))], 1),
                   "times": [round(float(v), 1) for v in (translation / copy, *np.percentile(found[:, 2], (2.5, 97.5)))],
                   "most changed late copy": share([rate(lost, seen, late).max()], 3)[0], "least changed translation": share([min(loss(k) for k in good)], 1)[0]}
    unknown = (c.grades == UNKNOWN)
    edge = {"copy, unknown forms kept": np.median(rate(lost, seen | unknown, late)), "copy, unknown forms lost": np.median(rate(lost | unknown, seen | unknown, late)),
            "translation, untestable words kept": np.median([(cells[k]["n"] | cells[k]["d"] | cells[k]["m"]).sum() / (letters[k] != "-").sum() for k in good]),
            "translation, untestable words lost": np.median([1 - cells[k]["k"].sum() / (letters[k] != "-").sum() for k in good]),
            "translation, less the share of names our reader misses": np.median([1 - (1 - loss(k)) / (data["translations"][k]["names"]["kept"] / tested(data["translations"][k]["names"])) for k in good])}
    out["edges"] = {k: share([v])[0] for k, v in edge.items()}
    out["parts of the loss"] = {
        "copy": {n: share([np.median([((c.grades[i] == kinds[n]) & use[i]).sum() / (seen[i] & use[i]).sum() for i in late])])[0] for n in ("near", "different", "missing")},
        "translation": {n: share([np.median([cells[k][g].sum() / tested(data["translations"][k]["letters"]) for k in good])], 1)[0] for n, g in (("near", "n"), ("different", "d"), ("missing", "m"))}}
    out["each translation"] = {}
    for k in [*keys, "VULG", "GOTH", "GREEK"]:
        t = data["translations"][k]
        n = tested(t["letters"])
        out["each translation"][k] = {"name": t["name"], "year": t["year"], **{g: share([t["letters"][g] / n], 1)[0] for g in ("kept", "near", "different", "missing")},
                                      "untestable": share([t["letters"]["untestable"] / (n + t["letters"]["untestable"])], 1)[0], "names kept": share([t["names"]["kept"] / tested(t["names"])], 1)[0],
                                      "placebo kept": share([t["placebo"]["kept"] / tested(t["placebo"])], 1)[0], "linked": share([t["content words linked in the letters"]], 1)[0],
                                      "covered": share([t["letter verses covered"]], 1)[0], "in main figure": k in good}

    # Rereading one by one: which translation losses are our own mistakes?
    with open(OUT / "reread-translations.tsv", encoding="utf8") as handle:
        loss_rows = list(csv.DictReader(handle, delimiter="\t"))
    verdicts = collections.Counter(r["verdict"] for r in loss_rows)
    with open(OUT / "reread-copies.tsv", encoding="utf8") as handle:
        copy_rows = [r for r in csv.DictReader(handle, delimiter="\t")]
    copy_verdicts = collections.Counter(r["verdict"] for r in copy_rows)
    graded = [r["verdict"] for r in copy_rows if r["grade"] != "unknown"]
    read = sum(verdicts.values())
    true = (verdicts["blurred"] + verdicts["fine shade"]) / read
    luck = rng.binomial(read, true, len(found)) / read
    copy_true = sum(v in ("word missing", "another word") for v in graded) / len(graded)
    fair = found[:, 1] * luck
    out["after rereading"] = {
        "translation losses read": read, "verdicts": dict(verdicts), "copy differences read": sum(copy_verdicts.values()), "copy verdicts": dict(copy_verdicts),
        "translation": share([translation * true, *np.percentile(fair, (2.5, 97.5))], 1), "translation, only clear blurs": share([translation * verdicts["blurred"] / read], 1)[0],
        "copy": share([copy * copy_true])[0],
        "times, copies left as they are": [round(float(v), 1) for v in (translation * true / copy, *np.percentile(fair / found[:, 0], (2.5, 97.5)))]}

    # The four Bibles differ in how often the program was right, so this range draws whole Bibles too. A separate generator keeps the other ranges as they were.
    own = np.random.default_rng(SEED)
    is_true = {k: np.array([r["verdict"] in ("blurred", "fine shade") for r in loss_rows if r["Bible"] == k]) for k in sorted({r["Bible"] for r in loss_rows})}
    wide = []
    for auto in found[:, 1]:
        picked = [is_true[k] for k in own.choice(list(is_true), len(is_true))]
        wide.append(auto * np.concatenate([own.choice(v, len(v)) for v in picked]).mean())
    wide = np.array(wide)
    out["after rereading"]["true losses among those read, by Bible"] = {k: [int(v.sum()), len(v)] for k, v in is_true.items()}
    out["after rereading"]["translation, Bibles allowed to differ"] = share(np.percentile(wide, (2.5, 97.5)), 1)
    out["after rereading"]["times, Bibles allowed to differ"] = [round(float(v), 1) for v in np.percentile(wide / found[:, 0], (2.5, 97.5))]

    # 3. Attempts to break it
    tests = {}
    slipped = {k: set(v.split()) for k, v in data["verses where the word match looks wrong"].items()}
    clean = {k: np.array([place[:8] not in slipped[k] for place in c.order]) for k in good}
    sound = [r["verdict"] in ("blurred", "fine shade") for r in loss_rows if r["place"][:8] not in slipped[r["Bible"]]]
    straight = float(np.median([loss(k, clean[k]) for k in good]))
    tests["without verses where the word match looks wrong"] = [None, share([straight], 1)[0]]
    tests["the same, after rereading"] = [None, share([straight * sum(sound) / len(sound)], 1)[0]]
    tests["the same, losses read"] = [None, len(sound)]
    tests["the same, verses left out"] = {k: len(slipped[k]) for k in good}
    agreed = np.array([all(w[t] == "0" for t in ("TR", "RP", "WH")) for w in words])
    tests["only words on which four printed editions agree"] = [share([np.median(rate(lost, seen, late, agreed))])[0], share([np.median([loss(k, agreed) for k in good])], 1)[0]]
    for ruler, name in (("=RP", "ruler: Byzantine text"), ("P46", "ruler: oldest manuscript, P46")):
        l, s = c.lost(ruler)
        tests[name] = [share([np.median(rate(l, s, late))])[0], None]
    values = rate(lost, seen, late)
    tests["without the most changed tenth of copies"] = [share([np.median(np.sort(values)[:int(len(values) * 0.9)])])[0], None]
    full = [i for i in late if letters_of[i].all()]
    kept_one = []
    for i in full:
        near_kin = [j for j in kept_one if ((lost[i] | lost[j]) & (c.read[i] != c.read[j]) & seen[i] & seen[j] & c.content).sum() / (seen[i] & seen[j] & c.content).sum() < 0.01]
        if not near_kin:
            kept_one.append(i)
    tests["one copy from each close group"] = [share([np.median(rate(lost, seen, kept_one))])[0], None]
    tests["close groups"] = [len(full), len(kept_one)]
    plain_copies = [i for i in late if c.names[i] not in COMMENTED and not c.names[i].startswith("L")]
    tests["without commentaries and lectionaries"] = [share([np.median(rate(lost, seen, plain_copies))])[0], None]
    tests["without commentaries and lectionaries, number"] = [len(plain_copies), None]
    tests["all thirteen modern translations, no quality gate"] = [None, share([np.median([loss(k) for k in keys])], 1)[0]]
    for n, letter in enumerate(LETTERS):
        cols = np.array([whole[k] == n for k in c.order])
        rows = [i for i in late if letters_of[i][n]]
        tests[letter + " alone"] = [share([np.median(rate(lost, seen, rows, cols))])[0], share([np.median([loss(k, cols) for k in good])], 1)[0]]
    fragments = [i for i in range(len(c.names)) if real[i] and not enough[i] and (seen[i] & c.content).sum() >= 50 and c.century[i] < 10]
    pieces = [(lost[i] & c.content).sum() / (seen[i] & c.content).sum() for i in fragments]
    tests["early fragments"] = [share([np.median(pieces)])[0], None]
    tests["early fragments, number"] = [len(fragments), None]
    out["tests"] = tests
    two = {}
    for name, chapters in checks["two bibles"].items():
        t = np.array([[v[k] for k in ("words", "absent", "greek differs", "both")] for v in chapters.values()], float)
        sums = t[rng.integers(len(t), size=(2000, len(t)))].sum(1)
        a = t.sum(0)
        two[name] = {"words": int(a[0]), "absent": int(a[1]), "absent share": share([a[1] / a[0]], 1)[0], "absent words where the Greek differs": int(a[3]),
                     "share": share([a[3] / a[1], *np.percentile(sums[:, 3] / sums[:, 1], (2.5, 97.5))], 1), "share among words present": share([(a[2] - a[3]) / (a[0] - a[1])], 1)[0]}
    # Words that the longer Greek text adds have no place in the count above. Even if every one of them were absent from the Berean:
    extra = printed_counts["TR"]["added meaning"]
    k = two["King James"]
    k["share if every added Greek word counted"] = share([(k["absent words where the Greek differs"] + extra) / (k["absent"] + extra)], 1)[0]
    k["added Greek words"] = extra
    out["two bibles"] = two
    out["planted changes found"] = checks["planted"]
    out["same copy transcribed twice"] = {k: [v["differ"], v["both"]] for k, v in checks["cntr"]["same copy, two transcriptions"].items()}
    out["whole New Testament, early copies"] = {k: [share([v.get("kept", 0) / (sum(v.values()) - v.get("unknown", 0))], 1)[0], sum(v.values())] for k, v in checks["cntr"]["whole New Testament"].items() if sum(v.values()) >= 1000}

    # 4. The list for readers
    status, strict, readings, have = lists(c)
    summary = {}
    for n, letter in enumerate([*LETTERS, "all"]):
        places = [k for k in c.order if k in status and (letter == "all" or whole[k] == n)]
        total = sum(letter == "all" or whole[k] == n for k in c.order)
        entry = {"words": total, "with three early witnesses": len(places)}
        for title, table in (("standard", status), ("strict", strict)):
            entry[title] = {s: share([sum(table[k] == s for k in places) / len(places)], 1)[0] for s in ("secure", "open", "disputed")}
        entry["shade counted as disputed"] = share([sum(status[k] == "disputed" or status[k, "shade"] for k in places) / len(places)], 1)[0]
        blocks = sorted({k[:8] for k in places})
        draws = []
        for s in ("secure", "open", "disputed"):
            good_, all_ = (np.array([sum(status[k] == s for k in places if k[:8] == b) for b in blocks]), np.array([sum(k[:8] == b for k in places) for b in blocks])) if letter != "all" or n == 3 else (0, 0)
            pick = rng.integers(len(blocks), size=(2000, len(blocks)))
            entry["standard"][s] = [entry["standard"][s], *share(np.percentile(good_[pick].sum(1) / all_[pick].sum(1), (2.5, 97.5)), 1)]
        entry["verses with no disputed word"] = share([1 - len({k[:8] for k in places if status[k] == "disputed"}) / len(blocks)], 1)[0]
        summary[letter] = entry
    out["secure, open, disputed"] = summary
    ranked = []
    early = early_witnesses(c)
    kin = {n: "010+012" if n == "06" else v for n, v in early.items()}   # Claromontanus shares much with 010 and 012
    joined = lists(c, kin)[0]
    joined = [v for k, v in joined.items() if isinstance(k, str)]
    out["disputed share if 06, 010 and 012 count as one copy"] = share([joined.count("disputed") / len(joined)], 1)[0]
    for k in c.order:
        if status.get(k) != "disputed":
            continue
        rivals = [(e, key) for key, e in readings[k].items() if len(e[1]) >= 2 and e[0].most_common(1)[0][0][1] in ("meaning", "unknown")]
        if not rivals:   # a little word inside a phrase that was left out: the phrase is listed under its main word
            continue
        e, key = max(rivals, key=lambda r: len(r[0][1]))
        later = np.mean([n in e[2] for i, n in enumerate(c.names) if c.century[i] >= 10 and c.rules[i, c.index[k]] >= 0])
        ranked.append((k, c.words[c.index[k]]["word"], key[0] + e[0].most_common(1)[0][0][0], len(e[1]), int(have[c.index[k]]), round(float(later), 2)))
    out["most divided words"] = [list(r) for r in sorted(ranked, key=lambda r: -min(r[3] / r[4], 1 - r[3] / r[4]))[:90]]

    # 5. Pairs of Greek words
    pairs = {}
    for one, two_ in PAIRS + [["συ S", "συ P"]]:
        name = f"{one}/{two_}"
        got = {k: data["translations"][k]["pairs"][name][0] for k in [*keys, *ANCIENT] if name in data["translations"][k]["pairs"]}
        swap = checks["pairs in early copies"].get(name)
        pairs[name] = {"translations": got, "early copies, swapped": swap}
    out["pairs"] = pairs
    chart(out)
    (OUT / "results.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf8")
    print(json.dumps({k: v for k, v in out.items() if k not in ("pairs", "each translation", "copies by century", "most divided words", "whole New Testament, early copies")}, ensure_ascii=False, indent=None))


def sample():
    """Draw 100 copying differences and 100 translation losses at random and write them out for rereading."""
    rng = np.random.default_rng(SEED + 1)   # the first sample, with SEED, found a mistake in our code: see the page
    c = Copies()
    pool = [(spot, form, rule, grade, w) for spot, form, rule, grade, who in c.readings if grade in ("near", "different", "missing", "unknown")
            and c.content[c.index[spot]] for w in who if not w.startswith("=")]
    picked = [pool[i] for i in sorted(rng.choice(len(pool), 100, replace=False))]
    texts = {letter: dict(copies(letter)) for letter in LETTERS}
    letter_of = {str(n): name for name, (_, n) in LETTERS.items()}
    rows = []
    for spot, form, rule, grade, w in picked:
        n = c.index[spot]
        near = [c.words[m]["word"] for m in range(max(0, n - 4), min(len(c.order), n + 5)) if c.order[m][:8] == spot[:8]]
        tokens = texts[letter_of[spot[:2]]][w][int(spot[2:5]), int(spot[5:8])]
        text = [t[0] if t else "[...]" for t in tokens]
        base = [level(plain(x["word"])) for x in c.words if x["id"][:8] == spot[:8]]
        at = next((j for i, j in align(tuple(map(level, [t for t in text])), tuple(base)) if i is not None and j is not None and j >= int(spot[8:]) - 1), 0)
        j = min(range(len(text)), key=lambda i: abs(i - (int(spot[8:]) - 1 + len(text) - len(base) if at else int(spot[8:]) - 1))) if text else 0
        rows.append([spot, w, c.words[n]["word"], form or "-", rule, grade, " ".join(near), " ".join(text[max(0, j - 6):j + 7])])
    (RAW / "sample-copies.tsv").write_text("\n".join("\t".join(r) for r in rows) + "\n", encoding="utf8")
    rng = np.random.default_rng(SEED)
    words = reference()
    table = {w["id"]: w for w in words}
    pool = []
    for key in ("KJV", "YLT", "BSB", "RV09"):
        rendered = king_james(words)[0] if key == "KJV" else by_hand(key)
        for k, (grade, guess) in json.loads((RAW / f"scored/{key}.json").read_text())[1].items():
            if grade in "ndm":
                pool.append([k, key, table[k]["text"], table[k]["head"], {"n": "near", "d": "different", "m": "missing"}[grade], " ".join(rendered.get(k, ("-",))), guess or "-", table[k]["gloss"]])
    texts = {"KJV": kjv_text(), **{k: plain_text(k) for k in ("YLT", "BSB", "RV09")}}
    rows = []
    for i in sorted(rng.choice(len(pool), 100, replace=False)):
        r = pool[i]
        rows.append(r + [" ".join(texts[r[1]][r[0][:8]])])
    (RAW / "sample-translations.tsv").write_text("\n".join("\t".join(r) for r in rows) + "\n", encoding="utf8")


# ---------------------------------------------------------------- the reader's page

FAMOUS = {"01": "Sinaiticus", "02": "Alexandrinus", "03": "Vaticanus", "04": "Ephraemi", "06": "Claromontanus", "010": "Augiensis", "012": "Boernerianus",
          "015": "Coislinianus", "016": "Freerianus", "018": "Mosquensis", "020": "Angelicus", "025": "Porphyrianus", "P46": "Chester Beatty II"}
SHOWN = ("KJV", "YLT", "BSB", "JFA11")


def spelled(key):
    """{verse: text} with its own capitals and punctuation."""
    out = collections.defaultdict(str)
    if key == "KJV":
        books = {b["name"]: b for b in json.loads((ROOT / "research/editions/KJV.json").read_text(encoding="utf8"))["books"]}
        for name, (_, number) in LETTERS.items():
            for chapter in books[name]["chapters"]:
                for v in chapter["verses"]:
                    out["%d%03d%03d" % (number, chapter["chapter"], v["verse"])] = v["text"].strip()
        return out
    language = HAND[key][0].split("/")[0]
    with open(RAW / f"alignments/data/{language}/targets/{key}/nt_{key}.tsv", encoding="utf8") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE))
    for r in rows:
        out[r["id"][:8]] += r["text"] + ("" if r.get("skip_space_after") else " ")
    return {k: v.strip() for k, v in out.items()}


def written_labels():
    """{(place or "*", levelled form): (Portuguese, English or "")}, written for this study. No other label is shown in Portuguese. "?" means that the meaning is not clear and no label is shown."""
    rows = [line.split("\t") for line in (OUT / "labels.tsv").read_text(encoding="utf8").splitlines()[1:]]
    return {(r[0], " ".join(level(plain(x)) for x in r[1].split())): (r[2], r[3].strip("-")) for r in rows}


# The Greek reflexive also serves the second person when the speaker quotes a command.
ENGLISH = {("45013009", "εαυτον"): "yourself, or himself", ("48005014", "εαυτον"): "yourself, or himself"}


ARTICLES = set("ο η το οι αι τα του τησ τω τη των τοισ ταισ τον την τουσ τασ".split())


FRAGMENTS = set("of up on in out for to from with by at ye you i he it we they is was are were be hath have has the a an that who which not and".split())


def hidden_matches(rendered, words):
    """{Bible: places} whose word match is not shown: found by the program or by reading the verses in alignment-check.tsv."""
    base = verse_table(words)
    out = {}
    for k in SHOWN:
        verses, single = shifted(rendered[k], words, k == "JFA11")
        out[k] = single | {w["id"] for v in verses for w in base[v]}
        if k in ("KJV", "YLT"):   # "of" for "proclaimed": the file tags one little word of a longer phrase
            out[k] |= {w["id"] for w in words if w["content"] and rendered[k].get(w["id"]) and set(rendered[k][w["id"]]) <= FRAGMENTS
                       and w["lemma"] not in ("ειμι", "ενι", "εχω", "γινομαι", "υπαρχω")}
    for line in (OUT / "alignment-check.tsv").read_text(encoding="utf8").splitlines()[1:]:
        verse, k, _, which = line.split("\t")
        out[k] |= {w["id"] for w in base[verse]} if which == "all" else {base[verse][int(n) - 1]["id"] for n in which.split() if n != "-"}
    return out


def page():
    """One data file per letter for the site, and a small file with the totals and the most divided words."""
    words = reference()
    base = verse_table(words)
    info = {w["id"]: w for w in words}
    c = Copies()
    status, strict, readings, have = lists(c)
    results = json.loads((OUT / "results.json").read_text(encoding="utf8"))
    lexicon = Lexicon(words)
    rendered = {k: king_james(words)[0] if k == "KJV" else by_hand(k) for k in SHOWN}
    unseen = hidden_matches(rendered, words)
    dark = [sum(verse[:2] in ("45", "48", "49") and all(w["id"] in unseen[k] for w in ws) for verse, ws in base.items()) for k in SHOWN]
    by_hand_label = written_labels()
    # Which other Greek words stand behind the same English or Portuguese word?
    common = {k: collections.Counter(t for r in rendered[k].values() for t in set(r)) for k in SHOWN}
    paired = {k: collections.Counter((t, info[i]["lemma"]) for i, r in rendered[k].items() if i in info for t in set(r)) for k in SHOWN}
    # The word of a phrase that carries the sense: often used for this Greek word, seldom for others.
    main = lambda k, r, l: max(r, key=lambda t: (paired[k][t, l] / common[k][t] ** 0.5, t))
    behind = {k: collections.defaultdict(collections.Counter) for k in SHOWN}
    of_word = {k: collections.Counter(info[i]["lemma"] for i in rendered[k] if i in info) for k in SHOWN}
    heads = {}
    for w in words:
        heads.setdefault(w["lemma"], w["head"])
        if w["content"]:
            for k in SHOWN:
                if w["id"] in rendered[k]:
                    behind[k][main(k, rendered[k][w["id"]], w["lemma"])][w["lemma"]] += 1

    glossed = collections.defaultdict(collections.Counter)
    for w in words:
        glossed[w["level"]][re.sub(r"[\[\]]", "", w["gloss"])] += 1

    usual = collections.defaultdict(collections.Counter)
    for w in words:
        usual[w["lemma"]][re.sub(r"[\[\]]", "", w["gloss"])] += 1
    lemmas_of = lambda form: {l for l, _ in lexicon.forms.get(level(form), ())} & set(heads)

    def sense(lemma, code):
        """What a gloss depends on. Subject and object forms of a noun share one gloss."""
        parts = grammar(code)
        return (lemma, *parts) if code.startswith("V") else (lemma, *parts[:3], parts[3][:1].translate({ord(x): "" for x in "NAV"}))

    def meaning(form, place, instead=None):
        """Short English and Portuguese labels. Another form of the word it stands in for gets "~" where no form-specific gloss exists."""
        if not form:
            return ["", ""]
        exact, lemmas = glossed.get(level(form)), sorted(lemmas_of(form), key=lambda l: (-sum(usual[l].values()), l))
        same = bool(instead) and instead in lemmas
        local, english = by_hand_label.get((place, level(form))) or by_hand_label.get(("*", level(form))) or ("~" if same else "", "")
        if english:
            return [english.strip("?"), local.strip("?")]
        if (place[:8], plain(form)) in ENGLISH:
            return [ENGLISH[place[:8], plain(form)], local]
        # A gloss is shown only when the form can mean one thing: one dictionary word in one grammatical form.
        clear = exact and len({sense(l, g) for l, g in lexicon.forms.get(level(form), ())}) == 1
        return [exact.most_common(1)[0][0].strip("- ") if clear else "~" if same else "", local]
    ending = lambda text: re.sub("σ(?= |$)", "ς", text)   # sigma as printed at the end of a word
    early = early_witnesses(c)
    texts = {k: spelled(k) for k in SHOWN}
    tops = {}
    for letter, (_, number) in LETTERS.items():
        transcripts = {n: t for n, t in copies(letter)}
        there = [n for n in early if c.whole[c.row[n]][[i for i, k in enumerate(c.order) if k.startswith(str(number))]].any()
                 or (c.rules[c.row[n]][[i for i, k in enumerate(c.order) if k.startswith(str(number))]] >= 0).any()]
        there.sort(key=lambda n: (c.century[c.row[n]], not n.startswith("P"), n))
        mark = {n: chr(65 + i) if i < 26 else chr(71 + i) for i, n in enumerate(there)}   # one letter for each early copy
        later = np.array([(c.century[i] > 9) and not n.startswith("=") for i, n in enumerate(c.names)])
        editions = {"=TR": 1, "=RP": 2, "=WH": 4}
        chapters = collections.defaultdict(dict)
        for verse, ws in base.items():
            if not verse.startswith(str(number)):
                continue
            row = []
            for w in ws:
                n = c.index[w["id"]]
                seen = c.rules[:, n] >= 0
                entries = []
                for (sign, lev, _), (forms, votes, who) in readings[w["id"]].items():
                    (form, rule), _count = forms.most_common(1)[0]
                    olds = "".join(sorted(mark[x] for x in who if x in mark))
                    count = sum(later[c.row[x]] for x in who)
                    if olds or count * 20 >= (later & seen).sum():
                        entries.append({"sign": sign, "form": form, "rule": rule, "old": olds, "votes": votes, "who": who, "later": int(count), "ed": sum(v for e, v in editions.items() if e in who)})
                # Added words: each copy is listed once, under the exact words it adds, so no copy is credited with words it lacks.
                bag = collections.defaultdict(dict)
                for (sign, lev, rule), (forms, votes, who) in readings[w["id"]].items():
                    if sign:
                        for x in who:
                            bag[x][lev] = max(bag[x].get(lev, 0), RULES.index(rule))
                groups = collections.defaultdict(list)
                spoken = {}
                for x in sorted(bag, key=lambda x: (x.startswith("="), x)):
                    want = bag[x]
                    if x in transcripts:
                        text = [t[0] for t in respaced([t for t in transcripts[x].get((int(verse[2:5]), int(verse[5:])), []) if t], [w["level"] for w in ws])]
                        near = [level(t) for t in text]
                        spans = [(j - i, i, j) for i in range(len(text)) for j in range(i + len(want), min(len(text), i + 2 * len(want) + 4) + 1) if set(want) <= set(near[i:j])]
                        _, i, j = min(spans) if spans else (0, 0, 0)
                        phrase = [t for t in text[i:j] if level(t) in want] or sorted(want)
                    else:   # a printed edition: borrow the word order of a copy that adds the same words
                        phrase = next((spoken[y] for y in spoken if set(bag[y]) == set(want)), sorted(want))
                    spoken[x] = phrase
                    groups[" ".join(map(level, phrase))].append(x)
                out = [[0 if e["form"] else 1, ending(e["form"]), *meaning(e["form"], w["id"], w["lemma"]), RULES.index(e["rule"]), e["old"], e["later"], e["ed"], int(bool(e["form"]) and loose(level(e["form"])) == loose(w["level"]))]
                       for e in sorted((e for e in entries if not e["sign"]), key=lambda e: (-len(e["votes"]), -e["later"]))]
                extra = []
                for who in groups.values():
                    olds = "".join(sorted(mark[x] for x in who if x in mark))
                    count = int(sum(later[c.row[x]] for x in who))
                    if olds or count * 20 >= (later & seen).sum():
                        phrase = collections.Counter(" ".join(spoken[x]) for x in who).most_common(1)[0][0]
                        glosses = [meaning(t, w["id"]) for t in phrase.split()]
                        # Glosses strung together do not make a phrase, so an added phrase has a label only when it was written by hand or has one main word.
                        known = [x for t, x in zip(phrase.split(), glosses) if t not in ARTICLES]
                        local, english = by_hand_label.get((w["id"], " ".join(map(level, phrase.split())))) or (" " in phrase and by_hand_label.get(("*", " ".join(map(level, phrase.split()))))) or (known[0][::-1] if len(known) == 1 else ("", ""))
                        extra.append([2, ending(phrase), english.strip("?~"), local.strip("?~"), max(max(bag[x].values()) for x in who),
                                      olds, count, sum(v for e, v in editions.items() if e in who), 0])
                out += sorted(extra, key=lambda e: (-len(e[5]), -e[6], e[1]))
                shown = []
                for k in SHOWN[:3]:   # Almeida was matched by computer and is wrong too often to show word by word
                    r = rendered[k].get(w["id"])
                    if not r or w["kind"] == "det" or w["id"] in unseen[k]:   # 0 none found, 1 looks wrong and is hidden, 2 articles are not matched
                        shown.append(2 if w["kind"] == "det" else 1 if w["id"] in unseen[k] else 0)
                        continue
                    capital = {tidy(t): t for t in reversed(re.findall(r"[^\W\d_]+(?:['’][^\W\d_]+)?", texts[k].get(verse, "")))}
                    # The King James often says a word twice for one Greek word, or follows a longer Greek text. Each is shown once.
                    phrase = " ".join(capital.get(t, t) for t in (dict.fromkeys(r) if k == "KJV" else r))
                    token = main(k, r, w["lemma"])
                    others = [[heads[l], m] for l, m in behind[k][token].most_common(8) if l != w["lemma"] and m >= 3
                              and m >= 0.05 * sum(behind[k][token].values()) and m >= 0.2 * of_word[k][l]][:3] if w["content"] else []
                    shown.append([phrase, token, others] if others else phrase)
                state = ["secure", "open", "disputed"].index(status[w["id"]]) if w["id"] in status else 3
                row.append([w["text"], w["head"], state, "".join(mark[x] for x in there if c.rules[c.row[x], n] >= 0), [int((later & seen & (c.read[:, n] == 0)).sum()), int((later & seen).sum())], out, shown])
            chapters[int(verse[2:5])][int(verse[5:])] = [[texts["KJV"].get(verse, ""), texts["JFA11"].get(verse, "")], row]
        name = letter.lower()
        payload = {"copies": [[n, FAMOUS.get(n, ""), float(c.century[c.row[n]])] for n in there], "chapters": chapters}
        (ROOT / f"public/words-{name}.js").write_text("window.words" + letter + "=" + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf8")
        ranked, met = [], set()   # the most divided word of each verse
        for r in results["most divided words"]:
            if r[0].startswith(str(number)) and r[0][:8] not in met:
                met.add(r[0][:8])
                ranked.append(r)
        tops[name] = {"lengths": [max(v) for v in chapters.values()], "shares": results["secure, open, disputed"][letter]["standard"], "strict": results["secure, open, disputed"][letter]["strict"],
                      "calm": results["secure, open, disputed"][letter]["verses with no disputed word"], "words": len([k for k in c.order if k.startswith(str(number))]),
                      "copies": sum(bool(c.whole[i, c.index[str(number) + "001001001"]]) and not n.startswith("=") for i, n in enumerate(c.names)),
                      "divided": [[int(r[0][2:5]), int(r[0][5:8]), int(r[0][8:]) - 1, r[1], ending(r[2]), *meaning(r[2].lstrip("+"), r[0], None if r[2].startswith("+") else info[r[0]]["lemma"]), by_hand_label.get((r[0], level(plain(r[1]))), ("", ""))[1] or re.sub(r"[\[\]]", "", info[r[0]]["gloss"]).strip("- "), by_hand_label.get((r[0], level(plain(r[1]))), ("", ""))[0], r[3], r[4]] for r in ranked[:12]]}
    facts = {"copy": results["main"]["copy"], "translation": results["after rereading"]["translation"], "raw": results["main"]["translation"], "wide": results["after rereading"]["translation, Bibles allowed to differ"],
             "hidden": dark, "oldest": round(results["after rereading"]["translation"][0] / results["tests"]["ruler: oldest manuscript, P46"][0], 1), "times": results["after rereading"]["times, copies left as they are"],
             "bibles": results["two bibles"]["King James"]["share"], "all": results["secure, open, disputed"]["all"]["standard"], "letters": tops}
    (ROOT / "public/words-index.js").write_text("window.wordsIndex=" + json.dumps(facts, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf8")
    for path in sorted((ROOT / "public").glob("words-*.js")):
        print(path.name, path.stat().st_size)


IGNTP = "https://edata.bham.ac.uk/"
FILES = {"Romans.zip": IGNTP + "1111/5/Romans-transcriptions.zip", "Galatians.zip": IGNTP + "1107/7/Galatians-transcriptions.zip",
         "Ephesians.zip": IGNTP + "1109/7/Ephesians-transcriptions.zip", "kjv.zip": "https://ebible.org/Scriptures/eng-kjv2006_usfm.zip"}
# eBible rebuilds this file under one address, so the copy used here, built on 25 December 2026, is named by its checksum.
KJV_SHA256 = "66d1480f2ce891547d0006cde812eafca759876d74d928b161770475a1e2e56e"
# Folder: repository, commit, the paths needed, and the subfolder that holds them.
REPOSITORIES = {
    "alignments": ("Clear-Bible/Alignments", "c99bd0ae6946775f932517656308ca19fc706921", None, ""),
    "macula": ("Clear-Bible/macula-greek", "8423afe47b9e8f24b7772e808af45c7159a6fe7e", ["SBLGNT/tsv/macula-greek-SBLGNT.tsv"], ""),
    "proiel": ("proiel/proiel-treebank", "8e388967a1335ed12335ddc655fe46993ee7d57a", ["*-nt.xml", "marianus.xml"], ""),
    "cntr": ("Center-for-New-Testament-Restoration/transcriptions", "97ed2359ff0dd785641ff013f1481117d1b77105", ["manuscripts/", "critical texts/"], ""),
    "tagnt": ("STEPBible/STEPBible-Data", "5de0a47f35f0fc13dfe1430d104e5db8a4285f9c", ["/Translators Amalgamated OT+NT/TAGNT*"], "Translators Amalgamated OT+NT"),
    "byz": ("byztxt/byzantine-majority-text", "ec71074459e13b7ef9c3831fcc804d5e364f2dfc", ["editions/rp2018-2023/csv/strongs/with-parsing/"], "editions/rp2018-2023/csv/strongs/with-parsing"),
}


def fetch():
    """Download what is missing. Existing files and folders are left alone."""
    RAW.mkdir(parents=True, exist_ok=True)
    for name, url in FILES.items():
        if not (RAW / name).exists():
            print(url)
            part = RAW / (name + ".part")
            request = urllib.request.Request(url, headers={"User-Agent": "text-change/1.0"})
            with urllib.request.urlopen(request) as source, open(part, "wb") as target:
                shutil.copyfileobj(source, target)
            part.rename(RAW / name)
    if hashlib.sha256((RAW / "kjv.zip").read_bytes()).hexdigest() != KJV_SHA256:
        print("Warning: the King James file has changed since this study, so its figures may move slightly.")
    for name, (repository, commit, paths, inside) in REPOSITORIES.items():
        if (RAW / name).exists():
            continue
        if paths is None:   # the texts and alignments of the translations used here
            paths = [f"/data/{HAND[k][0]}.json" for k in HAND] + [f"/data/{HAND[k][0].split('/')[0]}/targets/{k}/nt_{k}.tsv" for k in HAND]
        folder = RAW / ("source-" + name)
        print("https://github.com/" + repository)
        git = lambda *words, **more: subprocess.run(["git", "-C", str(folder), *words], check=True, **more)
        if not folder.exists():
            subprocess.run(["git", "clone", "--quiet", "--filter=blob:none", "--no-checkout", "https://github.com/" + repository, str(folder)], check=True)
        git("sparse-checkout", "set", "--no-cone", "--stdin", input="\n".join(paths), text=True)
        git("checkout", "--quiet", commit)
        (RAW / name).symlink_to((folder / inside).resolve(), target_is_directory=True)


def main():
    commands = {k: globals()[k] for k in ("fetch", "collate", "translate", "tables", "verify", "report", "sample", "page") if k in globals()}
    if len(sys.argv) < 2 or sys.argv[1] not in commands:
        sys.exit(__doc__)
    commands[sys.argv[1]](*([sys.argv[2:]] if sys.argv[2:] else []))


if __name__ == "__main__":
    main()
