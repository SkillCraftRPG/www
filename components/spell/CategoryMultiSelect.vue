<template>
  <div class="dropdown form-floating">
    <button aria-expanded="false" class="form-select text-start text-truncate" data-bs-auto-close="outside" data-bs-toggle="dropdown" :id="id" type="button">
      {{ selectedText }}
    </button>
    <label :for="id">{{ label }}</label>
    <ul class="dropdown-menu w-100" :aria-labelledby="id">
      <li v-for="option in options" :key="option.value" class="dropdown-item">
        <TarCheckbox
          class="mb-0"
          :id="`${id}-${option.value}`"
          :label="option.text"
          :model-value="modelValue.includes(option.value)"
          @update:model-value="toggle(option.value, $event)"
        />
      </li>
    </ul>
  </div>
</template>

<script setup lang="ts">
import { arrayUtils } from "logitar-js";

import type { SpellCategory } from "~/types/magic";
import { NO_SPELL_CATEGORY } from "~/types/magic";

type CategoryOption = {
  text: string;
  value: string;
  sort: string;
};

const { orderBy } = arrayUtils;

const props = withDefaults(
  defineProps<{
    categories?: SpellCategory[];
    id?: string;
    label?: string;
    modelValue?: string[];
    noneText?: string;
    placeholder?: string;
  }>(),
  {
    categories: () => [],
    id: "category",
    label: "Catégorie",
    modelValue: () => [],
    noneText: "Aucune",
    placeholder: "Toutes",
  },
);

const options = computed<CategoryOption[]>(() => [
  { text: props.noneText, value: NO_SPELL_CATEGORY, sort: "" },
  ...orderBy(
    props.categories.map(({ key, name }) => ({ text: name, value: key, sort: unaccent(name) })),
    "sort",
  ),
]);

const selectedText = computed<string>(() => {
  const selected: CategoryOption[] = options.value.filter((option) => props.modelValue.includes(option.value));
  return selected.length ? selected.map((option) => option.text).join(", ") : props.placeholder;
});

const emit = defineEmits<{
  (e: "update:model-value", value: string[]): void;
}>();

function toggle(value: string, isChecked: boolean): void {
  const values: string[] = props.modelValue.filter((item) => item !== value);
  if (isChecked) {
    values.push(value);
  }
  emit("update:model-value", values);
}
</script>
