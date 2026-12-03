# -*- coding: utf-8 -*-
"""Extract plain FR text from dynamic CSV fields for proofreading."""
from __future__ import annotations

import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "dynamic_data"
OUT = DATA / "_plain_text"

TAG_RE = re.compile(r"<[^>]+>")
MD_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
ENTITY_RE = re.compile(r"&nbsp;|&#160;|&amp;|&lt;|&gt;|&quot;|\u00a0")

TEXT_FIELDS = {
    "HtmlContent",
    "Summary",
    "MetaDescription",
    "OtherRequirements",
    "OtherOptions",
    "LanguagesText",
    "NamesText",
    "TypicalSpeakers",
    "Focus",
    "Material",
    "Name",
}


def strip_markup(text: str) -> str:
    t = ENTITY_RE.sub(" ", text)
    t = MD_LINK_RE.sub(r"\1", t)
    t = TAG_RE.sub(" ", t)
    t = re.sub(r"[*_`#]+", " ", t)
    t = re.sub(r"\s+", " ", t)
    return t.strip()


def main() -> None:
    OUT.mkdir(exist_ok=True)
    index_lines: list[str] = []
    for csv_path in sorted(DATA.glob("*.csv")):
        if csv_path.name.startswith("_"):
            continue
        with open(csv_path, encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        parts: list[str] = []
        for r in rows:
            rid = r.get("Key") or r.get("Slug") or r.get("Id") or "?"
            for field, value in r.items():
                if field not in TEXT_FIELDS:
                    continue
                if not value or value.upper() == "NULL":
                    continue
                plain = strip_markup(value)
                if not plain:
                    continue
                header = f"<<<SOURCE {csv_path.name}:{rid}:{field}>>>"
                parts.append(header)
                parts.append(plain)
                parts.append("")
                index_lines.append(f"{csv_path.name}:{rid}:{field}\t{len(plain)}")
        out_file = OUT / f"{csv_path.stem}.txt"
        out_file.write_text("\n".join(parts), encoding="utf-8")
        print(f"{csv_path.name}: {len(parts)//3} chunks -> {out_file.name}")
    (OUT / "_index.tsv").write_text("\n".join(index_lines), encoding="utf-8")


if __name__ == "__main__":
    main()
