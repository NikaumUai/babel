"""Offline checks for scripts/text_change.py. No download needed."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import text_change as t

# Spelling habits collapse. Different words stay apart.
assert t.level(t.plain("εἶπεν")) == t.level("ιπε") and t.level(t.plain("καί")) == t.level("κε")
assert t.level(t.plain("ἀλλ’")) == t.level("αλλα") and t.level("τηι") == t.level(t.plain("τῇ"))
assert t.level(t.plain("ἡμῶν")) != t.level(t.plain("ὑμῶν"))
assert t.level(t.plain("ἔχομεν")) != t.level(t.plain("ἔχωμεν"))


# The stored tables agree with each other and with the published numbers.
copies = t.Copies()
saved = json.loads((t.OUT / "results.json").read_text(encoding="utf8"))
real = [i for i, n in enumerate(copies.names) if not n.startswith("=")]
assert len(copies.order) == saved["secure, open, disputed"]["all"]["words"] == 11697
assert len(set(copies.names)) == len(copies.names)
status, strict, readings, have = t.lists(copies)
status = {k: v for k, v in status.items() if isinstance(k, str)}   # the other keys belong to a side count
for letter, (_, book) in t.LETTERS.items():
    own = [k for k in copies.order if k.startswith(str(book))]
    for state in ("secure", "open", "disputed"):
        share = 100 * sum(status[k] == state for k in own) / len(own)
        assert abs(share - saved["secure, open, disputed"][letter]["standard"][state][0]) < 0.06, (letter, state, share)
assert all(have[copies.index[k]] >= 3 for k in status)

# Variants any commentary lists are found, with the copies that carry them.
def carries(place, form):
    return set().union(*(who for (_, _, _), (forms, _, who) in readings[place].items() if any(t.level(f) == t.level(form) for f, _ in forms)))
def place(book, chapter, verse, word):
    return next(k for k in copies.order if k.startswith(f"{book}{chapter:03}{verse:03}") and copies.words[copies.index[k]]["word"] == word)
peace = place(45, 5, 1, "ἔχομεν")
assert status[peace] == "disputed" and {"01", "03", "02", "04"} <= carries(peace, "εχωμεν") and "010" not in carries(peace, "εχωμεν")
fruit = place(49, 5, 9, "φωτὸς")
assert "P46" in carries(fruit, "πνευματοσ") and "03" not in carries(fruit, "πνευματοσ")
assert status[place(45, 5, 1, "πίστεως")] == "secure"
# "Males" in Romans 1:27 has two spellings and no dispute. A phrase left out as a whole is one dispute.
assert all(status[k] != "disputed" for k in copies.order if k.startswith("45001027"))
assert all(status[k] == "disputed" for k in copies.order if k.startswith("45016024"))
assert status[place(49, 1, 1, "Ἐφέσῳ")] == "disputed" and status[next(k for k in copies.order if k.startswith("49001001") and k > place(49, 1, 1, "οὖσιν"))] == "disputed"
verdicts = [line.split("\t") for line in (t.OUT / "sound-alikes.tsv").read_text(encoding="utf8").splitlines()[1:]]
assert len(verdicts) == 63 and {v[5] for v in verdicts} == {"real", "same sense"} and [v[5] for v in verdicts if v[0] == peace] == ["real"]

# The data on the site is the same list.
total = {"secure": 0, "open": 0, "disputed": 0}
for letter in t.LETTERS:
    text = (t.ROOT / f"public/words-{letter.lower()}.js").read_text(encoding="utf8")
    page = json.loads(text[text.index("=") + 1:text.rindex(";")])
    for chapter in page["chapters"].values():
        for _, words in chapter.values():
            for word in words:
                total[("secure", "open", "disputed")[word[2]]] += 1
                assert all(len(set(r[5])) == len(r[5]) and set(r[5]) <= {chr(65 + i) if i < 26 else chr(71 + i) for i in range(len(page["copies"]))} for r in word[5])
assert total == {s: sum(v == s for v in status.values()) for s in total}

def verse(letter, chapter, number):
    text = (t.ROOT / f"public/words-{letter}.js").read_text(encoding="utf8")
    page = json.loads(text[text.index("=") + 1:text.rindex(";")])
    names = lambda marks: {page["copies"][ord(m) - 65 if m < "a" else ord(m) - 71][0] for m in marks}
    return page["chapters"][str(chapter)][str(number)][1], names
# Romans 8:1: Alexandrinus stops after "walk not according to the flesh". Only later copies go on to "but after the Spirit".
words, names = verse("romans", 8, 1)
added = {r[1]: names(r[5]) for r in words[-1][5] if r[0] == 2}
assert "02" in added["μη κατα σαρκα περιπατουσιν"] and not any("02" in who for text, who in added.items() if "πνευμα" in text)
words, names = verse("romans", 8, 24)
added = {r[1]: names(r[5]) for w in words for r in w[5] if r[0] == 2}
assert {"06", "010", "012"} <= added["τι"] and not {"06", "010", "012"} & added["τι και"]
# Translations whose word match slipped are not shown: 1 means hidden, 2 an article.
words, _ = verse("romans", 1, 27)
assert all(w[6][k] in (1, 2) for w in words for k in (0, 2)) and any(isinstance(w[6][1], (str, list)) for w in words)
words, _ = verse("galatians", 2, 20)
assert all(w[6][2] in (1, 2) for w in words) and "faith" in str(next(w[6][0] for w in words if w[0] == "πίστει"))
assert not any("might live" in str(w[6]) for w in words)
# Almeida was matched by computer and is shown only as a whole verse.
assert all(len(w[6]) == 3 for w in words)
# Romans 4:19: one strand says that Abraham did not consider his body. The added "not" is a change of meaning.
words, names = verse("romans", 4, 19)
added = [r for w in words for r in w[5] if r[0] == 2 and r[1] == "ου"]
assert len(added) == 1 and added[0][2:5] == ["not", "não", 6] and {"06", "010", "012", "020", "33"} <= names(added[0][5]) and not {"01", "03", "02", "04"} & names(added[0][5])
# Romans 6:9: "ουκ ετι" is "ουκετι" with a space, not another word.
words, _ = verse("romans", 6, 9)
assert not any(w[2] == 2 or any("ετι" == r[1] for r in w[5]) for w in words) and next(w for w in words if w[0] == "οὐκέτι")[2] == 0
assert [w for w, _ in t.respaced([("ουκ", True), ("ετι", True)], ["ουκετι"])] == ["ουκετι"]
assert [w for w, _ in t.respaced([("καθεισ", True)], ["κατα", "ισ"])] == ["καθ", "εισ"]
assert [w for w, _ in t.respaced([("ιδε", True), ("συ", True)], ["ι", "δε", "συ"])] == ["ιδε", "συ"]
assert [w for w, _ in t.respaced([("και", True), ("εν", True)], ["κε", "εν"])] == ["και", "εν"]
# Ephesians 2:5: without accents "by whose grace" looks like "not by grace". It is not a denial.
words, names = verse("ephesians", 2, 5)
whose = [r for w in words for r in w[5] if r[0] == 2 and r[1].startswith("ου")]
assert whose and all(r[2:5] == ["by whose", "por cuja", 5] for r in whose) and {"06", "010", "012"} <= set().union(*(names(r[5]) for r in whose))
# Ephesians 5:14: a note in the margin of a copy is not part of its text.
words, _ = verse("ephesians", 5, 14)
assert not any("ιερεμιου" in r[1] or "αποκρυφον" in r[1] for w in words for r in w[5]) and next(w for w in words if w[0] == "λέγει")[2] != 2
# Romans 12:5: "καθεις" is "καθ εις" without its space.
assert not any(w[2] == 2 for w in verse("romans", 12, 5)[0])
# Every remaining dispute was read with its labels, and the file of verdicts matches the pages.
seen = [line.split("\t") for line in (t.OUT / "label-check.tsv").read_text(encoding="utf8").splitlines()[1:]]
disputed = {k for k, v in status.items() if v == "disputed"}
assert disputed == {row[0] for row in seen if row[2] == "disputed"}
# Portuguese labels are written one by one, so every word on the most divided lists has one.
index = (t.ROOT / "public/words-index.js").read_text(encoding="utf8")
index = json.loads(index[index.index("=") + 1:index.rindex(";")])
assert all(row[8] and (row[6] or not row[4]) for letter in index["letters"].values() for row in letter["divided"])
assert not any(line != line.rstrip() for line in (t.OUT / "witnesses.tsv").read_text(encoding="utf8").splitlines())

# The checks that would expose a broken measuring tool.
planted = saved["planted changes found"]
assert all(found / of > 0.96 for found, of in planted.values())
assert all(differ / both < 0.011 for differ, both in saved["same copy transcribed twice"].values() if both > 1000)
low = saved["main"]
assert low["translation"][1] > low["most changed late copy"] > low["copy"][2]
print("PASS how texts changed ·", len(copies.order), "words ·", len(real), "copies")
