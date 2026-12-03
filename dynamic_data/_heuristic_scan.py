# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

PLAIN = Path(__file__).resolve().parent / "_plain_text"
OUT = Path(__file__).resolve().parent / "_heuristic_candidates.json"

PATTERNS = [
    ("orthographe", re.compile(r"\bdégats\b", re.I), "dégâts"),
    ("orthographe", re.compile(r"\bentres\b", re.I), "entre"),
    ("orthographe", re.compile(r"\bexample\b", re.I), "exemple"),
    ("anglais", re.compile(r"\bescape\b", re.I), "espace"),
    ("orthographe", re.compile(r"\bInitiave\b"), "Initiative"),
    ("orthographe", re.compile(r"\bconverver\b", re.I), "conserver"),
    ("orthographe", re.compile(r"\battributer\b", re.I), "attribuer"),
    ("accord", re.compile(r"\ble plupart\b", re.I), "la plupart"),
    ("accord", re.compile(r"\bun attaque\b", re.I), "une attaque"),
    ("accord", re.compile(r"\bun pénalité\b", re.I), "une pénalité"),
    ("accord", re.compile(r"\btout action\b", re.I), "toute action"),
    ("accord", re.compile(r"\baucun action\b", re.I), "aucune action"),
    ("accord", re.compile(r"\bun monture\b", re.I), "une monture"),
    ("accord", re.compile(r"\bun armure\b", re.I), "une armure"),
    ("accord", re.compile(r"\ble glace\b", re.I), "la glace"),
    ("accord", re.compile(r"\b[Ll]e taille\b"), "La/la taille"),
    ("accord", re.compile(r"\bcette argent\b", re.I), "cet argent"),
    ("orthographe", re.compile(r"\bou choix\b", re.I), "au choix"),
    ("orthographe", re.compile(r"\bpuis que\b", re.I), "puisque"),
    ("orthographe", re.compile(r"\butilisés pas\b", re.I), "utilisés par"),
    ("orthographe", re.compile(r"\batteindre pas\b", re.I), "atteindre par"),
    ("orthographe", re.compile(r"\bde toute pièce\b", re.I), "de toutes pièces"),
    ("orthographe", re.compile(r"\bentre-eux\b", re.I), "entre eux"),
    ("orthographe", re.compile(r"\ben-dehors\b", re.I), "en dehors"),
    ("accord", re.compile(r"\beux-même\b", re.I), "eux-mêmes"),
    ("terminologie", re.compile(r"\bnon joueurs?\b", re.I), "non-joueur(s)"),
    ("terminologie", re.compile(r"\bpoints de Vitalité temporaires?\b", re.I), "points temporaires de Vitalité"),
    ("accord", re.compile(r"\bpoints temporaire\b", re.I), "points temporaires"),
    ("accord", re.compile(r"\bpoint temporaires\b", re.I), "point temporaire"),
    ("syntaxe", re.compile(r"\bdont laquelle\b", re.I), "de laquelle"),
    ("syntaxe", re.compile(r"\bdont lequel\b", re.I), "duquel"),
    ("syntaxe", re.compile(r"\bdont lesquels\b", re.I), "desquels"),
    ("syntaxe", re.compile(r"\bdont lesquelles\b", re.I), "desquelles"),
    ("doublon", re.compile(r"\bde de\b", re.I), "de"),
    ("doublon", re.compile(r"\bla la\b", re.I), "la"),
    ("doublon", re.compile(r"\ble le\b", re.I), "le"),
    ("doublon", re.compile(r"\bdes des\b", re.I), "des"),
    ("doublon", re.compile(r"\bdu du\b", re.I), "du"),
    ("doublon", re.compile(r"\bun un\b", re.I), "un"),
    ("doublon", re.compile(r"\bune une\b", re.I), "une"),
    ("doublon", re.compile(r"\b(un|une|le|la|les|du|des)\s+l[’']", re.I), "article + l’…"),
    ("anglais", re.compile(r"\b(?:of|the|and|with|from|that|this|are|was|were|will|would|should|could|have|has|been|into|about|damage|damages|spell|spells|level|levels|character|characters|player|players|creature|creatures|attack|attacks|temporary|please|click|download|upload|default|settings|success|failure|error|errors|warning)\b", re.I), None),
]

# Homophone candidates: " a " before infinitive / noun patterns carefully
HOMOPHONES = [
    ("homophone", re.compile(r"\bça a\b", re.I), "review"),
    ("homophone", re.compile(r"\bon a\b", re.I), "review on/ont"),
    ("homophone", re.compile(r"\bce sont\b", re.I), "ok often"),
]

hits = []

for path in sorted(PLAIN.glob("*.txt")):
    if path.name.startswith("_"):
        continue
    text = path.read_text(encoding="utf-8")
    parts = text.split("<<<SOURCE ")[1:]
    for part in parts:
        nl = part.find(">>>")
        if nl < 0:
            continue
        source = part[:nl].strip()
        body = part[nl + 3 :]
        for cat, cre, suggest in PATTERNS:
            for m in cre.finditer(body):
                # skip intentional "quoi que" when meaning whatever
                if m.group(0).lower() == "quoi que" and "ce soit" in body[m.end() : m.end() + 20].lower():
                    continue
                ctx = body[max(0, m.start() - 50) : m.end() + 50]
                ctx = re.sub(r"\s+", " ", ctx).strip()
                hits.append(
                    {
                        "source": f"dynamic_data/{source}",
                        "category": cat,
                        "match": m.group(0),
                        "suggest": suggest,
                        "context": ctx,
                    }
                )

# dedupe
seen = set()
uniq = []
for h in hits:
    k = (h["source"], h["match"].lower(), h["suggest"])
    if k in seen:
        continue
    seen.add(k)
    uniq.append(h)

by_cat = {}
for h in uniq:
    by_cat[h["category"]] = by_cat.get(h["category"], 0) + 1

OUT.write_text(json.dumps({"summary": by_cat, "hits": uniq}, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(by_cat, ensure_ascii=False, indent=2))
print("total", len(uniq))
# print non-english first
for h in uniq:
    if h["category"] == "anglais":
        continue
    print(f"- {h['source']} — {h['match']} → {h['suggest']} | {h['context'][:100]}")
