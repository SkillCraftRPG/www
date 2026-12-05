<template>
  <ClientOnly>
    <h2 class="h3">Liste des pouvoirs</h2>
    <div class="row">
      <div class="mb-4" :class="classes">
        <SearchInput :model-value="search" @update:model-value="setQuery('search', $event)" />
      </div>
      <div v-if="categories.length" class="mb-4" :class="classes">
        <SpellCategoryMultiSelect
          v-if="categorySelection.isMultiple"
          :categories="categories"
          :model-value="categorySelection.keys"
          @update:model-value="selectCategories"
        />
        <SpellCategorySelect
          v-else
          :categories="categories"
          :label="isAstromancy ? 'Cercle de magie' : undefined"
          :model-value="category?.key ?? ''"
          :placeholder="isAstromancy ? 'Tous' : 'Toutes'"
          @update:model-value="selectCategory"
        />
      </div>
      <div v-if="subCategories.length" class="mb-4" :class="classes">
        <SpellCategoryMultiSelect
          v-if="subCategorySelection.isMultiple"
          :categories="subCategories"
          id="sub-category"
          label="Sous-catégorie"
          :model-value="subCategorySelection.keys"
          @update:model-value="setQuery('subcategory', $event.join(','))"
        />
        <SpellCategorySelect
          v-else
          :categories="subCategories"
          id="sub-category"
          label="Sous-catégorie"
          :model-value="subCategory?.key ?? ''"
          placeholder="Toutes"
          @update:model-value="setQuery('subcategory', $event)"
        />
      </div>
      <div v-if="isAstromancy" class="mb-4" :class="classes">
        <SpellAstrologicalSignSelect :model-value="astrologicalSign" placeholder="Tous" @update:model-value="setQuery('sign', $event)" />
      </div>
      <div class="mb-4 ms-auto" :class="classes">
        <ListMode :model-value="mode" @update:model-value="setMode" />
      </div>
    </div>
    <template v-for="group in groups" :key="group.tier">
      <h3 class="h5">Pouvoirs de tiers {{ group.tier }}</h3>
      <div v-if="mode === 'grid'" class="row">
        <div v-for="spell in group.spells" :key="spell.id" class="col-xs-12 col-sm-6 col-md-4 mb-4">
          <SpellCard :category="spell.category" :signs="isAstromancy" :spell="spell" class="d-flex flex-column h-100" />
        </div>
      </div>
      <table v-else-if="mode === 'list'" class="table table-striped text-center">
        <thead>
          <tr>
            <th scope="col" class="w-25">Nom</th>
            <th scope="col" class="w-twelfth">Catégorie</th>
            <th scope="col" class="w-two-thirds">Résumé</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="spell in group.spells" :key="spell.id">
            <td>
              <NuxtLink :to="`/regles/magie/pouvoirs/${spell.slug}`">{{ spell.name }}</NuxtLink>
            </td>
            <td>
              <template v-if="spell.category">{{ spell.category.name }}</template>
              <span v-else class="text-muted">{{ "—" }}</span>
            </td>
            <td>
              <template v-if="spell.summary">{{ spell.summary }}</template>
              <span v-else class="text-muted">{{ "—" }}</span>
            </td>
          </tr>
        </tbody>
      </table>
    </template>
  </ClientOnly>
</template>

<script setup lang="ts">
import { arrayUtils } from "logitar-js";

import type { AstrologicalSign, Spell, SpellCategory } from "~/types/magic";
import { NO_SPELL_CATEGORY, SPELL_CATEGORIES } from "~/types/magic";

type CategorizedSpell = Spell & {
  category?: SpellCategory;
};
type CategorySelection = {
  isMultiple: boolean;
  keys: string[];
  selected: SpellCategory[];
  isNoneSelected: boolean;
  single?: SpellCategory;
};
type SpellGroup = {
  tier: number;
  spells: CategorizedSpell[];
};

const { mode, setMode } = useListMode();
const { orderBy } = arrayUtils;

const props = defineProps<{
  items: Spell[];
  scope?: string;
}>();

const isAstromancy = computed<boolean>(() => {
  switch (props.scope) {
    case SPELL_CATEGORIES.Abjuration:
    case SPELL_CATEGORIES.Astromancy:
    case SPELL_CATEGORIES.Conjuration:
    case SPELL_CATEGORIES.Divination:
    case SPELL_CATEGORIES.Enchantment:
    case SPELL_CATEGORIES.Transmutation:
      return true;
  }
  return false;
});

const search = computed<string>(() => getQuery("search").trim().toLocaleLowerCase());
const astrologicalSign = computed<string>(() => getQuery("sign"));

const categories = computed<SpellCategory[]>(() => {
  const map = new Map<string, SpellCategory>();
  props.items.forEach((spell) => {
    spell.categories.forEach((category) => register(category, map));
  });
  const categories: SpellCategory[] = [];
  for (const category of map.values()) {
    if (category.parent) {
      const parent: SpellCategory | undefined = map.get(category.parent.id);
      if (parent) {
        parent.children.push(category);
      }
    }
    if (category.parent?.id === props.scope) {
      categories.push(category);
    }
  }
  return orderBy(categories, "key");
});
function register(category: SpellCategory, map: Map<string, SpellCategory>): void {
  map.set(category.id, category);
  if (category.parent) {
    register(category.parent, map);
  }
}
function isKeySelected(keys: string[], key: string): boolean {
  return keys.some((selectedKey) => selectedKey.toLocaleLowerCase() === key.toLocaleLowerCase());
}
function getCategorySelection(queryName: string, availableCategories: SpellCategory[], parentId: string | undefined): CategorySelection {
  const isMultiple: boolean = parentId === SPELL_CATEGORIES.Animism;
  const keys: string[] = getQuery(queryName)
    .split(",")
    .map((key) => key.trim())
    .filter((key) => key.length > 0)
    .slice(0, isMultiple ? undefined : 1);
  const selected: SpellCategory[] = availableCategories.filter((item) => isKeySelected(keys, item.key));
  const isNoneSelected: boolean = isMultiple && isKeySelected(keys, NO_SPELL_CATEGORY);
  const single: SpellCategory | undefined = selected.length === 1 && !isNoneSelected ? selected[0] : undefined;
  return { isMultiple, keys, selected, isNoneSelected, single };
}
const categorySelection = computed<CategorySelection>(() => getCategorySelection("category", categories.value, props.scope));
const category = computed<SpellCategory | undefined>(() => categorySelection.value.single);
const subCategories = computed<SpellCategory[]>(() => orderBy(category.value?.children ?? [], "key"));
const subCategorySelection = computed<CategorySelection>(() => getCategorySelection("subcategory", subCategories.value, category.value?.id));
const subCategory = computed<SpellCategory | undefined>(() => subCategorySelection.value.single);

const classes = computed<string[]>(() => {
  const classes: string[] = ["col-xs-12", "col-sm-6"];
  if (isAstromancy.value || categories.value.length) {
    classes.push("col-md-4");
  }
  if ((isAstromancy.value && categories.value.length) || (categories.value.length && subCategories.value.length)) {
    classes.push("col-lg-3");
  }
  return classes;
});

const groups = computed<SpellGroup[]>(() => {
  const map = new Map<number, Spell[]>();
  props.items.forEach((spell) => {
    if (search.value && !spell.name.toLocaleLowerCase().includes(search.value) && !(spell.summary ?? "").toLocaleLowerCase().includes(search.value)) {
      return;
    }
    if (!matchesSelection(spell, categories.value, categorySelection.value) || !matchesSelection(spell, subCategories.value, subCategorySelection.value)) {
      return;
    }
    if (astrologicalSign.value && !spell.astrologicalSigns.includes(astrologicalSign.value as AstrologicalSign)) {
      return;
    }

    const parentId: string | undefined = subCategory.value?.id ?? category.value?.id ?? props.scope;
    const categorized: CategorizedSpell = categorize(spell, parentId);
    const spells: Spell[] | undefined = map.get(spell.tier);
    if (spells) {
      spells.push(categorized);
    } else {
      map.set(spell.tier, [categorized]);
    }
  });

  const groups: SpellGroup[] = [];
  for (let tier = 0; tier <= 3; tier++) {
    const spells: Spell[] = orderBy(map.get(tier) ?? [], "slug");
    if (spells.length) {
      groups.push({ tier, spells });
    }
  }
  return groups;
});
function matchesSelection(spell: Spell, availableCategories: SpellCategory[], selection: CategorySelection): boolean {
  if (!selection.selected.length && !selection.isNoneSelected) {
    return true;
  }
  const spellCategories: SpellCategory[] = availableCategories.filter((item) =>
    spell.categories.some((cat) => cat.id === item.id || cat.parent?.id === item.id),
  );
  if (!spellCategories.length) {
    return selection.isNoneSelected;
  }
  return selection.selected.some((item) => spellCategories.includes(item));
}
function categorize(spell: Spell, parentId: string | undefined): CategorizedSpell {
  const map: Map<string, SpellCategory> = new Map();
  for (const category of spell.categories) {
    let current: SpellCategory | undefined = category;
    while (current) {
      if (current.parent?.id === parentId) {
        map.set(current.id, current);
        break;
      }
      current = current.parent ?? undefined;
    }
  }
  return { ...spell, category: map.size === 1 ? [...map.values()][0] : undefined };
}

function selectCategory(value?: string): void {
  setQueries({ category: value, subcategory: undefined });
}
function selectCategories(values: string[]): void {
  setQueries({ category: values.join(","), subcategory: undefined });
}
</script>
