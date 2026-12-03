import type { Aggregate } from "./game";

export type AstrologicalSign =
  | "Amphora"
  | "Archer"
  | "Caduceus"
  | "Capricorn"
  | "Chariot"
  | "Clock"
  | "Crab"
  | "Cradle"
  | "Eagle"
  | "Fish"
  | "Hourglass"
  | "Ladder"
  | "Lion"
  | "Lotus"
  | "Lyre"
  | "Moon"
  | "Octopus"
  | "Rooster"
  | "Saber"
  | "Scales"
  | "Scorpion"
  | "Seashell"
  | "Sickle"
  | "Tree"
  | "Turtle"
  | "Viper"
  | "Warhorse";

export type DurationUnit = "Day" | "Hour" | "Minute" | "Month " | "Round" | "Second" | "Week " | "Year";

export type MagicCircle = "Abjuration" | "Conjuration" | "Divination" | "Enchantment" | "Transmutation";

export type Spell = Aggregate & {
  slug: string;
  name: string;
  tier: number;
  metaDescription?: string | null;
  summary?: string | null;
  htmlContent?: string | null;
  astrologicalSigns: AstrologicalSign[];
  abilities: SpellAbility[];
  categories: SpellCategory[];
};

export type SpellAbility = {
  level: number;
  name?: string | null;
  casting: SpellCasting;
  duration?: SpellDuration | null;
  range?: number | null;
  components: SpellComponents;
  htmlContent?: string | null;
};

export type SpellCasting = {
  time: string;
  ritual: boolean;
};

export type SpellCategory = {
  id: string;
  key: string;
  name: string;
  parent?: SpellCategory | null;
  children: SpellCategory[];
};

export type SpellComponents = {
  focus?: string | null;
  material?: string | null;
  somatic: boolean;
  verbal: boolean;
};

export type SpellDuration = {
  value: number;
  unit: DurationUnit;
  concentration: boolean;
};

export const ASTROLOGICAL_SIGNS: AstrologicalSign[] = [
  "Amphora",
  "Archer",
  "Caduceus",
  "Capricorn",
  "Chariot",
  "Clock",
  "Crab",
  "Cradle",
  "Eagle",
  "Fish",
  "Hourglass",
  "Ladder",
  "Lion",
  "Lotus",
  "Lyre",
  "Moon",
  "Octopus",
  "Rooster",
  "Saber",
  "Scales",
  "Scorpion",
  "Seashell",
  "Sickle",
  "Tree",
  "Turtle",
  "Viper",
  "Warhorse",
];

export const MAGIC_CIRCLES: MagicCircle[] = ["Abjuration", "Conjuration", "Divination", "Enchantment", "Transmutation"];
