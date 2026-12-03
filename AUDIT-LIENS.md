# Audit des liens SkillCraft

Analyse croisée des pages Nuxt (`pages/`, `components/`) et des contenus dynamiques (`dynamic_data/*.csv`).

| Métrique | Valeur |
|----------|--------|
| URLs valides (pages + slugs dynamiques) | 825 |
| Pouvoirs | 146 |
| Liens brisés | **17** |
| Niveaux de pouvoir incohérents | **0** |
| Noms d’effets inexistants | **0** |
| Noms d’effets non marqués (ni parenthèses ni italique) | **12** |

Niveau affiché d’un effet = `ability.level + spell.tier + (tier < 3 ? 1 : 2)`.

---

## Liens brisés (17)

### Pages statiques

| Lien | Source | Note |
|------|--------|------|
| `/regles/magie/pouvoirs/polymorphisme` | `pages/regles/astromancie/transmutation.vue` | Pouvoir inexistant (slug) |
| `/regles/magie/pouvoirs/polymorphisme` | `pages/regles/domaines/animisme/lune.vue` | Idem |
| `/regles/magie/pouvoirs/etres-des-bois` | `pages/regles/domaines/animisme/berger.vue` | Pouvoir inexistant |
| `/regles/magie/pouvoirs/habiletes-feeriques` | `pages/regles/domaines/animisme/reves.vue` | Pouvoir inexistant |
| `/regles/magie/pouvoirs/coercition` | `pages/regles/domaines/divins/savoir.vue` | Pouvoir inexistant |
| `/regles/competences/elementarisme` | `pages/regles/elementarisme/index.vue` | Élémentarisme est un **talent**, pas une compétence → `/regles/talents/elementarisme` |
| `/regles/talents/combinaison-elementaire` | `pages/regles/domaines/divins/tempete.vue` | Talent inexistant |
| `/regles/statistiques/puissante` | `pages/regles/domaines/animisme/berger.vue` | Typo → `/regles/statistiques/puissance` |

### Contenus dynamiques

| Lien | Source | Note |
|------|--------|------|
| `/statistiques/vitalite` | `customizations.csv` → `sante-de-fer` | Préfixe `/regles` manquant → `/regles/statistiques/vitalite` |
| `/regles/magie/pouvoirs/souffle-empoisonne` | `features.csv` → `Infernon_PorteurDeFlambeau` | Pouvoir inexistant |
| `/regles/magie/pouvoirs/flammes-feeriques` | `features.csv` → `Elfe_Sombre_SortilegesTenebreux` | Pouvoir inexistant |
| `/regles/especes/nain-brun` | `languages.csv` → `kroumien` | Espèce/ethnie inexistante sous ce slug |
| `/regles/especs/humain` | `lineages.csv` → `centaure` | Typo `especs` → `/regles/especes/humain` |
| `/regles/combat/degats/type` | `spell_effects.csv` → `OrbeChromatique_ChaosBolt` | → `/regles/combat/degats/types` |
| `/regles/competences/tests/diplomatie` | `talents.csv` → `emboiter-le-pas` | → `/regles/competences/diplomatie` |
| `/regles/competences/test` | `talents.csv` → `maximisation-magique` | → `/regles/competences/tests` |
| `/regles/competences/tests/occultisme` | `talents.csv` → `optimisation-magique` | → `/regles/competences/occultisme` |

---

## Niveaux de pouvoir incohérents (0)

Aucun. Toutes les mentions de niveau associées à un lien vers un pouvoir existant correspondent à un niveau affiché réel de ce pouvoir.

---

## Noms d’effets inexistants (0)

Aucun. Les références du type `(_Masque_)` ou `(_Métamorphose_)` sont acceptées lorsqu’elles correspondent au nom du pouvoir pour un effet sans `Name` (effet « par défaut »).

---

## Noms d’effets non marqués (12)

Cas où le **libellé du lien** est un nom d’effet, alors que la convention attendue est : lien vers le pouvoir + effet entre parenthèses et/ou en italique, p.ex. `[Contrôle de l’air](/…) (_Bourrasque_)`.

| Effet (libellé) | Pouvoir ciblé | Source |
|-----------------|---------------|--------|
| Identification | Compréhension (`comprehension`) | `pages/regles/magie/artefacts/utilisation.vue` |
| Commande | Injonction (`injonction`) | `features.csv` → `Ensorceleur_RepresentationMajestueuse` |
| Dissipation | Protection contre la magie | `spell_effects.csv` → `Bosquet_DruidGrove` |
| Enchevêtrement | Vignes épineuses | `spell_effects.csv` → `Bosquet_DruidGrove` |
| Bourrasque | Contrôle de l’air | `spell_effects.csv` → `Bosquet_DruidGrove` |
| Croissance d’épines | Vignes épineuses | `spell_effects.csv` → `Bosquet_DruidGrove` |
| Bourrasque | Contrôle de l’air | `spell_effects.csv` → `Forteresse_GuardsAndWards` |
| Suggestion | Séduction | `spell_effects.csv` → `Forteresse_GuardsAndWards` |
| Cercle de téléportation | Porte dimensionnelle | `spell_effects.csv` → `ConvoiDivin_PlaneShift` |
| Cercle de téléportation | Porte dimensionnelle | `spell_effects.csv` → `ReseauDeRacine_PlaneShift` |
| Cercle de téléportation | Porte dimensionnelle | `spell_effects.csv` → `Teleportation_PlaneShift` |
| Cercle de téléportation | Porte dimensionnelle | `spell_effects.csv` → `Teleportation_Teleport` |

---

## Méthode

1. Catalogue des routes depuis `pages/**/*.vue` + slugs CSV (`attributes`, `castes`, `skills`, `customizations`, `educations`, `languages`, `scripts`, `specializations`, `statistics`, `talents`, `spells`, `lineages` / ethnies).
2. Extraction des liens : `NuxtLink to`, `a href`, Markdown `[…](…)`.
3. Pour chaque lien vers `/regles/magie/pouvoirs/{slug}` : contrôle des niveaux mentionnés à proximité et des noms d’effets (parenthèses / italique HTML ou Markdown).

Script de reproduction : `dynamic_data/_audit_links.py`.
