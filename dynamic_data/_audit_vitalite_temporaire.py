# -*- coding: utf-8 -*-
"""Find incorrect 'points de Vitalité temporaire(s)' formulations."""
from __future__ import annotations

import csv
import json
import re
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "dynamic_data"

# Flatten helpers for matching across markdown/HTML/NuxtLink
TAG_RE = re.compile(r"<[^>]+>")
MD_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
ENTITY_RE = re.compile(r"&nbsp;|&#160;|\u00a0")


def flatten(text: str) -> str:
    t = ENTITY_RE.sub(" ", text)
    t = MD_LINK_RE.sub(r"\1", t)
    t = TAG_RE.sub(" ", t)
    t = re.sub(r"\s+", " ", t)
    return t


def has_link(original: str, label_pat: str, href_pat: str | None = None) -> bool:
    """Check if label is linked (markdown or NuxtLink/a) optionally to href."""
    # markdown
    for m in MD_LINK_RE.finditer(original):
        label, href = m.group(1), m.group(2)
        if re.search(label_pat, label, re.I) and (href_pat is None or re.search(href_pat, href, re.I)):
            return True
    # NuxtLink
    for m in re.finditer(
        r"""<NuxtLink\b[^>]*\bto\s*=\s*[\"']([^\"']+)[\"'][^>]*>(.*?)</NuxtLink>""",
        original,
        re.I | re.S,
    ):
        href, inner = m.group(1), TAG_RE.sub("", m.group(2))
        if re.search(label_pat, inner, re.I) and (href_pat is None or re.search(href_pat, href, re.I)):
            return True
    # <a href>
    for m in re.finditer(
        r"""<a\b[^>]*\bhref\s*=\s*[\"']([^\"']+)[\"'][^>]*>(.*?)</a>""",
        original,
        re.I | re.S,
    ):
        href, inner = m.group(1), TAG_RE.sub("", m.group(2))
        if re.search(label_pat, inner, re.I) and (href_pat is None or re.search(href_pat, href, re.I)):
            return True
    return False


@dataclass
class Hit:
    source: str
    category: str
    snippet: str
    flat: str
    link_temporaire: bool
    link_vitalite: bool


# Categories:
# - bad_order: "points de Vitalité temporaire(s)" (wrong word order)
# - partial_good: "points temporaires de Vitalité" but missing ideal links
# - good: correct order + both links
# - related: other vitalité+temporaire phrasing worth reviewing

BAD_ORDER = re.compile(
    r"""points?\s+de\s+Vitalit[ée]\s+temporaires?""",
    re.I,
)
# also: "points de Vitalité" ... "temporaires" with only small gap (adjective after)
BAD_ORDER_LOOSE = re.compile(
    r"""points?\s+de\s+Vitalit[ée]\s+temporaires?\b""",
    re.I,
)
# "vitalité temporaire" without "points" 
VITALITE_TEMP = re.compile(
    r"""Vitalit[ée]\s+temporaires?\b""",
    re.I,
)
GOOD_ORDER = re.compile(
    r"""points?\s+temporaires?\s+de\s+Vitalit[ée]\b""",
    re.I,
)
# "points temporaires" near Vitalité (may have links interrupting)
GOOD_ORDER_LOOSE = re.compile(
    r"""points?\s+temporaires?\s+de\s+Vitalit[ée]""",
    re.I,
)

WINDOW = re.compile(
    r""".{0,120}(?:points?.{0,40})?(?:Vitalit[ée]|temporaires?).{0,60}(?:Vitalit[ée]|temporaires?).{0,80}""",
    re.I | re.S,
)


def classify(source: str, original: str) -> list[Hit]:
    flat_full = flatten(original)
    if not re.search(r"vitalit", flat_full, re.I) or not re.search(r"temporaire", flat_full, re.I):
        return []

    hits: list[Hit] = []
    seen: set[str] = set()

    def add(category: str, start: int, end: int):
        lo = max(0, start - 40)
        hi = min(len(flat_full), end + 60)
        flat_snip = flat_full[lo:hi].strip()
        key = f"{category}|{flat_snip}"
        if key in seen:
            return
        seen.add(key)
        # find corresponding region roughly in original for link checks
        # use a wider original window via keyword search
        link_tmp = has_link(original, r"temporaire", r"temporaire")
        link_vit = has_link(original, r"Vitalit", r"vitalite")
        # refine: check only near the match — extract original snippets containing both words nearby
        # For report accuracy, also check local original windows
        for m in re.finditer(
            r".{0,100}(?:temporaire|Vitalit[ée]).{0,80}(?:temporaire|Vitalit[ée]).{0,60}",
            original,
            re.I | re.S,
        ):
            chunk = m.group(0)
            if flatten(chunk).find(flat_full[start:end][:20] if end > start else "") >= 0 or True:
                # tighter: if this chunk's flatten contains our match text
                cf = flatten(chunk)
                matched = flat_full[start:end]
                if matched and matched in cf:
                    link_tmp = has_link(chunk, r"temporaire", r"temporaire")
                    link_vit = has_link(chunk, r"Vitalit", r"vitalite")
                    original_snip = re.sub(r"\s+", " ", chunk).strip()
                    hits.append(
                        Hit(
                            source=source,
                            category=category,
                            snippet=original_snip[:280],
                            flat=flat_snip,
                            link_temporaire=link_tmp,
                            link_vitalite=link_vit,
                        )
                    )
                    return
        hits.append(
            Hit(
                source=source,
                category=category,
                snippet=flat_snip[:280],
                flat=flat_snip,
                link_temporaire=link_tmp,
                link_vitalite=link_vit,
            )
        )

    for m in BAD_ORDER.finditer(flat_full):
        add("bad_order", m.start(), m.end())

    for m in GOOD_ORDER.finditer(flat_full):
        # determine link quality on local chunk
        add("good_order", m.start(), m.end())

    # Other phrasings: "vitalité temporaire" not already covered as points de/temporaires de
    for m in VITALITE_TEMP.finditer(flat_full):
        # skip if already part of bad_order match span
        span_ok = True
        for bm in BAD_ORDER.finditer(flat_full):
            if bm.start() <= m.start() <= bm.end():
                span_ok = False
                break
        if not span_ok:
            continue
        # skip "points temporaires de Vitalité" — doesn't match VITALITE_TEMP anyway
        # catch "de la vitalité temporaire", "ajoute de la vitalité temporaire", etc.
        ctx = flat_full[max(0, m.start() - 30) : m.end() + 10]
        if re.search(r"points?\s+de\s+Vitalit[ée]\s+temporaire", ctx, re.I):
            continue
        add("vitalite_temporaire", m.start(), m.end())

    return hits


def iter_sources():
    for folder in ("pages", "components"):
        base = ROOT / folder
        for p in base.rglob("*"):
            if p.suffix.lower() in {".vue", ".md"} and p.is_file():
                yield str(p.relative_to(ROOT)).replace("\\", "/"), p.read_text(encoding="utf-8")

    for p in sorted(DATA.glob("*.csv")):
        if p.name.startswith("_"):
            continue
        with open(p, encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        for r in rows:
            rid = r.get("Key") or r.get("Slug") or r.get("Id") or "?"
            for k, v in r.items():
                if not v or v.upper() == "NULL":
                    continue
                if not re.search(r"vitalit|temporaire", v, re.I):
                    continue
                yield f"dynamic_data/{p.name}:{rid}:{k}", v


def main():
    all_hits: list[Hit] = []
    for source, text in iter_sources():
        all_hits.extend(classify(source, text))

    # Post-process good_order into good / partial_good
    refined: list[Hit] = []
    for h in all_hits:
        if h.category == "good_order":
            if h.link_temporaire and h.link_vitalite:
                refined.append(
                    Hit(h.source, "ideal", h.snippet, h.flat, h.link_temporaire, h.link_vitalite)
                )
            else:
                refined.append(
                    Hit(h.source, "good_order_missing_links", h.snippet, h.flat, h.link_temporaire, h.link_vitalite)
                )
        else:
            refined.append(h)

    # dedupe by source+category+flat
    seen = set()
    unique: list[Hit] = []
    for h in refined:
        key = (h.source, h.category, h.flat)
        if key in seen:
            continue
        seen.add(key)
        unique.append(h)

    by_cat: dict[str, list[Hit]] = {}
    for h in unique:
        by_cat.setdefault(h.category, []).append(h)

    report = {
        "summary": {k: len(v) for k, v in sorted(by_cat.items())},
        "hits": [
            {
                "source": h.source,
                "category": h.category,
                "snippet": h.snippet,
                "flat": h.flat,
                "link_temporaire": h.link_temporaire,
                "link_vitalite": h.link_vitalite,
            }
            for h in unique
        ],
    }
    (DATA / "_audit_vitalite_temporaire.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(report["summary"], ensure_ascii=False, indent=2))
    print(f"total {len(unique)}")


if __name__ == "__main__":
    main()
