"""Find every Sheol, Hades, Gehenna and Tartarus and the word each archived Bible prints there.

data/underworld.tsv holds the reading: one row per place and one printed word per edition, or a
dash where the edition leaves the word out. This script reads the complete editions, checks the
table against them and writes the verses to public/underworld-data.js. It stops if a place is
missing, if a printed word is not in its verse, or if the word stands in the verse more often
than the table explains.
"""
import csv
import json
import re
import unicodedata
import zipfile
from collections import Counter
from pathlib import Path

from almeida import extract_almeida

ROOT = Path(__file__).resolve().parents[1]
EDITIONS = ROOT / "research/editions"
KINDS = ["Sheol", "Hades", "Gehenna", "Tartarus"]
LATIN = ("VulgClementine", "Wycliffe", "DRC")
LEMMAS = {"αδης": "Hades", "γεεννα": "Gehenna", "ταρταροω": "Tartarus"}
# Spellings and inflections that count as one word, by edition. Any other form counts as printed.
FORMS = {
    "VulgClementine": {
        "infernus": "Infernus inferne inferni inferno infernum inferna inferi inferos",
        "gehenna": "gehennæ gehennam", "tartarus": "tartarum", "mors": "mortis"},
    "Wycliffe": {"helle": "Helle hellis"},
    "Geneva1599": {"hell": "Hell Hel", "graue": "graues"},
    "DRC": {"hell": "Hell"},
    "KJV": {"hell": "Hell"},
    "RV": {"hell": "Hell"},
    "PorAlmeida1911": {"inferno": "infernos"},
    "PorNVA": {"Sheol": "sheol"},
}


def plain(word):
    """Drop accents, breathings and points."""
    return "".join(c for c in unicodedata.normalize("NFD", word) if not unicodedata.combining(c))


def usfm(edition, keys):
    """Read a Bible from eBible.org without notes, headings or word tags."""
    verses = {}
    with zipfile.ZipFile(EDITIONS / (edition.lower() + ".zip")) as archive:
        for key, record in keys.items():
            name = next(n for n in archive.namelist() if n.endswith(f"-{record['usfm']}eng-{edition.lower()}.usfm"))
            for c, chapter in enumerate(re.split(r"\\c \d+\s", archive.read(name).decode())[1:], 1):
                for v, text in re.findall(r"\\v (\d+) (.*?)(?=\\v |\Z)", chapter, re.S):
                    text = re.sub(r"\\([fx]) .*?\\\1\*", "", text, flags=re.S)
                    text = re.sub(r"\\(?:s\d?|d|r|ms\d?) [^\n]*", "", text).replace(r"\+w", r"\w")
                    text = re.sub(r"\\w ([^|\\]+)\|.*?\\w\*", r"\1", text)
                    verses[key, c, int(v)] = " ".join(re.sub(r"\\\w+\*?", "", text).split())
    return verses


def corpus(editions, keys):
    """Every verse of every edition, by book, chapter and verse."""
    names = {record["name"]: key for key, record in keys.items()}
    names["Revelation of John"] = "rev"
    osis = {key[0] + key[1].upper() + key[2:] if key[0].isdigit() else key.capitalize(): key for key in keys}
    texts = {}
    for ed in editions:
        if ed in ("RV", "WEB"):
            texts[ed] = usfm(ed, keys)
        elif ed == "PorAlmeida1911":
            texts[ed] = extract_almeida(EDITIONS / "PorAlmeida1911.zip", osis)
        else:
            texts[ed] = {
                (names[b["name"]], c["chapter"], v["verse"]): " ".join(v["text"].split())
                for b in json.loads((EDITIONS / (ed + ".json")).read_text())["books"] if b["name"] in names
                for c in b["chapters"] for v in c["verses"]}
    return texts


def hebrew(verses):
    """Sheol by its vowel points. The verb "to ask" can share its consonants. The points of
    Isaiah 7:11 make it that verb, so it is not a place."""
    for (book, c, v), text in verses.items():
        for match in re.finditer(r"[^\s־׃]+", text):
            points = re.sub("[^\u05b0-\u05bc\u05c1\u05c2\u05c7\u05d0-\u05ea]", "", match[0])
            letters = re.sub("[^\u05d0-\u05ea]", "", points)
            if re.fullmatch("[ובכלמה]*שאו?לה?", letters) and re.search("ש[\u05b0\u05bc\u05c1]{2,3}א[ו\u05b9]*ל", points):
                yield (book, c, v), match.span(), text


def greek():
    """The three Greek words by the lemma MorphGNT gives them, in the archived books."""
    codes = {"Mt": "matt", "Mk": "mark", "Lk": "luke", "Jn": "john", "Ac": "acts", "Ro": "rom", "Ga": "gal", "Jas": "jas", "2Pe": "2pet", "Re": "rev"}
    for path in sorted(EDITIONS.glob("*-*.txt")):
        words = {}
        for line in path.read_text().splitlines():
            place, _, _, text, _, _, lemma = line.split()
            words.setdefault((int(place[2:4]), int(place[4:])), []).append((re.sub("[⸀⸂⸃]", "", text), LEMMAS.get(plain(lemma))))
        for (c, v), verse in words.items():
            for i, (word, kind) in enumerate(verse):
                if kind:
                    start = len(" ".join(w for w, _ in verse[:i])) + (i > 0)
                    form = word.rstrip(",.;·")
                    yield (codes[path.stem.split("-")[1]], c, v), (start, start + len(form)), " ".join(w for w, _ in verse), kind


# Hebrew psalms whose heading is counted as verse 1, among the psalms that name Sheol.
HEADED = {6, 9, 18, 30, 31, 49, 55, 88, 89}
# Hebrew places with the verb "to ask" that the points alone cannot tell from Sheol.
ASK = {("josh", 15, 18), ("judg", 1, 14), ("1sam", 12, 17), ("1sam", 12, 19), ("1sam", 23, 4), ("2kgs", 2, 10),
       ("jer", 15, 5), ("1chr", 10, 13), ("job", 31, 30), ("ezra", 8, 22)}


def english(place):
    """The verse number in English Bibles for a Hebrew place."""
    book, c, v = place
    return book, c, v - ((book == "ps" and c in HEADED) or (book == "jonah" and c == 2))


def locate(edition, place, source):
    """The verse number in one edition. The Latin tradition counts psalms and some verses differently."""
    book, c, v = place
    if edition not in LATIN:
        return place
    if book == "ps":
        return book, 114 if c == 116 else c if c < 10 else c - 1, source[2]
    if book == "jonah":
        return source
    if (book, c) == ("mark", 9) or (place == ("luke", 16, 23) and edition != "Wycliffe"):
        return book, c, v - 1
    return place


def find(text, form):
    return [m.span() for m in re.finditer(rf"(?<!\w){re.escape(form)}(?!\w)", text)]


def build():
    keys = {k: v for k, v in json.loads((ROOT / "data/book-keys.json").read_text()).items()
            if k not in ("tob", "jdt", "1macc", "2macc", "wis", "sir", "bar")}
    with (ROOT / "data/underworld.tsv").open(newline="") as stream:
        table = list(csv.DictReader(stream, delimiter="\t"))
    editions = [k for k in table[0] if k not in ("id", "word", "source")]
    texts = corpus(["WLC", *editions], keys)

    scan = list(hebrew(texts["WLC"]))
    assert {p for p, _, _ in scan} >= ASK
    sources = [(english(p), p, span, text, "Sheol") for p, span, text in scan if p not in ASK]
    sources += [(p, p, span, text, kind) for p, span, text, kind in greek()]
    order = list(keys)
    sources.sort(key=lambda s: (KINDS.index(s[4]), order.index(s[0][0]), s[0][1:], s[2]))
    repeats = Counter(s[0] for s in sources)
    label = {(ed, form): word for ed, words in FORMS.items() for word, forms in words.items() for form in forms.split()}

    assert len(sources) == len(table), "The table and the Hebrew and Greek texts name different places"
    places, seen, used, standing = [], Counter(), Counter(), {}
    for row, (place, source, span, text, kind) in zip(table, sources):
        seen[place] += 1
        key = ".".join(map(str, place)) + ("ab"[seen[place] - 1] if repeats[place] > 1 else "")
        assert (row["id"], row["word"], row["source"]) == (key, kind, text[slice(*span)]), (row["id"], key)
        read = {}
        for ed in editions:
            at = locate(ed, place, source)
            verse = texts[ed][at]
            assert verse, (key, ed)
            read[ed] = [None, verse, None, None]
            if row[ed] != "-":
                # "helle#2" is the second helle of the verse. Without a number the word must
                # stand there once for each place that uses it.
                form, _, nth = row[ed].partition("#")
                hits = find(verse, form)
                assert hits, f"{key} {ed}: {form!r} is not in {verse!r}"
                if not nth:
                    used[place, ed, form] += 1
                    nth = used[place, ed, form]
                    standing[place, ed, form] = len(hits)
                read[ed] = [label.get((ed, form), form), verse, *hits[int(nth) - 1]]
            if at != place:
                read[ed].append(f"{at[1]}:{at[2]}")
        number = [f"{source[1]}:{source[2]}"] if source != place else []
        places.append({"id": key, "word": kind, "source": [text, *span, *number], "read": read})
    unsettled = {k: n for k, n in standing.items() if n != used[k]}
    assert not unsettled, f"Say which one with #: {unsettled}"
    result = json.dumps({"editions": editions, "places": places}, ensure_ascii=False, separators=(",", ":"))
    return "// Generated by scripts/underworld.py. Each Bible text keeps its own terms, listed in docs/SOURCES.md.\nwindow.underworld=" + result + ";\n"


if __name__ == "__main__":
    (ROOT / "public/underworld-data.js").write_text(build())
