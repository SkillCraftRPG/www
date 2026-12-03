# Audit — noms dupliqués

Inventaire des **noms d’entités** (champ `Name` / `name` / titre de page) dans les contenus dynamiques (`dynamic_data/*.csv`) et statiques (`assets/data/**`, titres de `pages/**/*.vue`).

## Méthode

- Comparaison sur le nom normalisé (trim, espaces, apostrophes).
- Les effets de pouvoir dont le `Name` CSV est littéralement `NULL` (effets anonymes héritant du nom du pouvoir) sont **exclus**.
- Plusieurs effets de pouvoir peuvent partager le même nom s’ils appartiennent au **même pouvoir** (`SpellUid`) et ont des **niveaux différents** : ils comptent alors pour **une seule** utilisation (ex. « Mot de guérison » aux niveaux 0/1/2 de Guérison).
- En revanche, le même nom sur des pouvoirs différents, ou le même nom + même pouvoir + même niveau, reste un conflit.
- Les pages d’activités déjà listées dans `assets/data/activities.json` ne sont pas recomptées via leur titre Vue.
- Les routes dynamiques `[slug].vue` sont exclues (le nom vient du CSV).
- Chaque association ci-dessous est une utilisation distincte ; la colonne **Occurrences** doit égaler le nombre d’associations listées.

## Synthèse

| Métrique | Valeur |
| --- | ---: |
| Entités nommées inventoriées | 1599 |
| Noms uniques | 1494 |
| Noms avec 2+ utilisations | 80 |
| Entités impliquées dans un doublon | 185 |

### Répartition par type

| Type | Nombre |
| --- | ---: |
| Aptitude | 276 |
| Page statique | 232 |
| Talent | 177 |
| Pouvoir | 146 |
| Effet de pouvoir | 112 |
| Objet général | 58 |
| Doctrine | 57 |
| Spécialisation | 57 |
| Lignage | 46 |
| Personnalisation | 46 |
| Outil | 45 |
| Arme | 37 |
| Marchandise | 34 |
| Activité | 30 |
| Langue | 26 |
| Signe (pentacle) | 25 |
| Compétence | 20 |
| Arme à feu | 16 |
| Contenant | 14 |
| Armure | 12 |
| Remède | 11 |
| Caste | 10 |
| Poison | 10 |
| Script | 10 |
| Statistique | 10 |
| Éducation | 10 |
| Monture | 8 |
| Munition | 8 |
| Accessoire de monture | 7 |
| Catégorie d’espèce | 7 |
| Vêtement | 7 |
| Sélection d’équipement | 6 |
| Véhicule aquatique | 6 |
| Attribut | 5 |
| Cercle d’astromancie | 5 |
| Véhicule terrestre | 5 |
| Élément (pentacle) | 5 |
| Bouclier | 3 |

## Noms en conflit (2+ utilisations)

**80** noms concernés (54 inter-types, 26 intra-type).

### Conflits inter-types

Le même libellé est porté par au moins deux catégories d’entités (ex. Doctrine vs Pouvoir, Compétence vs Talent).

| Nom | Occurrences | Utilisations |
| --- | ---: | --- |
| Défense | 3 | **Activité** — `assets/data/activities.json:/regles/combat/activites/defense`<br>**Page statique** — `pages/regles/combat/attaque/defense.vue (title → /regles/combat/attaque/defense)`<br>**Page statique** — `pages/regles/equipement/defense.vue (title → /regles/equipement/defense)` |
| Résistance | 3 | **Compétence** — `dynamic_data/skills.csv:Slug=resistance`<br>**Page statique** — `pages/regles/equipement/resistance.vue (title → /regles/equipement/resistance)`<br>**Talent** — `dynamic_data/talents.csv:Slug=resistance` |
| Élémentarisme | 3 | **Doctrine** — `dynamic_data/doctrines.csv:Key=Elementariste_Elementarisme`<br>**Page statique** — `pages/regles/elementarisme/index.vue (title → /regles/elementarisme)`<br>**Talent** — `dynamic_data/talents.csv:Slug=elementarisme` |
| Acrobaties | 2 | **Compétence** — `dynamic_data/skills.csv:Slug=acrobaties`<br>**Talent** — `dynamic_data/talents.csv:Slug=acrobaties` |
| Alchimie | 2 | **Page statique** — `pages/regles/magie/alchimie.vue (title → /regles/magie/alchimie)`<br>**Talent** — `dynamic_data/talents.csv:Slug=alchimie` |
| Archer | 2 | **Signe (pentacle)** — `assets/data/pentacle.json:sign=Archer`<br>**Spécialisation** — `dynamic_data/specializations.csv:Slug=archer` |
| Armes improvisées | 2 | **Page statique** — `pages/regles/equipement/armes/improvisees.vue (title → /regles/equipement/armes/improvisees)`<br>**Talent** — `dynamic_data/talents.csv:Slug=armes-improvisees` |
| Artisanat | 2 | **Compétence** — `dynamic_data/skills.csv:Slug=artisanat`<br>**Talent** — `dynamic_data/talents.csv:Slug=artisanat` |
| Astromancie | 2 | **Doctrine** — `dynamic_data/doctrines.csv:Key=Astromancien_Astromancie`<br>**Page statique** — `pages/regles/astromancie/index.vue (title → /regles/astromancie)` |
| Athlétisme | 2 | **Compétence** — `dynamic_data/skills.csv:Slug=athletisme`<br>**Talent** — `dynamic_data/talents.csv:Slug=athletisme` |
| Attaques multiples | 2 | **Page statique** — `pages/regles/combat/attaque/multiples.vue (title → /regles/combat/attaque/multiples)`<br>**Talent** — `dynamic_data/talents.csv:Slug=attaques-multiples` |
| Barde | 2 | **Accessoire de monture** — `assets/data/items/mount_accessories.json:barde`<br>**Spécialisation** — `dynamic_data/specializations.csv:Slug=barde` |
| Charge | 2 | **Statistique** — `dynamic_data/statistics.csv:Slug=charge`<br>**Talent** — `dynamic_data/talents.csv:Slug=charge` |
| Chariot | 2 | **Signe (pentacle)** — `assets/data/pentacle.json:sign=Chariot`<br>**Véhicule terrestre** — `assets/data/items/vehicles_land.json:chariot` |
| Connaissance | 2 | **Compétence** — `dynamic_data/skills.csv:Slug=connaissance`<br>**Talent** — `dynamic_data/talents.csv:Slug=connaissance` |
| Diplomatie | 2 | **Compétence** — `dynamic_data/skills.csv:Slug=diplomatie`<br>**Talent** — `dynamic_data/talents.csv:Slug=diplomatie` |
| Discipline | 2 | **Compétence** — `dynamic_data/skills.csv:Slug=discipline`<br>**Talent** — `dynamic_data/talents.csv:Slug=discipline` |
| Entraînement militaire | 2 | **Aptitude** — `dynamic_data/features.csv:Key=Hobgobelin_EntrainementMilitaire`<br>**Doctrine** — `dynamic_data/doctrines.csv:Key=Soldat_EntrainementMilitaire` |
| Esquive | 2 | **Page statique** — `pages/regles/combat/attaque/esquive.vue (title → /regles/combat/attaque/esquive)`<br>**Statistique** — `dynamic_data/statistics.csv:Slug=esquive` |
| Exaltation | 2 | **Doctrine** — `dynamic_data/doctrines.csv:Key=Barde_Exaltation`<br>**Pouvoir** — `dynamic_data/spells.csv:Slug=exaltation` |
| Expertise | 2 | **Effet de pouvoir** — `dynamic_data/spell_effects.csv:Key=Exaltation_SkillEmpowerment`<br>**Talent** — `dynamic_data/talents.csv:Slug=expertise` |
| Fascination | 2 | **Doctrine** — `dynamic_data/doctrines.csv:Key=Troubadour_Fascination`<br>**Pouvoir** — `dynamic_data/spells.csv:Slug=fascination` |
| Feu | 2 | **Page statique** — `pages/regles/domaines/animisme/feu.vue (title → /regles/domaines/animisme/feu)`<br>**Élément (pentacle)** — `assets/data/pentacle.json:element=Feu` |
| Focus | 2 | **Effet de pouvoir** — `dynamic_data/spell_effects.csv:Key=AffiniteMinerale_StoneskinF`<br>**Talent** — `dynamic_data/talents.csv:Slug=focus` |
| Furtivité | 2 | **Compétence** — `dynamic_data/skills.csv:Slug=furtivite`<br>**Talent** — `dynamic_data/talents.csv:Slug=furtivite` |
| Harsème | 2 | **Langue** — `dynamic_data/languages.csv:Slug=harseme`<br>**Lignage** — `dynamic_data/lineages.csv:Slug=harseme` |
| Herboristerie | 2 | **Page statique** — `pages/regles/herboristerie/index.vue (title → /regles/herboristerie)`<br>**Talent** — `dynamic_data/talents.csv:Slug=herboristerie` |
| Infusions magiques | 2 | **Page statique** — `pages/regles/annexes/infusions-magiques.vue (title → /regles/annexes/infusions-magiques)`<br>**Talent** — `dynamic_data/talents.csv:Slug=infusions-magiques` |
| Initiative | 2 | **Page statique** — `pages/regles/combat/deroulement/initiative.vue (title → /regles/combat/deroulement/initiative)`<br>**Statistique** — `dynamic_data/statistics.csv:Slug=initiative` |
| Intuition | 2 | **Compétence** — `dynamic_data/skills.csv:Slug=intuition`<br>**Talent** — `dynamic_data/talents.csv:Slug=intuition` |
| Investigation | 2 | **Compétence** — `dynamic_data/skills.csv:Slug=investigation`<br>**Talent** — `dynamic_data/talents.csv:Slug=investigation` |
| Invocations mystérieuses | 2 | **Aptitude** — `dynamic_data/features.csv:Key=Conjurateur_InvocationsMysterieuses`<br>**Page statique** — `pages/regles/annexes/invocations-mysterieuses.vue (title → /regles/annexes/invocations-mysterieuses)` |
| Linguistique | 2 | **Compétence** — `dynamic_data/skills.csv:Slug=linguistique`<br>**Talent** — `dynamic_data/talents.csv:Slug=linguistique` |
| Lumière | 2 | **Page statique** — `pages/regles/domaines/divins/lumiere.vue (title → /regles/domaines/divins/lumiere)`<br>**Pouvoir** — `dynamic_data/spells.csv:Slug=lumiere` |
| Lyre | 2 | **Outil** — `assets/data/items/tools.json:lyre`<br>**Signe (pentacle)** — `assets/data/pentacle.json:sign=Lyre` |
| Masse | 2 | **Arme** — `assets/data/items/weapons.json:masse`<br>**Objet général** — `assets/data/items/general.json:masse` |
| Matérialisation | 2 | **Aptitude** — `dynamic_data/features.csv:Key=Ensorceleur_Materialisation`<br>**Pouvoir** — `dynamic_data/spells.csv:Slug=materialisation` |
| Médecine | 2 | **Compétence** — `dynamic_data/skills.csv:Slug=medecine`<br>**Talent** — `dynamic_data/talents.csv:Slug=medecine` |
| Mêlée | 2 | **Compétence** — `dynamic_data/skills.csv:Slug=melee`<br>**Talent** — `dynamic_data/talents.csv:Slug=melee` |
| Objet | 2 | **Activité** — `assets/data/activities.json:/regles/combat/activites/objet`<br>**Effet de pouvoir** — `dynamic_data/spell_effects.csv:Key=Localisation_LocateObject` |
| Occultisme | 2 | **Compétence** — `dynamic_data/skills.csv:Slug=occultisme`<br>**Talent** — `dynamic_data/talents.csv:Slug=occultisme` |
| Orientation | 2 | **Compétence** — `dynamic_data/skills.csv:Slug=orientation`<br>**Talent** — `dynamic_data/talents.csv:Slug=orientation` |
| Orrinique | 2 | **Langue** — `dynamic_data/languages.csv:Slug=orrinique`<br>**Script** — `dynamic_data/scripts.csv:Slug=orrinique` |
| Perception | 2 | **Compétence** — `dynamic_data/skills.csv:Slug=perception`<br>**Talent** — `dynamic_data/talents.csv:Slug=perception` |
| Poulpe | 2 | **Effet de pouvoir** — `dynamic_data/spell_effects.csv:Key=Poulpe`<br>**Pouvoir** — `dynamic_data/spells.csv:Slug=poulpe` |
| Protection | 2 | **Effet de pouvoir** — `dynamic_data/spell_effects.csv:Key=Carapace_Resistance`<br>**Talent** — `dynamic_data/talents.csv:Slug=protection` |
| Représentation | 2 | **Compétence** — `dynamic_data/skills.csv:Slug=representation`<br>**Talent** — `dynamic_data/talents.csv:Slug=representation` |
| Roublardise | 2 | **Compétence** — `dynamic_data/skills.csv:Slug=roublardise`<br>**Talent** — `dynamic_data/talents.csv:Slug=roublardise` |
| Serviteur | 2 | **Effet de pouvoir** — `dynamic_data/spell_effects.csv:Key=MainMagique_UnseenServant`<br>**Pouvoir** — `dynamic_data/spells.csv:Slug=serviteur` |
| Skame | 2 | **Langue** — `dynamic_data/languages.csv:Slug=skame`<br>**Lignage** — `dynamic_data/lineages.csv:Slug=skame` |
| Survie | 2 | **Compétence** — `dynamic_data/skills.csv:Slug=survie`<br>**Talent** — `dynamic_data/talents.csv:Slug=survie` |
| Séduction | 2 | **Effet de pouvoir** — `dynamic_data/spell_effects.csv:Key=SeductionCollective_FastFriends`<br>**Pouvoir** — `dynamic_data/spells.csv:Slug=seduction` |
| Terre | 2 | **Page statique** — `pages/regles/domaines/animisme/terre.vue (title → /regles/domaines/animisme/terre)`<br>**Élément (pentacle)** — `assets/data/pentacle.json:element=Terre` |
| Tromperie | 2 | **Compétence** — `dynamic_data/skills.csv:Slug=tromperie`<br>**Talent** — `dynamic_data/talents.csv:Slug=tromperie` |

### Doublons intra-type

Plusieurs entités de la même catégorie partagent le même nom (ex. plusieurs aptitudes « Vision nocturne »).

| Nom | Occurrences | Utilisations |
| --- | ---: | --- |
| Vision nocturne | 10 | **Aptitude** — `dynamic_data/features.csv:Key=Dhampir_VisionNocturne`<br>**Aptitude** — `dynamic_data/features.csv:Key=Elfe_Lunaire_VisionNocturne`<br>**Aptitude** — `dynamic_data/features.csv:Key=Elfe_Sombre_VisionNocturne`<br>**Aptitude** — `dynamic_data/features.csv:Key=Gardien_VisionNocturne`<br>**Aptitude** — `dynamic_data/features.csv:Key=Gnome_VisionNocturne`<br>**Aptitude** — `dynamic_data/features.csv:Key=Gobelin_VisionNocturne`<br>**Aptitude** — `dynamic_data/features.csv:Key=Kobold_VisionNocturne`<br>**Aptitude** — `dynamic_data/features.csv:Key=Nain_VisionNocturne`<br>**Aptitude** — `dynamic_data/features.csv:Key=Nakkarit_VisionNocturne`<br>**Aptitude** — `dynamic_data/features.csv:Key=Spriggan_VisionNocturne` |
| Apprentissage accéléré | 4 | **Aptitude** — `dynamic_data/features.csv:Key=DemiElfe_ApprentissageAccelere`<br>**Aptitude** — `dynamic_data/features.csv:Key=DemiOrque_ApprentissageAccelere`<br>**Aptitude** — `dynamic_data/features.csv:Key=Humain_ApprentissageAccelere`<br>**Aptitude** — `dynamic_data/features.csv:Key=SangDragon_ApprentissageAccelere` |
| Attaque élémentaire | 4 | **Aptitude** — `dynamic_data/features.csv:Key=Augure_AttaqueElementaire`<br>**Aptitude** — `dynamic_data/features.csv:Key=Catalyste_AttaqueElementaire`<br>**Aptitude** — `dynamic_data/features.csv:Key=Elemancien_AttaqueElementaire`<br>**Aptitude** — `dynamic_data/features.csv:Key=Haruspice_AttaqueElementaire` |
| Fée | 4 | **Aptitude** — `dynamic_data/features.csv:Key=FirBolg_Fee`<br>**Aptitude** — `dynamic_data/features.csv:Key=Nemedien_Fee`<br>**Aptitude** — `dynamic_data/features.csv:Key=Satyre_Fee`<br>**Aptitude** — `dynamic_data/features.csv:Key=Spriggan_Fee` |
| Sensibilité solaire | 4 | **Aptitude** — `dynamic_data/features.csv:Key=Dhampir_SensibiliteSolaire`<br>**Aptitude** — `dynamic_data/features.csv:Key=Elfe_Sombre_SensibiliteSolaire`<br>**Aptitude** — `dynamic_data/features.csv:Key=Kobold_SensibiliteSolaire`<br>**Aptitude** — `dynamic_data/features.csv:Key=Nakkarit_SensibiliteSolaire` |
| Élémentaire | 4 | **Aptitude** — `dynamic_data/features.csv:Key=Gnome_Elementaire`<br>**Aptitude** — `dynamic_data/features.csv:Key=Ondin_Elementaire`<br>**Aptitude** — `dynamic_data/features.csv:Key=Salamandre_Elementaire`<br>**Aptitude** — `dynamic_data/features.csv:Key=Sylphe_Elementaire` |
| Flamme éternelle | 3 | **Effet de pouvoir** — `dynamic_data/spell_effects.csv:Key=LueurLunaire_ContinualFlame`<br>**Effet de pouvoir** — `dynamic_data/spell_effects.csv:Key=Lumiere_ContinualFlame`<br>**Effet de pouvoir** — `dynamic_data/spell_effects.csv:Key=Luminescence_ContinualFlame` |
| Forte carrure | 3 | **Aptitude** — `dynamic_data/features.csv:Key=FirBolg_ForteCarrure`<br>**Aptitude** — `dynamic_data/features.csv:Key=Ogrillon_ForteCarrure`<br>**Aptitude** — `dynamic_data/features.csv:Key=Orque_ForteCarrure` |
| Réparation | 3 | **Effet de pouvoir** — `dynamic_data/spell_effects.csv:Key=ArtsDruidiques_Mending`<br>**Effet de pouvoir** — `dynamic_data/spell_effects.csv:Key=Prestidigitation_Mending`<br>**Effet de pouvoir** — `dynamic_data/spell_effects.csv:Key=Thaumaturgie_Mending` |
| Versatilité | 3 | **Aptitude** — `dynamic_data/features.csv:Key=DemiElfe_Versatilite`<br>**Aptitude** — `dynamic_data/features.csv:Key=DemiOrque_Versatilite`<br>**Aptitude** — `dynamic_data/features.csv:Key=Humain_Versatilite` |
| Ami des bêtes | 2 | **Aptitude** — `dynamic_data/features.csv:Key=FirBolg_AmiDesBetes`<br>**Aptitude** — `dynamic_data/features.csv:Key=Ogrillon_AmiDesBetes` |
| Attaque | 2 | **Page statique** — `pages/regles/equipement/armes/attaque.vue (title → /regles/equipement/armes/attaque)`<br>**Page statique** — `pages/regles/magie/effets/attaque.vue (title → /regles/magie/effets/attaque)` |
| Esprit éveillé | 2 | **Aptitude** — `dynamic_data/features.csv:Key=Elfe_EspritEveille`<br>**Aptitude** — `dynamic_data/features.csv:Key=Nemedien_EspritEveille` |
| Exploits | 2 | **Aptitude** — `dynamic_data/features.csv:Key=Brigand_Exploits`<br>**Aptitude** — `dynamic_data/features.csv:Key=Flibustier_Exploits` |
| Fourrure épaisse | 2 | **Aptitude** — `dynamic_data/features.csv:Key=Harseme_FourrureEpaisse`<br>**Aptitude** — `dynamic_data/features.csv:Key=Skame_FourrureEpaisse` |
| Héritage orque | 2 | **Aptitude** — `dynamic_data/features.csv:Key=DemiOrque_HeritageOrque`<br>**Aptitude** — `dynamic_data/features.csv:Key=Ogrillon_HeritageOrque` |
| Morsure | 2 | **Aptitude** — `dynamic_data/features.csv:Key=Harseme_Morsure`<br>**Aptitude** — `dynamic_data/features.csv:Key=Skame_Morsure` |
| Mort | 2 | **Page statique** — `pages/regles/combat/conditions/mort.vue (title → /regles/combat/conditions/mort)`<br>**Page statique** — `pages/regles/domaines/divins/mort.vue (title → /regles/domaines/divins/mort)` |
| Niveau | 2 | **Page statique** — `pages/regles/magie/pouvoirs/niveau.vue (title → /regles/magie/pouvoirs/niveau)`<br>**Page statique** — `pages/regles/personnages/progression/niveau.vue (title → /regles/personnages/progression/niveau)` |
| Négociateur | 2 | **Aptitude** — `dynamic_data/features.csv:Key=Marchand_Negociateur`<br>**Aptitude** — `dynamic_data/features.csv:Key=Sarne_Negociateur` |
| Petit géant | 2 | **Aptitude** — `dynamic_data/features.csv:Key=Gobelours_PetitGeant`<br>**Aptitude** — `dynamic_data/features.csv:Key=Goliath_PetitGeant` |
| Pouvoir divin | 2 | **Aptitude** — `dynamic_data/features.csv:Key=Champion_PouvoirDivin`<br>**Aptitude** — `dynamic_data/features.csv:Key=Clerc_PouvoirDivin` |
| Sang-froid | 2 | **Aptitude** — `dynamic_data/features.csv:Key=MaitreDArmes_SangFroid`<br>**Aptitude** — `dynamic_data/features.csv:Key=Nakkarit_SangFroid` |
| Serment sacré | 2 | **Aptitude** — `dynamic_data/features.csv:Key=Inquisiteur_SermentSacre`<br>**Aptitude** — `dynamic_data/features.csv:Key=Paladin_SermentSacre` |
| Suggestion | 2 | **Effet de pouvoir** — `dynamic_data/spell_effects.csv:Key=SeductionCollective_MassSuggestion1`<br>**Effet de pouvoir** — `dynamic_data/spell_effects.csv:Key=Seduction_Suggestion` |
| Transe | 2 | **Aptitude** — `dynamic_data/features.csv:Key=Elfe_Transe`<br>**Aptitude** — `dynamic_data/features.csv:Key=Nemedien_Transe` |


---

_Généré automatiquement — 1599 entités, 80 noms en conflit._
