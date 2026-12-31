"""Trace every provision of Brazil's 1988 Constitution, word by word, from the stored versions.

Works offline. Reads research/constitution/brazil-1988-versions.json.gz (see brazil_fetch.py) and writes
data/brazil-1988-provisions.tsv and data/brazil-1988-summary.json. Method and limits: docs/BRAZIL-1988.md
Run from the repository root: python3 scripts/brazil_provisions.py [--check]
"""
from collections import Counter, defaultdict
import csv
from datetime import date
from difflib import SequenceMatcher
import gzip
import io
import json
from pathlib import Path
import re
import sys

import numpy as np

ARCHIVE = Path("research/constitution/brazil-1988-versions.json.gz")
CHART = Path("public/assets/brazil-1988.svg")
TABLE = Path("data/brazil-1988-provisions.tsv")
SUMMARY = Path("data/brazil-1988-summary.json")
START = "1988-10-05"
END = "2026-12-29"  # date of the Senate file
GONE = re.compile(r"^\((Revogad[oa]|Suprimid[oa]|Reposicionad[oa])\)?\.?\)?$")
AMENDMENT = re.compile(r"^ECR? \d+$")
YEARS = list(range(1989, 2027))

# The Senate file misses one rewording. EC 136 moved the deadline for court-ordered debts. Checked against
# https://www2.camara.leg.br/legin/fed/emecon/2025/emendaconstitucional-136-9-setembro-2025-797947-publicacaooriginal-176394-pl.html
CORRECTIONS = [("body", "Art. 100.", "§ 5º", "2025-09-09", "EC 136", "apresentados até 2 de abril,", "apresentados até 1º de fevereiro,")]

# Fixed in the plan, before any result.
TYPES = [("general", 0, 0), ("federation", 1, 4), ("rights", 5, 17), ("federation", 18, 36), ("civil service", 37, 43),
         ("legislature and executive", 44, 91), ("justice", 92, 135), ("security", 136, 144), ("taxes", 145, 162),
         ("budget", 163, 169), ("economy", 170, 192), ("social policy", 193, 232), ("general", 233, 250)]


def words(text):
    """Lower-case words and numbers. Punctuation, case and the provision's own label do not count."""
    return [] if GONE.match(text.strip()) else re.findall(r"\w+", text.lower())


def article_number(p):
    """From the printed label. A few record ids name the amending article instead."""
    m = re.match(r"Art\. (\d+)", p["article_name"] or "")
    return int(m[1]) if m else 0


def kind_of(p):
    if p["part"] == "adct":
        return "transitional act"
    n = article_number(p)
    return next(name for name, low, high in TYPES if low <= n <= high)


def title_of(p):
    if p["part"] == "adct":
        return "ADCT"
    m = re.match(r"tit(\d+)", p["place"])
    return m[1] if m else "0"


def load():
    with gzip.open(ARCHIVE) as f:
        rows = json.load(f)["provisions"]
    for part, article, label, day, act, old, new in CORRECTIONS:
        p, = [p for p in rows if (p["part"], p["article_name"], p["versions"][-1][3]) == (part, article, label)]
        text = p["versions"][-1][4]
        if old in text:  # drop the entry once the Senate file is corrected
            p["versions"].append([day, ["Text_Change"], act, label, text.replace(old, new)])
    return join_moves(rows)


def join_moves(rows):
    """A provision moved without new wording has two records in the source. Make it one."""
    moved = {}
    for p in rows:
        if any("Suppression_By_Moviment" in v[1] for v in p["versions"]):
            moved[p["part"], p["id"].split(",")[0]] = p
    out = []
    for p in rows:
        if "Insertion_By_Moviment" in p["versions"][0][1]:
            old = moved.pop((p["part"], p["id"].split(",")[0]))
            kept = [v for v in old["versions"] if "Suppression_By_Moviment" not in v[1]]
            old.update(p, id=old["id"], versions=kept + p["versions"])
        else:
            out.append(p)
    assert not moved, moved.keys()
    return out


def align(old, births, new, act):
    """Words kept from the previous version keep their birth. The rest belong to this act."""
    out = [act] * len(new)
    for a, b, n in SequenceMatcher(None, old, new, autojunk=False).get_matching_blocks():
        out[b:b + n] = births[a:a + n]
    return out


def trace(p):
    """Return birth, events and the birth of each word in the Senate text."""
    first = p["versions"][0]
    original = first[1] == ["Original"]
    text = words(first[4])
    act = "1988" if original else first[2]
    r = dict(p, born=first[0], born_by=act, original=original, first_words=text, events=[], court=0)
    births = [act] * len(text)
    steps = [(first[0], births.count("1988"), len(text))]  # words from 1988 and all words, after each change
    for day, kinds, source, label, body in p["versions"][1:]:
        if not AMENDMENT.match(source):
            r["court"] += any("Court" in k for k in kinds)
            continue
        new = words(body)
        if new == text:
            continue
        births = align(text, births, new, source)
        last = r["events"][-1] if r["events"] else (first[0], None, act)
        kind = "reworded" if new and text else ("repealed" if text else "restored")
        if last[2] == source:  # correction published for the same act
            if r["events"]:
                r["events"][-1] = (last[0], kind, source)
        else:
            r["events"].append((day, kind, source))
        text = new
        steps.append((day, births.count("1988"), len(text)))
    r.update(now=text, births=births, steps=steps, type=kind_of(p), title=title_of(p))
    return r


def words_at(rows, day):
    """Words in the text by amendment date: those from 1988 and those added later."""
    old = total = 0
    for r in rows:
        step = next((x for x in reversed(r["steps"]) if x[0] <= day), None)
        if step:
            old, total = old + step[1], total + step[2]
    return [old, total - old]


def years(a, b):
    return (date.fromisoformat(b) - date.fromisoformat(a)).days / 365.25


# ---------- measures ----------

def shares(rows):
    old = [r for r in rows if r["original"]]
    w0 = sum(len(r["first_words"]) for r in old)
    kept = sum(b == "1988" for r in rows for b in r["births"])
    now = sum(len(r["now"]) for r in rows)
    intact = sum(not r["events"] for r in old)
    gone = sum(not r["now"] for r in old)
    return dict(provisions_1988=len(old), intact=intact, reworded=len(old) - intact - gone, repealed=gone,
                intact_share=round(intact / len(old), 4), added=len(rows) - len(old),
                added_in_force=sum(1 for r in rows if not r["original"] and r["now"]),
                in_force=sum(1 for r in rows if r["now"]), words_1988=w0, words_now=now, words_kept=kept,
                kept_share_of_1988=round(kept / w0, 4), share_of_today_from_1988=round(kept / now, 4) if now else None)


def exposure(rows, only_first, skip=(), first_year=1989):
    """Events and provision-years at risk by calendar year."""
    e, n = np.zeros(len(YEARS)), np.zeros(len(YEARS))
    for r in rows:
        events = [x for x in r["events"] if x[2] not in skip and x[1] != "restored"]
        # Half-open intervals keep December 31 and never count the day of a repeal.
        if only_first:
            repeal = next((day for day, kind, _ in r["events"] if kind == "repealed"), END)
            intervals = [(r["born"], events[0][0] if events else repeal)]
        else:
            intervals = [(day, next_step[0]) for (day, _, words), next_step in
                         zip(r["steps"], r["steps"][1:] + [(END, 0, 0)]) if words]
        for start, stop in intervals:
            for i, y in enumerate(YEARS):
                a, b = max(start, f"{y}-01-01"), min(stop, f"{y + 1}-01-01")
                if a < b:
                    n[i] += years(a, b)
        for x in (events[:1] if only_first else events):
            if int(x[0][:4]) >= first_year:
                e[int(x[0][:4]) - YEARS[0]] += 1
    return e, n


def trend(e, n, rng, block=4, draws=4000):
    """Rate in 2008–2026 over 1989–2007, resampling blocks of years inside each half."""
    half = len(YEARS) // 2
    A, B = np.arange(half), np.arange(half, 2 * half)
    log_rate = lambda idx: np.log(e[idx].sum(-1) / n[idx].sum(-1))
    def draw(idx):
        s = rng.integers(0, half - block + 1, size=(draws, half // block + 1))
        return idx[(s[..., None] + np.arange(block)).reshape(draws, -1)[:, :half]]
    with np.errstate(divide="ignore", invalid="ignore"):
        boot = log_rate(draw(B)) - log_rate(draw(A))
    boot = boot[np.isfinite(boot)]
    lo, hi = np.exp(np.percentile(boot, [2.5, 97.5]))
    return dict(rate_1989_2007=round(1000 * e[A].sum() / n[A].sum(), 2), rate_2008_2026=round(1000 * e[B].sum() / n[B].sum(), 2),
                ratio=round(float(np.exp(log_rate(B) - log_rate(A))), 2), low=round(float(lo), 2), high=round(float(hi), 2),
                detectable_ratio=round(float(np.exp(2.8 * np.std(boot))), 2))


def growth(rows, rng, draws=5000):
    """Exploratory, added after the results were seen: are new words bunched in recent years?

    Compares the fullest eight-year window with the same window after shuffling the years 1992–2026,
    so the choice of window is paid for. The rank correlation tests a steady rise.
    """
    size = np.array([sum(words_at(rows, f"{y}-12-31")) for y in range(1991, 2027)], float)
    step = np.diff(size)
    rank = lambda v: np.argsort(np.argsort(v)).astype(float)
    window = lambda v: np.convolve(v, np.ones(8), "valid").max()
    t, r = np.arange(len(step)), rank(step)
    slope = np.corrcoef(t, r)[0, 1]
    shuffled = [rng.permutation(len(step)) for _ in range(draws)]
    without = {}
    for drop in ((2026,), (2023, 2026)):  # does the bunching rest on one or two years?
        keep = np.delete(step, [y - 1992 for y in drop])
        hits = sum(window(rng.permutation(keep)) >= window(keep) for _ in range(draws))
        without[" and ".join(map(str, drop))] = round((1 + int(hits)) / (draws + 1), 4)
    return dict(net_words_1992_2018=int(step[:27].sum()), net_words_2019_2026=int(step[27:].sum()),
                share_of_growth_2019_2026=round(step[27:].sum() / step.sum(), 3), rank_correlation=round(float(slope), 2),
                p_rank=round((1 + sum(np.corrcoef(t, r[q])[0, 1] >= slope for q in shuffled)) / (draws + 1), 4),
                p_window_without=without,
                p_window=round((1 + sum(window(step[q]) >= window(step) for q in shuffled)) / (draws + 1), 4))


def by_article(rows):
    out = defaultdict(list)
    for r in rows:
        out[r["part"], article_number(r)].append(r)
    return out


def first_rate(rows):
    """First changes per 1,000 provision-years at risk, whole period."""
    e = t = 0
    for r in rows:
        ev = [x for x in r["events"] if x[1] != "restored"]
        e += bool(ev)
        t += years(r["born"], ev[0][0] if ev else END)
    return e, t


def group_rates(rows, key, rng, draws=2000):
    out = {}
    for g in sorted({r[key] for r in rows}):
        arts = [first_rate(a) for a in by_article([r for r in rows if r[key] == g]).values()]
        m = np.array(arts)
        s = rng.integers(0, len(m), size=(draws, len(m)))
        b = 1000 * m[s, 0].sum(1) / m[s, 1].sum(1)
        old = [r for r in rows if r[key] == g and r["original"]]
        out[g] = dict(provisions_1988=len(old), articles=len(m), intact_share=round(sum(not r["events"] for r in old) / len(old), 3),
                      **{k: round(float(v), 1) for k, v in zip(("rate", "low", "high"),
                         (1000 * m[:, 0].sum() / m[:, 1].sum(), *np.percentile(b, [2.5, 97.5])))})
    return out


def shuffled_types(rows, rng, draws=2000):
    """Shuffle type labels among whole articles. Compare the exposure-weighted spread of rates between types."""
    arts = [(a[0]["type"], *first_rate(a)) for a in by_article(rows).values()]
    names = sorted({a[0] for a in arts})
    label = np.array([names.index(a[0]) for a in arts])
    e, y = np.array([a[1] for a in arts], float), np.array([a[2] for a in arts])
    def spread(l):
        ge, gy = np.bincount(l, e, len(names)), np.bincount(l, y, len(names))
        return (gy * (ge / gy - e.sum() / y.sum()) ** 2).sum()
    hits = sum(spread(rng.permutation(label)) >= spread(label) for _ in range(draws))
    return round((int(hits) + 1) / (draws + 1), 4)


def survival(rows, clock=(5, 10, 15, 20, 25, 30, 35, 38)):
    """Kaplan–Meier share still in its first wording, by age."""
    data = []
    for r in rows:
        ev = [x for x in r["events"] if x[1] != "restored"]
        data.append((years(r["born"], ev[0][0] if ev else END), bool(ev)))
    data.sort()
    s, curve, left = 1.0, [], len(data)
    for t in sorted({t for t, e in data if e}):
        at_risk = sum(1 for x, _ in data if x >= t)
        s *= 1 - sum(1 for x, e in data if e and x == t) / at_risk
        curve.append((t, s))
    longest = max(t for t, _ in data)
    return {str(c): round(next((v for t, v in reversed(curve) if t <= c), 1.0), 3) for c in clock if c <= longest}


def later_against_original(rows, rng, draws=1000):
    """Rate of first change of later additions over original provisions in the same year and type (Mantel–Haenszel)."""
    arts = by_article(rows)
    keys = list(arts)
    per = []
    strata = {}
    for number, k in enumerate(keys):
        for r in arts[k]:
            ev = next((x for x in r["events"] if x[1] != "restored"), None)
            for y in YEARS:
                a, b = max(r["born"], f"{y}-01-01"), min(ev[0] if ev else END, f"{y + 1}-01-01")
                if a < b or (ev and int(ev[0][:4]) == y):
                    s = strata.setdefault((y, r["type"]), len(strata))
                    c = 0 if r["original"] else 2
                    per.append((number, s, c, bool(ev and int(ev[0][:4]) == y), max(years(a, b), 0) if a < b else 0))
    per = np.array(per, float)
    art, s, c = per[:, 0].astype(int), per[:, 1].astype(int), per[:, 2].astype(int)
    def ratio(w):
        size = 4 * len(strata)
        t = (np.bincount(4 * s + c, per[:, 3] * w[art], size) + np.bincount(4 * s + c + 1, per[:, 4] * w[art], size)).reshape(-1, 4)
        total = t[:, 1] + t[:, 3]
        ok = total > 0
        return (t[ok, 2] * t[ok, 1] / total[ok]).sum() / (t[ok, 0] * t[ok, 3] / total[ok]).sum()
    boot = [ratio(np.bincount(rng.integers(0, len(keys), len(keys)), minlength=len(keys))) for _ in range(draws)]
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return dict(ratio=round(float(ratio(np.ones(len(keys)))), 2), low=round(float(lo), 2), high=round(float(hi), 2))


def moved_text(rows, n=5):
    """Second method: share of today's words inside an n-word run found anywhere in the 1988 text of the same part."""
    runs = {tuple(r["first_words"][i:i + n]) for r in rows if r["original"] for i in range(len(r["first_words"]) - n + 1)}
    short = {tuple(r["first_words"]) for r in rows if r["original"]}
    hit = total = 0
    for r in rows:
        w = r["now"]
        mark = [False] * len(w)
        for i in range(len(w) - n + 1):
            if tuple(w[i:i + n]) in runs:
                mark[i:i + n] = [True] * n
        if len(w) < n and tuple(w) in short:
            mark = [True] * len(w)
        hit += sum(mark)
        total += len(w)
    return round(hit / total, 4)


def amendments_list():
    """Babel's own list, so topics and links stay in one place."""
    text = Path("public/amendments.js").read_text()
    data = json.loads(text[text.index("{"):text.rindex("}") + 1])
    return {row[1]: dict(date=row[0], topic=row[5], url=row[4]) for row in data["brazil"]}


def summary(rows):
    rng = np.random.default_rng(1988)
    body, adct = [r for r in rows if r["part"] == "body"], [r for r in rows if r["part"] == "adct"]
    old = [r for r in body if r["original"]]
    new = [r for r in body if not r["original"]]
    listed = amendments_list()
    out = dict(source_date=END, body=shares(body), adct=shares(adct))
    out["today_from_1988_by_five_word_runs"] = dict(body=moved_text(body), adct=moved_text(adct))
    touched = Counter(x[2] for r in body for x in r["events"])
    added = Counter(r["born_by"] for r in new)
    first = Counter(next(x[2] for x in r["events"]) for r in old if r["events"])
    largest = [a for a, _ in first.most_common(5)]
    out["largest_acts_by_first_changes"] = first.most_common(10)
    out["largest_acts_by_changes_and_additions"] = (touched + added).most_common(10)
    out["acts_touching_body"] = len(set(touched) | set(added))
    e, n = exposure(old, True)
    out["in_force_end_2018"] = sum(1 for r in body if (x := next((x for x in reversed(r["steps"]) if x[0] <= "2018-12-31"), None)) and x[2])
    e2, n2 = exposure(body, False)
    per_year = Counter(int(v["date"][:4]) for v in listed.values())
    a = np.array([per_year[y] for y in YEARS], float)
    born = Counter(int(r["born"][:4]) for r in new)
    d = np.array([born[y] for y in YEARS], float)
    out["by_year"] = [dict(year=y, amendments=int(a[i]), first_changes=int(e[i]), intact_provision_years=round(n[i], 1),
                           all_changes=int(e2[i]), in_force=round(n2[i], 1), added=int(d[i])) for i, y in enumerate(YEARS)]
    out["words_at_year_end"] = {str(y): dict(zip(("from_1988", "later"), words_at(body, f"{y}-12-31"))) for y in range(1988, 2027)}
    out["trend"] = dict(
        first_change=trend(e, n, rng), any_change=trend(e2, n2, rng), additions=trend(d, n2, rng),
        amendments_per_year=trend(a * 1000, np.ones(len(YEARS)) * 1e6, rng),
        first_change_without_largest=trend(*exposure(old, True, largest[:1]), rng),
        first_change_without_five_largest=trend(*exposure(old, True, largest), rng),
        first_change_blocks_of_two=trend(e, n, rng, block=2))
    out["growth_exploratory"] = growth(body, np.random.default_rng(1988))
    out["by_type"] = group_rates(old, "type", rng)
    out["by_title"] = group_rates(old, "title", rng)
    out["intact_share_by_type_without"] = {
        name: {t: round(float(np.mean([not r["events"] for r in old if r["type"] == t and not (r["events"] and r["events"][0][2] in acts)])), 3)
               for t in sorted({r["type"] for r in old})}
        for name, acts in (("EC 19", {"EC 19"}), ("EC 18, 19 and 20", {"EC 18", "EC 19", "EC 20"}))}
    out["shuffled_types_p"] = shuffled_types(old, rng)
    out["shuffled_types_p_without_civil_service"] = shuffled_types([r for r in old if r["type"] != "civil service"], np.random.default_rng(1988))
    out["survival_original"] = {"all": survival(old), **{t: survival([r for r in old if r["type"] == t]) for t in sorted({r["type"] for r in old})}}
    out["survival_added"] = survival(new)
    out["survival_adct"] = dict(original=survival([r for r in adct if r["original"]]), added=survival([r for r in adct if not r["original"]]))
    out["later_against_original"] = later_against_original(body, rng)
    arts = by_article(body)
    first_arts = {k: v for k, v in arts.items() if k[1] and any(r["original"] for r in v)}
    quiet = [k[1] for k, v in first_arts.items() if all(r["original"] and not r["events"] for r in v)]
    out["articles_1988"] = len(first_arts)
    out["articles_untouched"] = len(quiet)
    out["most_amended_articles"] = sorted(((k[1], len({x[2] for r in v for x in r["events"]} | {r["born_by"] for r in v if not r["original"]}))
                                           for k, v in arts.items()), key=lambda x: (-x[1], x[0]))[:12]
    out["most_amended_provisions"] = [(r["id"], len(r["events"])) for r in sorted(body, key=lambda r: -len(r["events"]))[:8]]
    ages = Counter()
    for r in body:
        ages.update(r["births"])
    when = {k: v["date"][:4] for k, v in listed.items()} | {"1988": "1988"}
    decade = Counter()
    for act, c in ages.items():
        y = int(when[act])
        decade["1988" if act == "1988" else f"{y // 10 * 10}s"] += c
    out["words_in_force_by_birth"] = dict(sorted(decade.items()))
    out["words_in_force_by_act"] = ages.most_common(11)
    return out


def table(rows):
    listed = amendments_list()
    buf = io.StringIO()
    w = csv.writer(buf, delimiter="\t", lineterminator="\n")
    w.writerow("part id label article title type kind born born_by status changes changed_by last_change words_1988 words_now words_from_1988 topics source".split())
    for r in rows:
        label = r["versions"][-1][3] or r["kind"]
        changes = " | ".join(f"{d} {act} {kind}" for d, kind, act in r["events"])
        acts = [r["born_by"]] + [x[2] for x in r["events"]]
        topics = "; ".join(dict.fromkeys(listed[a]["topic"] for a in acts if a in listed))
        urn = "constituicao" if r["part"] == "body" else "ato.disposicoes.constitucionais.transitorias"
        status = "repealed" if not r["now"] else "intact" if r["original"] and not r["events"] else "reworded" if r["original"] else "added"
        w.writerow([r["part"], r["id"], label, (r["article_name"] or "Preâmbulo").rstrip("."), r["title"], r["type"], r["kind"], r["born"], r["born_by"], status,
                    len(r["events"]), changes, r["events"][-1][0] if r["events"] else "",
                    len(r["first_words"]) if r["original"] else 0, len(r["now"]), sum(b == "1988" for b in r["births"]), topics,
                    f"https://normas.leg.br/?urn=urn:lex:br:federal:{urn}:1988-10-05;1988!{r['id']}"])
    return buf.getvalue()


def chart(d):
    """Two panels, large type, readable at phone width."""
    ink, muted, blue, rust = "#17202e", "#5b6574", "#244fbd", "#b64d1a"
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 1060" font-family="Inter, Arial, sans-serif" role="img" aria-labelledby="t s">',
         '<title id="t">The words of 1988 mostly stayed. A second text grew around them.</title>',
         f'<desc id="s">Of {d["body"]["words_1988"]:,} words in the 1988 body, {d["body"]["words_kept"]:,} remain in the Senate text. {d["body"]["words_now"] - d["body"]["words_kept"]:,} words were added later. Unchanged provisions range from 37% in civil service to 91% in rights.</desc>',
         '<rect width="600" height="1060" fill="#fff"/>']
    def text(x, y, t, size=20, fill=ink, extra=""):
        o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" {extra}>{t}</text>')
    bold, end = 'font-weight="700"', 'text-anchor="end"'
    text(20, 40, "The words of 1988 mostly stayed.", 27, ink, bold)
    text(20, 73, "A second text grew around them.", 27, ink, bold)
    text(20, 108, "Words in the Senate text by amendment year", 20, muted)
    series = [(int(y), v["from_1988"], v["later"]) for y, v in d["words_at_year_end"].items()]
    X, Y = lambda y: 62 + (y - 1988) / 38 * 500, lambda w: 480 - w / 70000 * 340
    for w in (0, 20000, 40000, 60000):
        o.append(f'<line x1="62" x2="562" y1="{Y(w):.1f}" y2="{Y(w):.1f}" stroke="#dfe3e9"/>')
        text(54, Y(w) + 7, f"{w // 1000}k" if w else "0", 19, muted, end)
    path = lambda top, low: "M" + " L".join(f"{X(y):.1f},{Y(v):.1f}" for y, v in top + low[::-1]) + "Z"
    base, total = [(y, a) for y, a, b in series], [(y, a + b) for y, a, b in series]
    o.append(f'<path d="{path(base, [(y, 0) for y, _ in base])}" fill="{blue}"/>')
    o.append(f'<path d="{path(total, base)}" fill="{rust}" stroke="#fff" stroke-width="2"/>')
    text(82, Y(16000), "Written in 1988", 22, "#fff", bold)
    text(82, Y(9500), f'{100 * d["body"]["kept_share_of_1988"]:.0f}% of the words remain', 20, "#fff")
    text(330, Y(58500), "Added later", 22, ink, bold + " " + end)
    text(330, Y(52000), f'{100 - 100 * d["body"]["share_of_today_from_1988"]:.0f}% of today’s text', 20, ink, end)
    for y in (1988, 2000, 2010, 2020):
        text(X(y), 508, y, 19, muted, 'text-anchor="middle"' if y > 1988 else "")
    text(562, 508, 2026, 19, muted, end)
    text(20, 568, "Civil service was rewritten, mostly in 1998.", 25, ink, bold)
    text(20, 600, "Share of 1988 provisions with no word changed", 20, muted)
    groups = sorted(((v["intact_share"], k) for k, v in d["by_type"].items()), reverse=True)
    for i, (share, name) in enumerate(groups):
        y = 622 + i * 36
        text(262, y + 21, name[0].upper() + name[1:], 20, ink, end)
        w = 270 * share
        o.append(f'<path d="M272,{y + 3} h{w - 4:.1f} a4,4 0 0 1 4,4 v16 a4,4 0 0 1 -4,4 h{4 - w:.1f} z" fill="{blue}"/>')
        text(272 + w + 8, y + 22, f"{100 * share:.0f}%", 20)
    text(20, 1040, "Body only, without the transitional act. Senate data to 29 December 2026.", 16, muted)
    return "\n".join(o + ["</svg>", ""])


def main():
    rows = [trace(p) for p in load()]
    found = json.loads(json.dumps(summary(rows)))
    outputs = {TABLE: table(rows), SUMMARY: json.dumps(found, ensure_ascii=False, indent=1) + "\n", CHART: chart(found)}
    for path, text in outputs.items():
        if "--check" in sys.argv:
            assert path.read_text() == text, f"{path} is stale"
        else:
            path.write_text(text)
    print("checked" if "--check" in sys.argv else "wrote", *outputs)


if __name__ == "__main__":
    main()
