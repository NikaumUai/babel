"""Check the 88 places against the archived Bibles without using the code that built them.

The expected numbers were worked out by hand or come from a published concordance. The
readers below share nothing with scripts/underworld.py, so one mistake cannot hide in both.
"""
import json
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path

EDITIONS = Path("research/editions")
shipped = Path("public/underworld-data.js").read_text()
data = json.loads(shipped.split("window.underworld=", 1)[1].rstrip(";\n"))
places = {p["id"]: p for p in data["places"]}
ENGLISH = ["Wycliffe", "Geneva1599", "DRC", "KJV", "RV", "ASV", "WEB"]
PORTUGUESE = ["PorAlmeida1911", "PorBLivre", "PorNVA"]


def drawn(edition, word=None):
    """Count the words on the chart, for one ancient word or for all four."""
    return Counter(p["read"][edition][0] for p in places.values() if word in (None, p["word"]))


# What the page claims. 65 + 10 + 12 + 1, in 86 verses because two verses hold Sheol twice.
assert Counter(p["word"] for p in places.values()) == {"Sheol": 65, "Hades": 10, "Gehenna": 12, "Tartarus": 1}
assert len(places) == 88 and len({k.rstrip("ab") for k in places}) == 86
assert [k for k in places if k[-1] in "ab"] == ["ps.49.14a", "ps.49.14b", "hos.13.14a", "hos.13.14b"]
assert set(data["editions"]) == {"VulgClementine", *ENGLISH, *PORTUGUESE}
hell = {ed: drawn(ed)[w] for ed, w in [("Wycliffe", "helle"), *((ed, "hell") for ed in ENGLISH[1:])]}
assert hell == {"Wycliffe": 87, "Geneva1599": 42, "DRC": 85, "KJV": 54, "RV": 28, "ASV": 13, "WEB": 0}
assert [drawn(ed)["inferno"] for ed in PORTUGUESE] == [54, 13, 14]
assert drawn("PorBLivre") == {"mundo dos mortos": 72, "inferno": 13, "sepultura": 2, "sepulcro": 1}

# Blue Letter Bible, King James count for H7585 and G86, opened 30 December 2026.
# https://www.blueletterbible.org/lexicon/h7585/kjv/wlc/0-1/
assert drawn("KJV", "Sheol") == {"grave": 31, "hell": 31, "pit": 3}
assert drawn("KJV", "Hades") == {"hell": 10}

# Read in the printed verse, not in the table. A place with no equivalent stays empty.
def printed(key):
    return {ed: r[1][r[2]:r[3]] if r[2] is not None else None for ed, r in places[key]["read"].items()}

assert printed("matt.16.18") == {
    "VulgClementine": "inferi", "Wycliffe": "helle", "Geneva1599": "hell", "DRC": "hell", "KJV": "hell",
    "RV": "Hades", "ASV": "Hades", "WEB": "Hades", "PorAlmeida1911": "inferno",
    "PorBLivre": "mundo dos mortos", "PorNVA": "inferno"}
# "I will ransom them from the power of the grave ... O grave, I will be thy destruction".
# The Latin tradition has death in the first half of the verse and hell in the second.
first, second = places["hos.13.14a"]["read"], places["hos.13.14b"]["read"]
assert [first[ed][0] for ed in ("VulgClementine", "Wycliffe", "DRC")] == ["mors", "deeth", "death"]
assert [second[ed][0] for ed in ("VulgClementine", "Wycliffe", "DRC")] == ["infernus", "helle", "hell"]
assert first["KJV"][0] == second["KJV"][0] == "grave" and first["KJV"][2] < second["KJV"][2]
# Wycliffe has helle twice in 2 Peter 2:4. Only the second renders the place the angels are sent to.
wycliffe = places["2pet.2.4"]["read"]["Wycliffe"]
assert wycliffe[1][:wycliffe[2]].endswith("boondis of helle in to ")
missing = [(k, ed) for k, p in places.items() for ed, r in p["read"].items() if r[2] is None]
assert missing == [("hab.2.5", "PorNVA")]
gap = places["hab.2.5"]["read"]["PorNVA"]
assert gap[0] is None and gap[3] is None and gap[1].startswith("Assim como o vinho")

# The Latin tradition numbers some verses differently. The page prints its number.
assert {places[k]["read"]["DRC"][4] for k in ("ps.6.5", "ps.16.10", "ps.116.3", "mark.9.43", "luke.16.23")} == {
    "6:6", "15:10", "114:3", "9:42", "16:22"}
assert len(places["ps.16.10"]["read"]["KJV"]) == len(places["luke.16.23"]["read"]["Wycliffe"]) == 4
# The Hebrew counts the heading of a psalm as its first verse and starts Jonah 2 one verse earlier.
assert {k: p["source"][3] for k, p in places.items() if len(p["source"]) > 3} == {
    "ps.6.5": "6:6", "ps.9.17": "9:18", "ps.18.5": "18:6", "ps.30.3": "30:4", "ps.31.17": "31:18",
    "ps.49.14a": "49:15", "ps.49.14b": "49:15", "ps.49.15": "49:16", "ps.55.15": "55:16",
    "ps.88.3": "88:4", "ps.89.48": "89:49", "jonah.2.2": "2:3"}

for key, p in places.items():
    text, start, end = p["source"][:3]
    assert 0 <= start < end <= len(text), key
    hebrew = re.sub("[^\u05d0-\u05ea]", "", text[start:end])
    if p["word"] == "Sheol":
        assert re.fullmatch("[בכלמ]?שאו?לה?", hebrew), key
    else:
        assert re.match({"Hades": "ᾅδ", "Gehenna": "γ[έε]{2}νν", "Tartarus": "ταρταρ"}[p["word"]], text[start:end]), key
    for ed, r in p["read"].items():
        assert r[1] and r[1] == r[1].strip() and not set(r[1]) & set("<>|\\"), (key, ed)
        if r[2] is not None:
            assert (r[2] == 0 or not r[1][r[2] - 1].isalpha()) and (r[3] == len(r[1]) or not r[1][r[3]].isalpha()), (key, ed)

# Every place in each whole Bible, found without the list of 88. eBible's two files are read
# line by line here, notes removed. A place missing from the page would show up as a difference.
BOOKS = {v["usfm"]: k for k, v in json.loads(Path("data/book-keys.json").read_text()).items()}


def verses(edition):
    with zipfile.ZipFile(EDITIONS / (edition.lower() + ".zip")) as archive:
        for name in archive.namelist():
            code = re.search(r"-(\w{3})eng-", name)
            if not code or code[1] not in BOOKS or BOOKS[code[1]] in ("tob", "jdt", "1macc", "2macc", "wis", "sir", "bar"):
                continue
            chapter = verse = 0
            for line in archive.read(name).decode().splitlines():
                if mark := re.match(r"\\c (\d+)", line):
                    chapter, verse = int(mark[1]), 0
                if mark := re.match(r"\\v (\d+)", line):
                    verse = int(mark[1])
                yield f"{BOOKS[code[1]]}.{chapter}.{verse}", re.sub(r"\\f .*?\\f\*|\\x .*?\\x\*", "", line)


def found(edition, word):
    pattern = re.compile(rf"\b{word}\b", re.I)
    return Counter({k: n for k, n in Counter(
        k for k, line in verses(edition) for _ in pattern.findall(line)).items()})


def expected(edition, word):
    return Counter(k.rstrip("ab") for k, p in places.items() if p["read"][edition][0] == word)


for edition, word in [("RV", "hell"), ("RV", "Sheol"), ("RV", "Hades"), ("WEB", "hell"), ("WEB", "Sheol"), ("WEB", "Gehenna")]:
    assert found(edition, word) == expected(edition, word), (edition, word)
# The World English follows a Greek text with Hades in 1 Corinthians 15:55. The SBL text has death.
assert found("WEB", "Hades") == expected("WEB", "Hades") + Counter(["1cor.15.55"])
for edition, pattern in [("KJV", r"\bhell\b"), ("ASV", r"\bhell\b"), ("ASV", r"\bSheol\b"), ("ASV", r"\bHades\b"), ("Geneva1599", r"\b(?:hell|Hell|Hel)\b")]:
    word = re.sub(r"\\b|Geneva", "", pattern) if edition != "Geneva1599" else "hell"
    assert len(re.findall(pattern, (EDITIONS / (edition + ".json")).read_text(), re.I if edition == "KJV" else 0)) == drawn(edition)[word], (edition, pattern)

# The three passages the Translations view already had, aligned by hand before this page existed.
header, *rows = [line.split("\t") for line in Path("data/alignments.tsv").read_text().splitlines()]
for row in rows[:3]:
    record = dict(zip(header, row))
    shown = printed({"Mt5.22": "matt.5.22", "Ac2.27": "acts.2.27", "Ps16.10": "ps.16.10"}[record["id"]])
    assert all(shown[ed].lower() == record[ed].lower() for ed in shown), record["id"]

sys.path.insert(0, "scripts")
from underworld import build
assert shipped == build(), "Rebuild public/underworld-data.js with scripts/underworld.py"
print("88 places in 86 verses match", len(data["editions"]), "archived editions")
