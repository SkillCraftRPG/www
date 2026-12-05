# -*- coding: utf-8 -*-
"""Inventory all entity names (dynamic CSV + static pages/JSON) and report duplicates."""
from __future__ import annotations

import csv
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_MD = ROOT / "AUDIT-NOMS-DUPLIQUES.md"
OUT_JSON = ROOT / "dynamic_data" / "_audit_duplicate_names.json"
TALENT_SEED = (
    ROOT.parent
    / "platform"
    / "tools"
    / "SkillCraft.Cms.Seeding"
    / "Krakenar"
    / "data"
    / "talents"
)

CSV_TYPES = {
    "attributes.csv": ("Attribut", "Slug"),
    "castes.csv": ("Caste", "Slug"),
    "customizations.csv": ("Personnalisation", "Slug"),
    "doctrines.csv": ("Doctrine", "Key"),
    "educations.csv": ("Éducation", "Slug"),
    "features.csv": ("Aptitude", "Key"),
    "languages.csv": ("Langue", "Slug"),
    "lineages.csv": ("Lignage", "Slug"),
    "scripts.csv": ("Script", "Slug"),
    "skills.csv": ("Compétence", "Slug"),
    "specializations.csv": ("Spécialisation", "Slug"),
    "species_categories.csv": ("Catégorie d’espèce", "Key"),
    "spell_effects.csv": ("Effet de pouvoir", "Key"),
    "spells.csv": ("Pouvoir", "Slug"),
    "statistics.csv": ("Statistique", "Slug"),
    "talents.csv": ("Talent", "Slug"),
}

JSON_TYPES = {
    "activities.json": "Activité",
    "poisons.json": "Poison",
    "remedies.json": "Remède",
    "items/ammunition.json": "Munition",
    "items/armor.json": "Armure",
    "items/clothing.json": "Vêtement",
    "items/containers.json": "Contenant",
    "items/firearms.json": "Arme à feu",
    "items/general.json": "Objet général",
    "items/goods.json": "Marchandise",
    "items/mount_accessories.json": "Accessoire de monture",
    "items/mounts.json": "Monture",
    "items/services.json": "Service",
    "items/shields.json": "Bouclier",
    "items/tools.json": "Outil",
    "items/vehicles_land.json": "Véhicule terrestre",
    "items/vehicles_water.json": "Véhicule aquatique",
    "items/weapons.json": "Arme",
    "items/selections.json": "Sélection d’équipement",
}

TITLE_RE = re.compile(
    r"""const\s+title\s*(?::\s*string)?\s*=\s*(?:ref\()?['"]([^'"]+)['"]""",
    re.M,
)
# Also: const title: string = "…"
TITLE_RE2 = re.compile(r'''const\s+title:\s*string\s*=\s*["']([^"']+)["']''')


def norm_name(raw: str | None) -> str | None:
    if raw is None:
        return None
    s = str(raw).strip()
    if not s or s.upper() == "NULL":
        return None
    # Normalize apostrophes / spaces for grouping key only
    s = s.replace("\u2019", "'").replace("\u2018", "'").replace("`", "'")
    s = re.sub(r"\s+", " ", s)
    return s


def display_name(raw: str) -> str:
    return raw.replace("'", "\u2019")


def load_json(path: Path):
    text = path.read_text(encoding="utf-8-sig")
    return json.loads(text)


def load_talent_tiers() -> dict[str, int]:
    """Slug → tier, from CMS seed (the CSV export has no Tier column)."""
    if not TALENT_SEED.is_dir():
        raise SystemExit(f"Répertoire des talents CMS introuvable : {TALENT_SEED}")
    tiers: dict[str, int] = {}
    for path in TALENT_SEED.glob("*.json"):
        data = load_json(path)
        invariant = data.get("Invariant") or {}
        locale = (data.get("Locales") or {}).get("fr") or {}
        slug = (
            (locale.get("FieldValues") or {}).get("Slug")
            or invariant.get("UniqueName")
            or ""
        ).strip()
        raw = (invariant.get("FieldValues") or {}).get("Tier")
        if not slug or raw is None or str(raw).strip() == "":
            continue
        tiers[slug] = int(raw)
    return tiers


def without_base_skill_talents(uses: list[dict]) -> list[dict]:
    """A tier-0 talent that shares a compétence’s name is that skill’s base talent.

    Pair them 1:1 and drop the talent from the name-collision set. A higher-tier
    talent, a second talent, or any other type remains a conflict.
    """
    skill_count = sum(1 for u in uses if u["type"] == "Compétence")
    if skill_count == 0:
        return uses
    kept: list[dict] = []
    for u in uses:
        if skill_count and u["type"] == "Talent" and u.get("tier") == 0:
            skill_count -= 1
            continue
        kept.append(u)
    return kept


def without_language_lineages(uses: list[dict]) -> list[dict]:
    """A language and the species or ethnicity of the same name are not a conflict.

    Lineages in the CSV are species (no parent) or ethnicities (parent set).
    Pair them 1:1 with a langue and drop the lineage. A script, a second
    lineage, or any other type remains a conflict.
    """
    language_count = sum(1 for u in uses if u["type"] == "Langue")
    if language_count == 0:
        return uses
    kept: list[dict] = []
    for u in uses:
        if language_count and u["type"] == "Lignage":
            language_count -= 1
            continue
        kept.append(u)
    return kept


# Homonymes voulus : même libellé, entités distinctes, pas un conflit.
INTENTIONAL_NAMES = frozenset(
    {
        "Défense",
        "Alchimie",
        "Armes improvisées",
        "Astromancie",
        "Attaques multiples",
        "Esquive",
        "Herboristerie",
        "Infusions magiques",
        "Initiative",
        "Invocations mystérieuses",
        "Lumière",
        "Objet",
        "Résistance",
    }
)


def without_allowed_homonyms(uses: list[dict]) -> list[dict]:
    """Drop homonyms that are intentional, not name conflicts."""
    uses = without_base_skill_talents(uses)
    uses = without_language_lineages(uses)
    # Pentacle signs and the five elements may share a word with another entity.
    ignored = {"Signe (pentacle)", "Élément (pentacle)"}
    return [u for u in uses if u["type"] not in ignored]


def collect() -> list[dict]:
    uses: list[dict] = []
    seen_refs: set[str] = set()

    def add(
        name: str,
        type_label: str,
        source: str,
        ident: str,
        ref: str,
        tier: int | None = None,
    ) -> None:
        if ref in seen_refs:
            return
        seen_refs.add(ref)
        uses.append(
            {
                "name": name,
                "type": type_label,
                "source": source,
                "id": ident,
                "ref": ref,
                "tier": tier,
            }
        )

    # --- Dynamic CSV ---
    data_dir = ROOT / "dynamic_data"
    spell_slug_by_id: dict[str, str] = {}
    with open(data_dir / "spells.csv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            spell_slug_by_id[(row.get("Id") or "").strip()] = (
                row.get("Slug") or row.get("Name") or row.get("Id") or ""
            ).strip()

    talent_tiers = load_talent_tiers()
    missing_talent_tiers: list[str] = []

    for filename, (type_label, id_field) in CSV_TYPES.items():
        if filename == "spell_effects.csv":
            continue  # handled below (same spell + different levels may share a name)
        path = data_dir / filename
        with open(path, encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                name = norm_name(row.get("Name"))
                if not name:
                    continue
                key = (row.get(id_field) or row.get("Id") or "").strip()
                tier: int | None = None
                ref = f"dynamic_data/{filename}:{id_field}={key}"
                if filename == "talents.csv":
                    tier = talent_tiers.get(key)
                    if tier is None:
                        missing_talent_tiers.append(key)
                    else:
                        ref = f"{ref} (tiers {tier})"
                add(
                    name,
                    type_label,
                    f"dynamic_data/{filename}",
                    key,
                    ref,
                    tier,
                )

    if missing_talent_tiers:
        print(
            "talents sans tiers CMS :",
            ", ".join(missing_talent_tiers),
        )

    # Spell effects: same Name + same SpellUid + distinct Levels → 1 utilisation
    # Same Name + same SpellUid + same Level → conflit réel (plusieurs utilisations)
    # Same Name + different SpellUid → utilisations distinctes
    effects_by_name_spell: dict[tuple[str, str], list[dict]] = defaultdict(list)
    with open(data_dir / "spell_effects.csv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            name = norm_name(row.get("Name"))
            if not name:
                continue
            spell_uid = (row.get("SpellUid") or "").strip()
            key = (row.get("Key") or row.get("Id") or "").strip()
            level_raw = (row.get("Level") or "").strip()
            try:
                level: int | str = int(level_raw)
            except ValueError:
                level = level_raw
            effects_by_name_spell[(name, spell_uid)].append(
                {"key": key, "level": level, "row": row}
            )

    for (name, spell_uid), group in sorted(effects_by_name_spell.items()):
        slug = spell_slug_by_id.get(spell_uid, spell_uid or "?")
        by_level: dict[int | str, list[dict]] = defaultdict(list)
        for item in group:
            by_level[item["level"]].append(item)

        # Illegal: same name, same spell, same level more than once
        colliding_levels = {lv: items for lv, items in by_level.items() if len(items) > 1}
        if colliding_levels:
            for lv, items in sorted(colliding_levels.items(), key=lambda x: str(x[0])):
                for item in items:
                    add(
                        name,
                        "Effet de pouvoir",
                        "dynamic_data/spell_effects.csv",
                        item["key"],
                        f"dynamic_data/spell_effects.csv:Key={item['key']} (spell={slug}, level={lv}, DOUBLON NIVEAU)",
                    )
            # Also register non-colliding levels of this group as one collapsed use
            ok_items = [it for lv, items in by_level.items() if len(items) == 1 for it in items]
            if ok_items:
                levels = ",".join(str(it["level"]) for it in sorted(ok_items, key=lambda x: str(x["level"])))
                keys = ",".join(it["key"] for it in sorted(ok_items, key=lambda x: str(x["level"])))
                add(
                    name,
                    "Effet de pouvoir",
                    "dynamic_data/spell_effects.csv",
                    f"{spell_uid}:{name}",
                    f"dynamic_data/spell_effects.csv:spell={slug} name={name} levels=[{levels}] keys=[{keys}]",
                )
            continue

        # Allowed reuse across levels → single utilisation
        ordered = sorted(group, key=lambda x: (str(x["level"]), x["key"]))
        levels = ",".join(str(it["level"]) for it in ordered)
        keys = ",".join(it["key"] for it in ordered)
        if len(ordered) == 1:
            ref = f"dynamic_data/spell_effects.csv:Key={ordered[0]['key']}"
            ident = ordered[0]["key"]
        else:
            ref = (
                f"dynamic_data/spell_effects.csv:spell={slug} "
                f"name={name} levels=[{levels}] keys=[{keys}]"
            )
            ident = f"{spell_uid}:{name}"
        add(
            name,
            "Effet de pouvoir",
            "dynamic_data/spell_effects.csv",
            ident,
            ref,
        )

    # --- Static JSON ---
    assets = ROOT / "assets" / "data"
    for rel, type_label in JSON_TYPES.items():
        path = assets / rel
        if not path.exists():
            continue
        data = load_json(path)
        items = data if isinstance(data, list) else data.get("custom") if isinstance(data, dict) else None
        if not isinstance(items, list):
            continue
        for item in items:
            if not isinstance(item, dict):
                continue
            name = norm_name(item.get("name"))
            if not name:
                continue
            ident = (
                item.get("slug")
                or item.get("key")
                or item.get("path")
                or item.get("id")
                or item.get("name")
            )
            add(
                name,
                type_label,
                f"assets/data/{rel}",
                str(ident),
                f"assets/data/{rel}:{ident}",
            )

    # Pentacle circles / elements / signs (named static game terms)
    pent = load_json(assets / "pentacle.json")
    for entry in pent:
        circle = norm_name(entry.get("circle"))
        if circle:
            add(
                circle,
                "Cercle d’astromancie",
                "assets/data/pentacle.json",
                circle,
                f"assets/data/pentacle.json:circle={circle}",
            )
        for el in entry.get("elements") or []:
            n = norm_name(el)
            if not n:
                continue
            add(
                n,
                "Élément (pentacle)",
                "assets/data/pentacle.json",
                n,
                f"assets/data/pentacle.json:element={n}",
            )
        for sign in entry.get("signs") or []:
            n = norm_name(sign)
            if not n:
                continue
            add(
                n,
                "Signe (pentacle)",
                "assets/data/pentacle.json",
                n,
                f"assets/data/pentacle.json:sign={n}",
            )

    # --- Static page titles ---
    # Skip dynamic [slug] templates and pages already named via activities.json path.
    activity_paths = set()
    for item in load_json(assets / "activities.json"):
        p = (item.get("path") or "").rstrip("/")
        if p:
            activity_paths.add(p)

    pages_dir = ROOT / "pages"
    for vue in pages_dir.rglob("*.vue"):
        if "[slug]" in vue.name or "[" in vue.name:
            continue
        rel = vue.relative_to(ROOT).as_posix()
        # Derive URL path from file path
        parts = list(vue.relative_to(pages_dir).parts)
        if parts[-1] == "index.vue":
            parts = parts[:-1]
        else:
            parts[-1] = parts[-1].removesuffix(".vue")
        url = "/" + "/".join(parts)
        if url in activity_paths:
            # Same entity already counted from activities.json
            continue

        text = vue.read_text(encoding="utf-8")
        m = TITLE_RE2.search(text) or TITLE_RE.search(text)
        if not m:
            continue
        name = norm_name(m.group(1))
        if not name:
            continue
        add(
            name,
            "Page statique",
            rel,
            url,
            f"{rel} (title → {url})",
        )

    return uses


def main() -> None:
    uses = collect()
    by_name: dict[str, list[dict]] = defaultdict(list)
    for u in uses:
        by_name[u["name"]].append(u)

    # Case-insensitive? Keep exact (accent-sensitive) match as user-facing names.
    # Also group by casefold to catch "Mort" vs "mort" if any.
    by_fold: dict[str, list[str]] = defaultdict(list)
    for n in by_name:
        by_fold[n.casefold()].append(n)

    duplicates: dict[str, list[dict]] = {}
    for n, us in by_name.items():
        if n in INTENTIONAL_NAMES:
            continue
        kept = without_allowed_homonyms(us)
        if len(kept) >= 2:
            duplicates[n] = kept
    # Merge case-insensitive collisions of distinct spellings
    for fold, variants in by_fold.items():
        variants = [v for v in variants if v not in INTENTIONAL_NAMES]
        if len(variants) < 2:
            continue
        # Only if each variant alone is unique but together collide
        combined = []
        for v in variants:
            combined.extend(by_name[v])
        combined = without_allowed_homonyms(combined)
        if len(combined) >= 2 and all(len(without_allowed_homonyms(by_name[v])) < 2 for v in variants):
            # Report under a joined key
            key = " / ".join(sorted(variants))
            duplicates[key] = combined

    # Sort: count desc, then name
    sorted_names = sorted(
        duplicates.keys(),
        key=lambda n: (-len(duplicates[n]), n.casefold()),
    )

    total_entities = len(uses)
    unique_names = len(by_name)
    dup_name_count = len(duplicates)
    dup_entity_count = sum(len(duplicates[n]) for n in duplicates)

    lines: list[str] = []
    lines.append("# Audit — noms dupliqués")
    lines.append("")
    lines.append(
        "Inventaire des **noms d’entités** (champ `Name` / `name` / titre de page) "
        "dans les contenus dynamiques (`dynamic_data/*.csv`) et statiques "
        "(`assets/data/**`, titres de `pages/**/*.vue`)."
    )
    lines.append("")
    lines.append("## Méthode")
    lines.append("")
    lines.append("- Comparaison sur le nom normalisé (trim, espaces, apostrophes).")
    lines.append(
        "- Les effets de pouvoir dont le `Name` CSV est littéralement `NULL` "
        "(effets anonymes héritant du nom du pouvoir) sont **exclus**."
    )
    lines.append(
        "- Plusieurs effets de pouvoir peuvent partager le même nom s’ils "
        "appartiennent au **même pouvoir** (`SpellUid`) et ont des **niveaux "
        "différents** : ils comptent alors pour **une seule** utilisation "
        "(ex. « Mot de guérison » aux niveaux 0/1/2 de Guérison)."
    )
    lines.append(
        "- En revanche, le même nom sur des pouvoirs différents, ou le même "
        "nom + même pouvoir + même niveau, reste un conflit."
    )
    lines.append(
        "- Les pages d’activités déjà listées dans `assets/data/activities.json` "
        "ne sont pas recomptées via leur titre Vue."
    )
    lines.append(
        "- Les routes dynamiques `[slug].vue` sont exclues (le nom vient du CSV)."
    )
    lines.append(
        "- Un **talent de tiers 0** qui porte le même nom qu’une **compétence** "
        "n’est pas un conflit : c’est le talent de base de cette compétence "
        "(ex. « Acrobaties »). Il est omis du décompte. Le tiers est lu dans "
        "les contenus CMS (`Krakenar/data/talents`, champ `Tier`) ; le CSV "
        "exporté ne le contient pas. Un talent de tiers supérieur, ou le même "
        "nom sur un autre type, reste un conflit (ex. « Charge » : "
        "statistique et talent)."
    )
    lines.append(
        "- Les **signes astrologiques** et les **cinq éléments** du pentacle "
        "(Air, Eau, Feu, Terre, Esprit) ne sont pas des conflits, même s’ils "
        "portent le même nom qu’une autre entité (ex. « Archer », « Feu », "
        "« Terre »). Ils restent dans l’inventaire et sont omis du décompte "
        "des doublons."
    )
    lines.append(
        "- Une **langue** et une **espèce** ou une **ethnicité** (lignages de "
        "`lineages.csv`) qui portent le même nom ne sont pas un conflit "
        "(ex. « Harsème », « Skame »). Le lignage est omis du décompte. "
        "Le même nom sur un script ou un autre type reste un conflit "
        "(ex. « Orrinique » : langue et script)."
    )
    lines.append(
        "- Certains homonymes sont **voulus** et exclus du rapport : "
        "Défense (3), Alchimie (2), Armes improvisées, Astromancie, "
        "Attaques multiples, Esquive, Herboristerie, Infusions magiques, "
        "Initiative, Invocations mystérieuses, Lumière, Objet, Résistance."
    )
    lines.append(
        "- Chaque association ci-dessous est une utilisation distincte ; "
        "la colonne **Occurrences** doit égaler le nombre d’associations listées."
    )
    lines.append("")
    lines.append("## Synthèse")
    lines.append("")
    lines.append(f"| Métrique | Valeur |")
    lines.append(f"| --- | ---: |")
    lines.append(f"| Entités nommées inventoriées | {total_entities} |")
    lines.append(f"| Noms uniques | {unique_names} |")
    lines.append(f"| Noms avec 2+ utilisations | {dup_name_count} |")
    lines.append(f"| Entités impliquées dans un doublon | {dup_entity_count} |")
    lines.append("")

    # Counts by type
    type_counts: dict[str, int] = defaultdict(int)
    for u in uses:
        type_counts[u["type"]] += 1
    lines.append("### Répartition par type")
    lines.append("")
    lines.append("| Type | Nombre |")
    lines.append("| --- | ---: |")
    for t, c in sorted(type_counts.items(), key=lambda x: (-x[1], x[0])):
        lines.append(f"| {t} | {c} |")
    lines.append("")

    # Split cross-type vs same-type for readability
    cross = []
    same = []
    for name in sorted_names:
        types = {u["type"] for u in duplicates[name]}
        (cross if len(types) > 1 else same).append(name)

    def write_dup_table(names: list[str]) -> None:
        if not names:
            lines.append("_Aucun._")
            lines.append("")
            return
        lines.append("| Nom | Occurrences | Utilisations |")
        lines.append("| --- | ---: | --- |")
        for name in names:
            us = duplicates[name]
            count = len(us)
            us_sorted = sorted(us, key=lambda x: (x["type"], x["ref"]))
            assert count == len(us_sorted)
            cells = "<br>".join(
                f"**{u['type']}** — `{u['ref']}`" for u in us_sorted
            )
            safe = display_name(name).replace("|", "\\|")
            lines.append(f"| {safe} | {count} | {cells} |")
        lines.append("")

    lines.append("## Noms en conflit (2+ utilisations)")
    lines.append("")
    lines.append(
        f"**{dup_name_count}** noms concernés "
        f"({len(cross)} inter-types, {len(same)} intra-type)."
    )
    lines.append("")
    lines.append("### Conflits inter-types")
    lines.append("")
    lines.append(
        "Le même libellé est porté par au moins deux catégories d’entités "
        "(ex. Doctrine vs Pouvoir, Statistique vs Talent)."
    )
    lines.append("")
    write_dup_table(cross)
    lines.append("### Doublons intra-type")
    lines.append("")
    lines.append(
        "Plusieurs entités de la même catégorie partagent le même nom "
        "(ex. plusieurs aptitudes « Vision nocturne »)."
    )
    lines.append("")
    write_dup_table(same)

    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(
        f"_Généré automatiquement — {total_entities} entités, "
        f"{dup_name_count} noms en conflit._"
    )
    lines.append("")

    OUT_MD.write_text("\n".join(lines), encoding="utf-8")

    payload = {
        "total_entities": total_entities,
        "unique_names": unique_names,
        "duplicate_names": dup_name_count,
        "duplicates": {
            n: [
                {"type": u["type"], "ref": u["ref"], "id": u["id"], "source": u["source"]}
                for u in sorted(duplicates[n], key=lambda x: (x["type"], x["ref"]))
            ]
            for n in sorted_names
        },
    }
    OUT_JSON.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # Validate count == associations
    bad = [
        n for n, us in duplicates.items() if len(us) != len(payload["duplicates"][n])
    ]
    print(f"entities={total_entities} unique={unique_names} dups={dup_name_count}")
    print(f"wrote {OUT_MD}")
    if bad:
        print("VALIDATION FAIL", bad)
        raise SystemExit(1)
    # Spot-check a few expected conflicts
    for sample in ("Réparation", "Malédiction", "Animisme"):
        if sample in duplicates:
            print(sample, len(duplicates[sample]), [u["type"] for u in duplicates[sample]])


if __name__ == "__main__":
    main()
