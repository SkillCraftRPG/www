import { SpellCategories } from "~/types/constants";
import type { MagicCircle, Spell } from "~/types/magic";

export default function (spell: Spell): MagicCircle | undefined {
  const circles: Set<MagicCircle> = new Set();
  spell.categories.forEach((category) => {
    switch (category.id) {
      case SpellCategories.Abjuration:
        circles.add("Abjuration");
        break;
      case SpellCategories.Invocation: // TODO(fpion): rename to Conjuration
        circles.add("Conjuration");
        break;
      case SpellCategories.Divination:
        circles.add("Divination");
        break;
      case SpellCategories.Enchantment:
        circles.add("Enchantment");
        break;
      case SpellCategories.Transmutation:
        circles.add("Transmutation");
        break;
    }
  });
  return circles.size === 1 ? [...circles][0] : undefined;
}
