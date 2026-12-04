<template>
  <ClientOnly>
    <h2 class="h3">Liste des pouvoirs</h2>
    <div class="row">
      <div class="mb-4" :class="classes">
        <SearchInput :model-value="search" @update:model-value="setQuery('search', $event)" />
      </div>
      <div v-if="categories.length" class="mb-4" :class="classes">
        <SpellCategoryMultiSelect v-if="multipleCategories" :categories="categories" :model-value="categoryKeys" @update:model-value="selectCategories" />
        <SpellCategorySelect
          v-else
          :categories="categories"
          :label="isAstromancy ? 'Cercle de magie' : undefined"
          :model-value="selectedCategories[0]?.key ?? ''"
          :placeholder="isAstromancy ? 'Tous' : 'Toutes'"
          @update:model-value="selectCategory"
        />
      </div>
      <div v-if="subCategories.length" class="mb-4" :class="classes">
        <SpellCategoryMultiSelect
          v-if="isMultipleSubCategories"
          :categories="subCategories"
          id="sub-category"
          label="Sous-catégorie"
          :model-value="subCategoryKeys"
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
type SpellGroup = {
  tier: number;
  spells: CategorizedSpell[];
};

const { mode, setMode } = useListMode();
const { orderBy } = arrayUtils;

const props = defineProps<{
  items: Spell[];
  multipleCategories?: boolean;
  multipleSubCategoryParentIds?: string[];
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
function getQueryKeys(name: string, isMultiple: boolean): string[] {
  const keys: string[] = getQuery(name)
    .split(",")
    .map((key) => key.trim())
    .filter((key) => key.length > 0);
  return isMultiple ? keys : keys.slice(0, 1);
}
const categoryKeys = computed<string[]>(() => getQueryKeys("category", Boolean(props.multipleCategories)));
const subCategoryKeys = computed<string[]>(() => getQueryKeys("subcategory", isMultipleSubCategories.value));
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
const selectedCategories = computed<SpellCategory[]>(() => categories.value.filter((item) => isKeySelected(categoryKeys.value, item.key)));
const isNoCategorySelected = computed<boolean>(() => Boolean(props.multipleCategories) && isKeySelected(categoryKeys.value, NO_SPELL_CATEGORY));
const isCategoryFiltered = computed<boolean>(() => selectedCategories.value.length > 0 || isNoCategorySelected.value);
const category = computed<SpellCategory | undefined>(() =>
  selectedCategories.value.length === 1 && !isNoCategorySelected.value ? selectedCategories.value[0] : undefined,
);
const isMultipleSubCategories = computed<boolean>(() => Boolean(category.value && props.multipleSubCategoryParentIds?.includes(category.value.id)));
const subCategories = computed<SpellCategory[]>(() => orderBy(category.value?.children ?? [], "key"));
const selectedSubCategories = computed<SpellCategory[]>(() => subCategories.value.filter((item) => isKeySelected(subCategoryKeys.value, item.key)));
const isNoSubCategorySelected = computed<boolean>(
  () => isMultipleSubCategories.value && subCategories.value.length > 0 && isKeySelected(subCategoryKeys.value, NO_SPELL_CATEGORY),
);
const isSubCategoryFiltered = computed<boolean>(() => selectedSubCategories.value.length > 0 || isNoSubCategorySelected.value);
const subCategory = computed<SpellCategory | undefined>(() =>
  selectedSubCategories.value.length === 1 && !isNoSubCategorySelected.value ? selectedSubCategories.value[0] : undefined,
);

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
    if (isCategoryFiltered.value && !matchesCategories(spell, categories.value, selectedCategories.value, isNoCategorySelected.value)) {
      return;
    }
    if (isSubCategoryFiltered.value && !matchesCategories(spell, subCategories.value, selectedSubCategories.value, isNoSubCategorySelected.value)) {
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
function matchesCategories(spell: Spell, availableCategories: SpellCategory[], selected: SpellCategory[], isNoneSelected: boolean): boolean {
  const spellCategories: SpellCategory[] = availableCategories.filter((item) =>
    spell.categories.some((cat) => cat.id === item.id || cat.parent?.id === item.id),
  );
  if (!spellCategories.length) {
    return isNoneSelected;
  }
  return selected.some((item) => spellCategories.includes(item));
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
