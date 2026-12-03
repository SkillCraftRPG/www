import type { MagicCircle, Spell } from "~/types/magic";
import { SPELL_CATEGORIES } from "~/types/magic";

export default function (spell: Spell): MagicCircle | undefined {
  const circles: Set<MagicCircle> = new Set();
  spell.categories.forEach((category) => {
    switch (category.id) {
      case SPELL_CATEGORIES.Abjuration:
        circles.add("Abjuration");
        break;
      case SPELL_CATEGORIES.Conjuration:
        circles.add("Conjuration");
        break;
      case SPELL_CATEGORIES.Divination:
        circles.add("Divination");
        break;
      case SPELL_CATEGORIES.Enchantment:
        circles.add("Enchantment");
        break;
      case SPELL_CATEGORIES.Transmutation:
        circles.add("Transmutation");
        break;
    }
  });
  return circles.size === 1 ? [...circles][0] : undefined;
}
