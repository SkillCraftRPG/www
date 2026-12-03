# Audit — formulation « points temporaires de Vitalité »

**Formulation cible :** `points temporaires de Vitalité`  
**Idéal :** lien sur *temporaire(s)* → `/regles/combat/degats/temporaire` et lien sur *Vitalité* → `/regles/statistiques/vitalite`.

Périmètre : `pages/`, `components/`, `dynamic_data/*.csv`.

| Catégorie | Occurrences |
|-----------|-------------|
| Ordre incorrect (`points de Vitalité temporaire(s)`) | **12** |
| Bon ordre, liens incomplets | **5** |
| Formule courte `vitalité temporaire` (hors « points … ») | **10** |
| Idéal (bon ordre + 2 liens) | 17 |

---

## 1. Ordre incorrect — à corriger (12)

Remplacer par `points temporaires de Vitalité` (avec les deux liens si le contexte le permet).

### Features

| Source | Extrait aplati |
|--------|----------------|
| `features.csv` → `Illusionniste_PotentielHeroique` | « … un nombre de **points de Vitalité temporaires** égal au résultat du dé… » — phrase entière (ou « Vitalité temporaires ») liée vers `/temporaire` seulement |
| `features.csv` → `Alchimiste_ReactifsAlchimiques` | « … points de **Vitalité temporaires** … » — lien unique sur « Vitalité temporaires » |

### Spell effects

| Source | Extrait aplati |
|--------|----------------|
| `spell_effects.csv` → `AdaptationNaturelle_BarkskinDarkvisionEnhanceAbility` | « … points de Vitalité temporaires égal à la Puissance… » — liens présents mais **ordre inversé** (`Vitalité` puis `temporaires`) |
| `spell_effects.csv` → `AdaptationNaturelle_GuardianOfNature` | Idem |

### Talents

| Source | Extrait aplati |
|--------|----------------|
| `talents.csv` → `critique-extraordinaire` | « … transféré en **points de Vitalité temporaires**. » — un seul lien vers `/temporaire` |
| `talents.csv` → `manoeuvres-de-combat` (Fortifiant) | « … 1d10 points de Vitalité temporaires à une créature… » — liens présents, ordre inversé |
| `talents.csv` → `obeissance-animale` | « … conférer des **points de Vitalité temporaires**. » |
| `talents.csv` → `obeissance-animale` | « … un nombre de points de Vitalité temporaires égal au résultat… » (texte plain, sans liens) |
| `talents.csv` → `savoir-legendaire` | « … Un nombre de **points de Vitalité temporaires** égal à… » |
| `talents.csv` → `tolerance-a-l-alcool-iii` | « … des **points de Vitalité temporaires** en dépensant… » |
| `talents.csv` → `tolerance-a-l-alcool-iii` | « … 2 points de Vitalité temporaires par point d’alcoolémie… » |
| `talents.csv` → `tolerance-a-l-alcool-iii` | « … 5 points de Vitalité temporaires pour 2 points d’alcoolémie. » |

**Aucun** ordre incorrect trouvé dans `pages/` ni `components/`.

---

## 2. Bon ordre, liens incomplets (5)

Ordre correct (`points temporaires de Vitalité`), mais il manque un des deux liens (ou les deux).

| Source | Manque | Détail |
|--------|--------|--------|
| `pages/regles/combat/degats/temporaire.vue` | lien *temporaires* | « points **temporaires** de Vitalité » — `temporaires` en `<strong>`, Vitalité liée. Acceptable sur la page qui définit le concept ; sinon remplacer le strong par un lien (auto-référence) ou laisser tel quel. |
| `pages/regles/combat/degats/temporaire.vue` | idem | Seconde occurrence dans le même fichier (« ses points temporaires de Vitalité sont perdus… ») — Vitalité non liée non plus dans ce passage. |
| `pages/regles/domaines/animisme/berger.vue` | lien *Vitalité* | « points temporaires de Vitalité » — `temporaires` lié, Vitalité en plain text |
| `pages/regles/domaines/animisme/reves.vue` | lien *Vitalité* | Idem |
| `talents.csv` → `artillerie` | lien *Vitalité* | « … points temporaires de Vitalité. » — `temporaires` lié seulement |

---

## 3. Formule courte « vitalité temporaire » (10)

Pas la locution « points de … », mais la même idée en ordre adjectival. À harmoniser si on veut une terminologie unique (ex. « points temporaires de Vitalité » ou « Vitalité temporaire » selon le registre résumé / aptitudes).

| Source | Champ / contexte |
|--------|------------------|
| `customizations.csv` → `orateur` | MetaDescription |
| `specializations.csv` → `artificier` | HtmlContent (bloc Aptitudes) |
| `specializations.csv` → `gladiateur` | HtmlContent (2× : Aptitudes + Forces) |
| `specializations.csv` → `maitre-d-armes` | HtmlContent (2× : Aptitudes + Forces) |
| `spells.csv` → `benediction` | MetaDescription |
| `spells.csv` → `benediction` | HtmlContent (« ajoute de la vitalité temporaire ») |
| `talents.csv` → `savoir-legendaire` | MetaDescription |
| `talents.csv` → `tolerance-a-l-alcool-iii` | MetaDescription |

---

## 4. Déjà idéales (17) — référence

Bon ordre + liens sur temporaire(s) et Vitalité :

- `pages/regles/domaines/animisme/ancetres.vue`
- `pages/regles/domaines/animisme/mycetes.vue` (2)
- `pages/regles/domaines/divins/obscurite.vue`
- `components/invocation/BC.vue`
- `customizations.csv` → `orateur` (HtmlContent)
- `features.csv` → `Elfe_Cramoisi_AffiniteOcculte`, `Artificier_ArmureEnchantee`, `Troubadour_ElanHarmonique`, `Hobgobelin_EntrainementMilitaire`, `Nakkarit_FrenesieSanguinaire`, `Gladiateur_InspirationHardie`, `MaitreDArmes_SangFroid`
- `spell_effects.csv` → `Exaltation_TensersTransformation`, `Givre_ArmorOfAgathys1`, `Givre_ArmorOfAgathys2`, `Necrogenese_NegativeEnergyFlood`

Note : `Necrogenese_NegativeEnergyFlood` a le bon ordre et les liens, mais accord fautif (« points **temporaire** » au singulier).

---

## Exemples de correction

**Avant (ordre inversé, liens OK) :**
```markdown
points de [Vitalité](/regles/statistiques/vitalite) [temporaires](/regles/combat/degats/temporaire)
```

**Avant (phrase entière liée) :**
```markdown
[points de Vitalité temporaires](/regles/combat/degats/temporaire)
```

**Après (cible) :**
```markdown
points [temporaires](/regles/combat/degats/temporaire) de [Vitalité](/regles/statistiques/vitalite)
```

---

## Méthode

Script : `dynamic_data/_audit_vitalite_temporaire.py`  
Recherche des cooccurrences Vitalité + temporaire, normalisation (Markdown / NuxtLink / HTML), classification par ordre des mots et présence des deux liens.
