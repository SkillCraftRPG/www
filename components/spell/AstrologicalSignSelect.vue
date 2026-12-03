<template>
  <TarSelect
    :floating="floating"
    :id="id"
    :label="label"
    :model-value="modelValue"
    :options="options"
    :placeholder="placeholder"
    @update:model-value="$emit('update:model-value', $event)"
  />
</template>

<script setup lang="ts">
import { arrayUtils } from "logitar-js";

import type { SelectOption } from "~/types/tar/select";
import { ASTROLOGICAL_SIGNS } from "~/types/magic";

const { orderBy } = arrayUtils;

withDefaults(
  defineProps<{
    floating?: boolean | string;
    id?: string;
    label?: string;
    modelValue?: string;
    placeholder?: string;
  }>(),
  {
    floating: true,
    id: "astrological-sign",
    label: "Signe astrologique",
    placeholder: "Sélectionnez un signe astrologique",
  },
);

defineEmits<{
  (e: "update:model-value", value?: string): void;
}>();

const options = computed<SelectOption[]>(() =>
  orderBy(
    ASTROLOGICAL_SIGNS.map((value) => {
      const text: string = $t(`astrologicalSign.options.${value}`);
      return { text, value, sort: unaccent(text) };
    }),
    "sort",
  ),
);
</script>
