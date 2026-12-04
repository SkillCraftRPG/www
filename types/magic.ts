import type { Aggregate } from "./api";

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

export const NO_SPELL_CATEGORY = "aucune";

export const SPELL_CATEGORIES = {
  Abjuration: "b9399240-ec40-47c9-b709-8f515f7984e6",
  Animism: "ffed3a54-a461-4135-934c-7e4859d08e72",
  Astromancy: "1101ee27-ddf6-4be3-b7e8-e5673dd8aed0",
  Conjuration: "962a99ed-bc33-4eb1-8f0e-f21363d08ac5",
  Divination: "69ac2700-0c05-4b85-81d5-8077ca6de3bc",
  Divine: "d86fed43-66fa-4a52-9d83-a878196b83a8",
  Elementalism: "5cb39d5d-e826-456f-946a-408a007857fb",
  Enchantment: "9bfed560-3230-456d-aa5b-1efe1e5ce24a",
  Illusion: "a9afcc4b-9206-4964-8b97-052e6deda17f",
  MagicalTinkering: "f73dae6b-0081-4520-a5cf-6391b76f7538",
  Transmutation: "59a3b5eb-79c7-46fc-b702-60a978307b46",
} as const;
