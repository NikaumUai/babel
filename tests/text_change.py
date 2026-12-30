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

# The checks that would expose a broken measuring tool.
planted = saved["planted changes found"]
assert all(found / of > 0.96 for found, of in planted.values())
assert all(differ / both < 0.011 for differ, both in saved["same copy transcribed twice"].values() if both > 1000)
low = saved["main"]
assert low["translation"][1] > low["most changed late copy"] > low["copy"][2]
print("PASS how texts changed ·", len(copies.order), "words ·", len(real), "copies")
