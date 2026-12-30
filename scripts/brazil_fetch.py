"""Download every dated version of Brazil's 1988 Constitution and write one compact archive.

The Senate publishes the versions at https://normas.leg.br/ under CC BY 4.0. Needs the network.
Run from the repository root: python3 scripts/brazil_fetch.py
"""
import gzip
import html
import json
from pathlib import Path
import re
import sys
from urllib.request import urlopen

API = "https://normas.leg.br/api/public/normas?urn=urn:lex:br:federal:{}:1988-10-05;1988&tipo_documento=maior-detalhe"
SOURCES = {"body": "constituicao", "adct": "ato.disposicoes.constitucionais.transitorias"}
OUT = Path("research/constitution/brazil-1988-versions.json.gz")
KINDS = {"caput": "caput", "paragrafo": "paragraph", "inciso": "item", "alinea": "letter", "preambulo": "preamble"}


def many(value):
    return [value] if isinstance(value, dict) else (value or [])


def plain(text):
    text = html.unescape(re.sub(r"<[^>]+>", "", text or ""))
    text = re.sub(r"\s+", " ", text).strip()
    return re.sub(r" ([,;:.])", r"\1", text)


def act(name):
    """'Emenda Constitucional nº 26 de 14/02/2000' -> 'EC 26'."""
    m = re.search(r"Emenda Constitucional de Revisão nº (\d+)", name)
    if m:
        return "ECR " + m[1]
    m = re.search(r"Emenda Constitucional nº (\d+)", name)
    return "EC " + m[1] if m else name


def versions(node):
    out = []
    for w in many(node.get("workExample")):
        kinds = [k.replace("_Version", "") for k in w["legislationType"].split(", ")]
        source = act((many(w.get("legislationConsolidates")) or [{"name": ""}])[0].get("name", ""))
        out.append([w["legislationDate"], kinds, source, w.get("name", ""), plain(w.get("text"))])
    return out


def walk(node, part, place, article, parent, rows):
    ident = node["legislationIdentifier"].split("!", 1)[-1]
    kind = node["legislationType"]["@id"].split(":")[-1]
    if kind in ("titulo", "capitulo", "secao", "subsecao"):
        place = ident
    if kind == "artigo":
        article = {"id": ident, "versions": versions(node)}
    if kind in KINDS and (kind != "preambulo" or part == "body"):
        rows.append(dict(part=part, id=ident, parent=parent, kind=KINDS[kind], place=place,
                         article=article and article["id"],
                         article_name=article and article["versions"][-1][3], versions=versions(node)))
        parent = ident
    for child in many(node.get("hasPart")):
        walk(child, part, place, article, parent, rows)


def main(cache=None):
    rows, meta = [], {}
    for part, urn in SOURCES.items():
        url = API.format(urn)
        if cache:
            raw = (Path(cache) / (part + ".json")).read_bytes()
        else:
            with urlopen(url, timeout=120) as r:
                raw = r.read()
        doc = json.loads(raw)
        meta[part] = dict(url=url, modified=doc["dateModified"], published=doc["sdDatePublished"], license=doc["license"])
        for node in many(doc["hasPart"]):
            walk(node, part, "", None, None, rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(dict(source=meta, columns=["date", "kinds", "act", "label", "text"], provisions=rows),
                      ensure_ascii=False, separators=(",", ":"))
    with open(OUT, "wb") as f, gzip.GzipFile("", "wb", 9, f, mtime=0) as z:
        z.write(text.encode())
    print(len(rows), "provisions,", OUT.stat().st_size, "bytes", meta)


if __name__ == "__main__":
    main(*sys.argv[1:])
