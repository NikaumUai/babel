"""Offline checks for the provision history of Brazil's 1988 Constitution. Run: python3 tests/brazil.py"""
import csv
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import brazil_crosscheck as cc
import brazil_provisions as bp

# Words: a kept word keeps its birth, a new one belongs to the act, punctuation and case are ignored.
assert bp.words("São direitos sociais: a Educação;") == bp.words("são direitos sociais a educação")
assert bp.words("(Revogado)") == [] == bp.words("(Reposicionado)")
assert bp.align(["a", "b", "c"], ["1988"] * 3, ["a", "x", "c"], "EC 1") == ["1988", "EC 1", "1988"]


def provision(*versions, part="body", article="Art. 6º"):
    return dict(part=part, id="art6_cpt", kind="caput", place="tit2_cap2", article="art6", article_name=article, versions=list(versions))


first = ["1988-10-05", ["Original"], "", "", "são direitos a educação e a saúde"]
r = bp.trace(provision(first, ["2000-02-14", ["Text_Change"], "EC 26", "", "São direitos a educação, a moradia e a saúde."],
                       ["2001-01-01", ["Court_Decision"], "", "", "outra coisa"], ["2002-01-01", ["Text_Change"], "EC 27", "", "são direitos a educação a moradia e a saúde"]))
assert r["events"] == [("2000-02-14", "reworded", "EC 26")]  # a court note and a comma are not changes
assert r["births"].count("1988") == 7 and r["births"].count("EC 26") == 2
r = bp.trace(provision(first, ["1999-01-01", ["Repeal"], "EC 24", "", "(Revogado)"]))
assert r["events"][0][1] == "repealed" and not r["births"] and r["steps"][-1] == ("1999-01-01", 0, 0)

# Exposure stops at repeal, resumes at restoration and includes leap days.
restored = bp.trace(provision(first, ["1999-01-01", ["Repeal"], "EC 24", "", "(Revogado)"],
                               ["2000-01-01", ["Text_Change"], "EC 26", "", "novo texto"]))
_, exposure = bp.exposure([restored], False)
assert exposure[bp.YEARS.index(1999)] == 0
assert exposure[bp.YEARS.index(2000)] == 366 / 365.25
assert bp.exposure([restored], True)[1][bp.YEARS.index(2000)] == 0

# Survival: one of two provisions changes after about ten years.
kept = bp.trace(provision(first))
changed = bp.trace(provision(first, ["1998-10-05", ["Text_Change"], "EC 1", "", "novo texto"]))
assert bp.survival([kept, changed], (5, 20)) == {"5": 1.0, "20": 0.5}

# The Chamber's notes: a note speaks for the part its first word names.
assert cc.expected(["(Parágrafo acrescido pela Emenda Constitucional nº 3, de 1993, e revogado pela Emenda Constitucional nº 45, de 2004)"], []) == ("EC 3", ["EC 45"])
assert cc.expected(["(Vide Emenda Constitucional nº 132, de 2023)"], [["(Artigo acrescido pela Emenda Constitucional nº 37, de 2002)"]]) == ("EC 37", [])
assert cc.expected(["(Alínea com redação dada pela Emenda Constitucional de Revisão nº 3, de 1994)"], []) == (None, ["ECR 3"])
assert cc.label("§ 4º-A. Poderão ser")[:2] == ("par", "4-A") and cc.label("XXIX - ação")[:2] == ("inc", "XXIX")

# The shipped table.
rows = list(csv.DictReader(Path("data/brazil-1988-provisions.tsv").open(encoding="utf-8"), delimiter="\t"))
listed = bp.amendments_list()
assert len({(x["part"], x["id"]) for x in rows}) == len(rows)
for x in rows:
    assert int(x["words_from_1988"]) <= min(int(x["words_1988"]), int(x["words_now"])), x["id"]
    assert x["born_by"] == "1988" or x["born_by"] in listed, x["born_by"]
    assert (x["status"] == "intact") == (x["born_by"] == "1988" and x["changes"] == "0")
housing = next(x for x in rows if (x["part"], x["id"]) == ("body", "art6_cpt"))
assert "2000-02-14 EC 26 reworded" in housing["changed_by"]
summary = json.loads(bp.SUMMARY.read_text())
assert sum(r["amendments"] for r in summary["by_year"]) == len(listed) == 149
assert summary["acts_touching_body"] == 117
body = [x for x in rows if x["part"] == "body"]
assert sum(int(x["words_now"]) for x in body) == summary["body"]["words_now"]
assert sum(x["status"] == "intact" for x in body) == summary["body"]["intact"]

check = json.loads(Path("data/brazil-1988-crosscheck.json").read_text())
assert check["amendment_notes"]["amended_agree"] / check["amendment_notes"]["amended_provisions"] > 0.95
assert check["original_text"]["words_that_differ"] / check["original_text"]["words"] < 0.001

subprocess.run([sys.executable, "scripts/brazil_provisions.py", "--check"], check=True)
print("Brazil provision checks passed")
