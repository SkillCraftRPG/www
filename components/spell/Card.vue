<template>
  <LinkCard :title="spell.name" :to="`/regles/magie/pouvoirs/${spell.slug}`">
    <template v-if="category" #subtitle-override>
      <h3 class="card-subtitle h6 mb-2 text-body-secondary"><font-awesome-icon icon="fas fa-tag" />&nbsp;{{ category.name }}</h3>
    </template>
    <div v-if="hasText">
      <div v-if="spell.summary">{{ spell.summary }}</div>
      <div v-if="signs.length" class="d-flex flex-wrap column-gap-2">
        <div v-for="(sign, index) in signs" :key="index">
          <IconSign :sign="sign.value" />&nbsp;<span class="text-nowrap">{{ sign.text }}</span>
        </div>
      </div>
    </div>
  </LinkCard>
</template>

<script setup lang="ts">
import { arrayUtils, parsingUtils } from "logitar-js";

import type { AstrologicalSign, Spell, SpellCategory } from "~/types/magic";

const { orderBy } = arrayUtils;
const { parseBoolean } = parsingUtils;

const props = defineProps<{
  category?: SpellCategory;
  signs?: boolean | string;
  spell: Spell;
}>();

type Sign = {
  sort: string;
  text: string;
  value: AstrologicalSign;
};
const signs = computed<Sign[]>(() =>
  parseBoolean(props.signs)
    ? orderBy(
        props.spell.astrologicalSigns.map((value) => {
          const text: string = $t(`astrologicalSign.options.${value}`);
          return { sort: unaccent(text), text, value };
        }),
        "sort",
      )
    : [],
);

const hasText = computed<boolean>(() => Boolean(props.spell.summary || props.spell.astrologicalSigns.length));
//const showSigns = computed<boolean>(() => Boolean( && props.spell.astrologicalSigns.length));
</script>
