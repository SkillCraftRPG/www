# -*- coding: utf-8 -*-
"""Audit broken links, power levels, and spell effect names."""
from __future__ import annotations

import csv
import json
import os
import re
import unicodedata
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "dynamic_data"
PAGES = ROOT / "pages"
COMPONENTS = ROOT / "components"
CONTENT_GLOBS = ["pages", "components"]

# Static route segments that are reserved under /regles/magie/pouvoirs (not spell slugs)
POWER_STATIC = {"", "acquisition", "canalisation", "energie", "index", "niveau"}

DISPLAY_LEVEL = lambda level, tier: level + tier + (1 if tier < 3 else 2)


def unaccent(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def norm_name(s: str) -> str:
    s = unaccent(s).casefold().strip()
    s = s.replace("\u2019", "'").replace("\u2018", "'").replace("`", "'")
    s = re.sub(r"\s+", " ", s)
    return s


def nullish(v: str | None) -> str | None:
    if v is None:
        return None
    v = v.strip()
    if not v or v.upper() == "NULL":
        return None
    return v


def read_csv(name: str) -> list[dict[str, str]]:
    with open(DATA / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


@dataclass
class SpellInfo:
    id: str
    slug: str
    name: str
    tier: int
    display_levels: set[int] = field(default_factory=set)
    effect_names: set[str] = field(default_factory=set)  # explicit Name values
    effect_names_norm: set[str] = field(default_factory=set)
    has_unnamed_effect: bool = False  # Name NULL → displayed as spell name
    effects_by_display_level: dict[int, set[str]] = field(default_factory=lambda: defaultdict(set))

    def accepts_effect_name(self, name: str) -> bool:
        n = norm_name(name)
        if n in self.effect_names_norm:
            return True
        # Unnamed abilities are shown under the spell's own name
        if self.has_unnamed_effect and n == norm_name(self.name):
            return True
        return False


def build_spells() -> dict[str, SpellInfo]:
    spells: dict[str, SpellInfo] = {}
    by_id: dict[str, SpellInfo] = {}
    for r in read_csv("spells.csv"):
        info = SpellInfo(
            id=r["Id"],
            slug=r["Slug"],
            name=r["Name"],
            tier=int(r["Tier"]),
        )
        spells[info.slug] = info
        by_id[info.id] = info

    for r in read_csv("spell_effects.csv"):
        spell = by_id.get(r["SpellUid"])
        if not spell:
            continue
        level = int(r["Level"])
        display = DISPLAY_LEVEL(level, spell.tier)
        spell.display_levels.add(display)
        name = nullish(r.get("Name"))
        # Focus / Matériel are component variants, not effect names for references
        if name and name not in {"Focus", "Matériel"}:
            spell.effect_names.add(name)
            spell.effect_names_norm.add(norm_name(name))
            spell.effects_by_display_level[display].add(name)
        else:
            spell.has_unnamed_effect = True
            spell.effects_by_display_level[display].add(spell.name)
    return spells


def build_valid_urls(spells: dict[str, SpellInfo]) -> set[str]:
    urls: set[str] = set()

    # Static pages
    for path in PAGES.rglob("*.vue"):
        rel = path.relative_to(PAGES).as_posix()
        if "[" in rel:
            continue
        route = "/" + rel[:-4]  # strip .vue
        if route.endswith("/index"):
            route = route[: -len("/index")] or "/"
        if route == "/index":
            route = "/"
        urls.add(route)
        # trailing-slash variants not used

    # Dynamic slug maps
    def add_slugs(csv_name: str, prefix: str):
        for r in read_csv(csv_name):
            slug = r.get("Slug")
            if slug:
                urls.add(f"{prefix}/{slug}")

    add_slugs("attributes.csv", "/regles/attributs")
    add_slugs("castes.csv", "/regles/castes")
    add_slugs("skills.csv", "/regles/competences")
    add_slugs("customizations.csv", "/regles/dons-handicaps")
    add_slugs("educations.csv", "/regles/educations")
    add_slugs("languages.csv", "/regles/langues")
    add_slugs("scripts.csv", "/regles/langues/scripts")
    add_slugs("specializations.csv", "/regles/specialisations")
    add_slugs("statistics.csv", "/regles/statistiques")
    add_slugs("talents.csv", "/regles/talents")

    for slug in spells:
        urls.add(f"/regles/magie/pouvoirs/{slug}")

    # Species / ethnicities
    lineages = read_csv("lineages.csv")
    by_id = {r["Id"]: r for r in lineages}
    for r in lineages:
        parent_uid = nullish(r.get("ParentUid"))
        if parent_uid and parent_uid in by_id:
            parent = by_id[parent_uid]
            urls.add(f"/regles/especes/{parent['Slug']}/{r['Slug']}")
        else:
            urls.add(f"/regles/especes/{r['Slug']}")

    # Also allow index-like parents already from pages
    return urls


@dataclass
class LinkHit:
    source: str
    href: str
    kind: str  # nuxt|href|markdown
    label: str
    context: str
    start: int
    end: int


# Link extractors (prefer forms that capture the label)
NUXT_RE = re.compile(
    r"""<NuxtLink\b[^>]*\bto\s*=\s*(?:\"([^\"]+)\"|'([^']+)')[^>]*>(.*?)</NuxtLink>""",
    re.I | re.S,
)
A_HREF_RE = re.compile(
    r"""<a\b[^>]*\bhref\s*=\s*(?:\"([^\"]+)\"|'([^']+)')[^>]*>(.*?)</a>""",
    re.I | re.S,
)
MD_LINK_RE = re.compile(r"""\[([^\]]+)\]\(([^)]+)\)""")


def strip_tags(s: str) -> str:
    return re.sub(r"<[^>]+>", "", s)


def normalize_href(href: str) -> str | None:
    href = href.strip()
    if not href:
        return None
    # ignore external / special
    if re.match(r"^[a-z][a-z0-9+.-]*:", href, re.I):
        return None
    if href.startswith("//"):
        return None
    if href.startswith("#"):
        return None  # same-page anchors
    # strip hash/query
    href = href.split("#", 1)[0].split("?", 1)[0]
    if not href.startswith("/"):
        # relative — skip unresolved relatives for now (rare)
        return None
    # collapse trailing slash except root
    if len(href) > 1 and href.endswith("/"):
        href = href.rstrip("/")
    return href


def extract_links(text: str, source: str) -> list[LinkHit]:
    hits: list[LinkHit] = []
    seen_spans: set[tuple[int, int, str]] = set()

    def add(href_raw: str, kind: str, start: int, end: int, label: str = ""):
        href = normalize_href(href_raw)
        if href is None:
            return
        key = (start, end, href)
        if key in seen_spans:
            return
        seen_spans.add(key)
        lo = max(0, start - 120)
        hi = min(len(text), end + 160)
        ctx = re.sub(r"\s+", " ", text[lo:hi])
        hits.append(
            LinkHit(
                source=source,
                href=href,
                kind=kind,
                label=strip_tags(label),
                context=ctx,
                start=start,
                end=end,
            )
        )

    for m in NUXT_RE.finditer(text):
        href = m.group(1) or m.group(2) or ""
        if href.startswith("{") or href.startswith("`"):
            continue
        add(href, "nuxt", m.start(), m.end(), m.group(3) or "")

    for m in A_HREF_RE.finditer(text):
        href = m.group(1) or m.group(2) or ""
        add(href, "href", m.start(), m.end(), m.group(3) or "")

    for m in MD_LINK_RE.finditer(text):
        add(m.group(2), "markdown", m.start(), m.end(), m.group(1))

    return hits


LEVELS_LIST_RE = re.compile(r"""niveaux?\s+((?:\d+\s*(?:(?:,|;|/|ou|et|&|&amp;)\s*)*)*\d+)""", re.I)
NIVEAU_ONLY_PAREN_RE = re.compile(r"""^niveaux?\b""", re.I)


def extract_levels_near(context: str) -> list[int]:
    levels: list[int] = []
    for m in LEVELS_LIST_RE.finditer(context):
        for num in re.findall(r"\d+", m.group(1)):
            levels.append(int(num))
    return levels


def levels_for_power_link(text: str, hit: LinkHit) -> list[int]:
    """Associate niveau mentions with this specific power link, not every link in the paragraph."""
    levels: list[int] = []
    levels.extend(extract_levels_near(hit.label))

    # Window tightly around this link
    lo = max(0, hit.start - 80)
    hi = min(len(text), hit.end + 40)
    window = text[lo:hi]
    flat = re.sub(r"\s+", " ", window)

    # Patterns: "niveau(x) N ... [du] pouvoir <link>" or "<link> (niveau N)"
    # Only keep niveau mentions whose nearest power-ish anchor is this hit.
    for m in LEVELS_LIST_RE.finditer(flat):
        lvl_pos = m.start()
        # absolute positions roughly
        abs_pos = lo + lvl_pos
        # distance to this link
        dist = abs(hit.start - abs_pos)
        # If another /regles/magie/pouvoirs/ link (not /niveau) sits between the level and this hit, skip
        segment_start = min(abs_pos, hit.start)
        segment_end = max(abs_pos + len(m.group(0)), hit.end)
        segment = text[segment_start:segment_end]
        other = re.findall(r"/regles/magie/pouvoirs/([a-z0-9\-]+)", segment, re.I)
        other = [s for s in other if s not in POWER_STATIC]
        # slug of this hit
        this_slug = None
        mm = re.match(r"^/regles/magie/pouvoirs/([^/]+)$", hit.href)
        if mm:
            this_slug = mm.group(1)
        foreign = [s for s in other if s != this_slug]
        if foreign and dist > 0:
            # if foreign power slug appears closer to the niveau than this link, skip
            # simplistic: if foreign present and this link is after a different power mention near niveau
            continue_skip = False
            # find positions of foreign vs this in segment
            for fs in foreign:
                for fm in re.finditer(rf"/regles/magie/pouvoirs/{re.escape(fs)}", segment, re.I):
                    f_abs = segment_start + fm.start()
                    if abs(f_abs - abs_pos) < dist:
                        continue_skip = True
                        break
                if continue_skip:
                    break
            if continue_skip:
                continue
        for num in re.findall(r"\d+", m.group(1)):
            levels.append(int(num))

    return sorted(set(levels))


def clean_effect_name(name: str) -> str:
    name = strip_tags(name).strip()
    # unwrap markdown emphasis _name_ or *name*
    name = re.sub(r"^[_*]+|[_*]+$", "", name).strip()
    name = name.replace("\u2019", "'").replace("\u2018", "'")
    return name.strip()


def is_niveau_mention(text: str) -> bool:
    return bool(NIVEAU_ONLY_PAREN_RE.match(text.strip()))


def extract_marked_effect_names(after_link: str, link_label: str = "") -> list[tuple[str, str]]:
    """Return (name, style) where style is paren|italic|paren-italic|link-label."""
    found: list[tuple[str, str]] = []

    # Effect / level inside markdown/HTML link label: "Restauration (niveau 2)" or "Bénédiction (_Malédiction_)"
    label = strip_tags(link_label)
    m_label = re.search(
        r"""\(\s*(?:<i>|<em>|_|\*)?\s*([^)]+?)\s*(?:</i>|</em>|_|\*)?\s*\)\s*$""",
        label,
        re.I,
    )
    if m_label:
        inner = clean_effect_name(m_label.group(1))
        if inner and not is_niveau_mention(inner):
            style = "paren-italic" if re.search(r"<i>|<em>|^[_*].*[_*]$", m_label.group(1), re.I) else "paren"
            # markdown _x_ inside paren
            if re.search(r"^_.*_$|^\*.*\*$", m_label.group(1).strip()):
                style = "paren-italic"
            found.append((inner, style))

    suffix = after_link.lstrip()
    head = re.sub(r"\s+", " ", suffix)[:120]

    m = re.match(
        r"""^\(\s*(?:<i>|<em>)?\s*([^)]+?)\s*(?:</i>|</em>)?\s*\)""",
        head,
        re.I,
    )
    if m:
        raw = m.group(1)
        name = clean_effect_name(raw)
        if name and not is_niveau_mention(name):
            style = "paren-italic" if re.search(r"<i>|<em>|^_.*_$|^\*.*\*$", raw, re.I) else "paren"
            if re.search(r"^_.*_$|^\*.*\*$", raw.strip()):
                style = "paren-italic"
            found.append((name, style))
        return found

    m = re.match(r"""^(?:<i>|<em>)\s*([^<]+?)\s*(?:</i>|</em>)""", head, re.I)
    if m:
        found.append((clean_effect_name(m.group(1)), "italic"))
        return found

    # markdown italic immediately after link: (_Name_) or _Name_
    m = re.match(r"""^\(\s*(_([^_]+)_|\*([^*]+)\*)\s*\)""", head)
    if m:
        found.append((clean_effect_name(m.group(2) or m.group(3) or ""), "paren-italic"))
        return found
    m = re.match(r"""^(_([^_]+)_|\*([^*]+)\*)""", head)
    if m:
        found.append((clean_effect_name(m.group(2) or m.group(3) or ""), "italic"))
        return found

    m = re.match(r"""^\(\s*([^)]+?)\s*\)""", head)
    if m:
        name = clean_effect_name(m.group(1))
        if name and not is_niveau_mention(name):
            found.append((name, "paren"))
        return found

    return found


def link_label_effect(spell: SpellInfo, link_label: str) -> str | None:
    """If the visible link text is exactly an effect name (not the power name), return it."""
    label = clean_effect_name(link_label)
    # strip trailing (niveau …) or (effect) for base comparison
    base = re.sub(r"\s*\([^)]*\)\s*$", "", label).strip()
    if not base:
        return None
    n = norm_name(base)
    if n == norm_name(spell.name):
        return None
    for name in spell.effect_names:
        if norm_name(name) == n:
            return name
    return None


def find_unmarked_effect_mentions(context: str, spell: SpellInfo, link_label: str) -> list[str]:
    """Effect names used as link text, or appearing unmarked near the power link."""
    if not spell.effect_names:
        return []

    unmarked: list[str] = []
    as_label = link_label_effect(spell, link_label)
    if as_label:
        unmarked.append(as_label)

    # Mask properly marked regions and the link label itself
    masked = context
    masked = re.sub(r"\([^)]*\)", " ", masked)
    masked = re.sub(r"<i>[^<]*</i>", " ", masked, flags=re.I)
    masked = re.sub(r"<em>[^<]*</em>", " ", masked, flags=re.I)
    masked = re.sub(r"(?<!\*)\*[^*]+\*(?!\*)", " ", masked)
    masked = re.sub(r"(?<!_)_([^_]+)_(?!_)", " ", masked)
    masked = strip_tags(masked)
    # remove the plain link label to avoid double-counting
    label_plain = clean_effect_name(re.sub(r"\s*\([^)]*\)\s*$", "", strip_tags(link_label)))
    if label_plain:
        masked = re.sub(re.escape(label_plain), " ", masked, flags=re.I)

    for name in sorted(spell.effect_names, key=len, reverse=True):
        if norm_name(name) == norm_name(spell.name):
            continue
        if as_label and norm_name(name) == norm_name(as_label):
            continue
        pattern = re.compile(rf"(?<!\w){re.escape(name)}(?!\w)", re.I)
        if pattern.search(masked):
            unmarked.append(name)
    return unmarked


def iter_content_files() -> list[Path]:
    files: list[Path] = []
    for folder in CONTENT_GLOBS:
        base = ROOT / folder
        for p in base.rglob("*"):
            if p.suffix.lower() in {".vue", ".md", ".ts", ".js"} and p.is_file():
                # skip generated / duplicates from path weirdness
                files.append(p)
    return files


def source_label(path: Path) -> str:
    try:
        return path.relative_to(ROOT).as_posix()
    except ValueError:
        return str(path)


def main() -> None:
    spells = build_spells()
    valid = build_valid_urls(spells)

    broken: list[dict] = []
    bad_levels: list[dict] = []
    bad_effects: list[dict] = []  # referenced marked name doesn't exist
    unmarked_effects: list[dict] = []

    # --- Static content ---
    for path in iter_content_files():
        text = path.read_text(encoding="utf-8")
        src = source_label(path)
        for hit in extract_links(text, src):
            if hit.href not in valid:
                # allow /quetes/[slug] unknowns if no quest csv — flag as broken
                broken.append(
                    {
                        "source": src,
                        "href": hit.href,
                        "kind": hit.kind,
                        "context": hit.context[:220],
                    }
                )

            # Power-specific checks
            m = re.match(r"^/regles/magie/pouvoirs/([^/]+)$", hit.href)
            if not m:
                continue
            slug = m.group(1)
            if slug in POWER_STATIC:
                continue
            spell = spells.get(slug)
            if not spell:
                continue  # already broken

            after = text[hit.end : hit.end + 120]
            para_lo = text.rfind("\n", 0, hit.start)
            para_hi = text.find("\n", hit.end)
            if para_hi < 0:
                para_hi = len(text)
            para = re.sub(r"\s+", " ", text[max(0, para_lo) : para_hi])
            levels = levels_for_power_link(text, hit)

            for lvl in levels:
                if lvl not in spell.display_levels:
                    bad_levels.append(
                        {
                            "source": src,
                            "spell": spell.slug,
                            "spellName": spell.name,
                            "mentionedLevel": lvl,
                            "existingLevels": sorted(spell.display_levels),
                            "context": para[:260],
                        }
                    )

            marked = extract_marked_effect_names(re.sub(r"\s+", " ", after), hit.label)
            for name, style in marked:
                clean = name.strip()
                if not clean:
                    continue
                if not spell.accepts_effect_name(clean):
                    existing = sorted(spell.effect_names)
                    if spell.has_unnamed_effect:
                        existing = [spell.name, *existing]
                    bad_effects.append(
                        {
                            "source": src,
                            "spell": spell.slug,
                            "spellName": spell.name,
                            "mentionedEffect": clean,
                            "style": style,
                            "existingEffects": existing,
                            "context": re.sub(r"\s+", " ", (text[hit.start : hit.end] + after)[:220]),
                        }
                    )

            for name in find_unmarked_effect_mentions(para, spell, hit.label):
                unmarked_effects.append(
                    {
                        "source": src,
                        "spell": spell.slug,
                        "spellName": spell.name,
                        "effectName": name,
                        "context": para[:260],
                    }
                )

    # --- Dynamic CSV content ---
    csv_fields_priority = [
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
    ]
    for csv_name in sorted(p.name for p in DATA.glob("*.csv")):
        rows = read_csv(csv_name)
        for r in rows:
            row_id = r.get("Key") or r.get("Slug") or r.get("Id") or "?"
            for field_name, value in r.items():
                if not value or value.upper() == "NULL":
                    continue
                if "http" not in value and "](" not in value and "href" not in value.lower() and "/regles/" not in value:
                    # still might have markdown links with /regles
                    if "[" not in value:
                        continue
                src = f"dynamic_data/{csv_name}:{row_id}:{field_name}"
                for hit in extract_links(value, src):
                    if hit.href not in valid:
                        broken.append(
                            {
                                "source": src,
                                "href": hit.href,
                                "kind": hit.kind,
                                "context": hit.context[:220],
                            }
                        )

                    m = re.match(r"^/regles/magie/pouvoirs/([^/]+)$", hit.href)
                    if not m:
                        continue
                    slug = m.group(1)
                    if slug in POWER_STATIC:
                        continue
                    spell = spells.get(slug)
                    if not spell:
                        continue

                    after = value[hit.end : hit.end + 120]
                    para = value[max(0, hit.start - 150) : min(len(value), hit.end + 180)]
                    para = re.sub(r"\s+", " ", para)
                    levels = levels_for_power_link(value, hit)
                    for lvl in levels:
                        if lvl not in spell.display_levels:
                            bad_levels.append(
                                {
                                    "source": src,
                                    "spell": spell.slug,
                                    "spellName": spell.name,
                                    "mentionedLevel": lvl,
                                    "existingLevels": sorted(spell.display_levels),
                                    "context": para[:260],
                                }
                            )

                    marked = extract_marked_effect_names(re.sub(r"\s+", " ", after), hit.label)
                    for name, style in marked:
                        clean = name.strip()
                        if clean and not spell.accepts_effect_name(clean):
                            existing = sorted(spell.effect_names)
                            if spell.has_unnamed_effect:
                                existing = [spell.name, *existing]
                            bad_effects.append(
                                {
                                    "source": src,
                                    "spell": spell.slug,
                                    "spellName": spell.name,
                                    "mentionedEffect": clean,
                                    "style": style,
                                    "existingEffects": existing,
                                    "context": re.sub(r"\s+", " ", (value[hit.start : hit.end] + after)[:220]),
                                }
                            )

                    for name in find_unmarked_effect_mentions(para, spell, hit.label):
                        unmarked_effects.append(
                            {
                                "source": src,
                                "spell": spell.slug,
                                "spellName": spell.name,
                                "effectName": name,
                                "context": para[:260],
                            }
                        )

    # Deduplicate
    def dedupe(items: list[dict], keys: list[str]) -> list[dict]:
        seen = set()
        out = []
        for it in items:
            k = tuple(json.dumps(it.get(x), ensure_ascii=False) for x in keys)
            if k in seen:
                continue
            seen.add(k)
            out.append(it)
        return out

    broken = dedupe(broken, ["source", "href"])
    bad_levels = dedupe(bad_levels, ["source", "spell", "mentionedLevel"])
    bad_effects = dedupe(bad_effects, ["source", "spell", "mentionedEffect"])
    unmarked_effects = dedupe(unmarked_effects, ["source", "spell", "effectName"])

    report = {
        "summary": {
            "validUrls": len(valid),
            "spells": len(spells),
            "brokenLinks": len(broken),
            "incoherentLevels": len(bad_levels),
            "unknownEffectNames": len(bad_effects),
            "unmarkedEffectNames": len(unmarked_effects),
        },
        "brokenLinks": broken,
        "incoherentLevels": bad_levels,
        "unknownEffectNames": bad_effects,
        "unmarkedEffectNames": unmarked_effects,
    }

    out_path = DATA / "_audit_links_report.json"
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    # Human-readable markdown report
    lines: list[str] = []
    s = report["summary"]
    lines.append("# Audit des liens SkillCraft")
    lines.append("")
    lines.append(
        f"URLs valides: **{s['validUrls']}** · Pouvoirs: **{s['spells']}** · "
        f"Liens brisés: **{s['brokenLinks']}** · Niveaux incohérents: **{s['incoherentLevels']}** · "
        f"Effets inexistants: **{s['unknownEffectNames']}** · Effets non marqués: **{s['unmarkedEffectNames']}**"
    )
    lines.append("")

    def section(title: str, items: list[dict], fmt):
        lines.append(f"## {title} ({len(items)})")
        lines.append("")
        if not items:
            lines.append("_Aucun._")
            lines.append("")
            return
        for it in items:
            lines.append(fmt(it))
            lines.append("")

    section(
        "Liens brisés",
        broken,
        lambda it: f"- `{it['href']}` ← `{it['source']}` ({it['kind']})\n  > {it['context']}",
    )
    section(
        "Niveaux de pouvoir incohérents",
        bad_levels,
        lambda it: (
            f"- **{it['spellName']}** (`{it['spell']}`): niveau **{it['mentionedLevel']}** "
            f"mentionné, niveaux existants {it['existingLevels']} ← `{it['source']}`\n"
            f"  > {it['context']}"
        ),
    )
    section(
        "Noms d'effets inexistants",
        bad_effects,
        lambda it: (
            f"- **{it['spellName']}** (`{it['spell']}`): effet « {it['mentionedEffect']} » "
            f"({it['style']}) introuvable; effets connus: {it['existingEffects'] or '—(aucun nommé)—'} "
            f"← `{it['source']}`\n  > {it['context']}"
        ),
    )
    section(
        "Noms d'effets non entre parenthèses ni en italique",
        unmarked_effects,
        lambda it: (
            f"- **{it['spellName']}** (`{it['spell']}`): « {it['effectName']} » ← `{it['source']}`\n"
            f"  > {it['context']}"
        ),
    )

    md_path = DATA / "_audit_links_report.md"
    md_path.write_text("\n".join(lines), encoding="utf-8")

    print(json.dumps(s, ensure_ascii=False, indent=2))
    print(f"Wrote {out_path}")
    print(f"Wrote {md_path}")


if __name__ == "__main__":
    main()
