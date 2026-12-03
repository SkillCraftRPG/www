<template>
  <ClientOnly>
    <div class="row">
      <div class="col-xs-12 col-sm-6 mb-4">
        <SearchInput :model-value="search" @update:model-value="setQuery('search', $event)" />
      </div>
      <div class="col-xs-12 col-sm-6 mb-4 ms-auto">
        <ListMode :model-value="mode" @update:model-value="setMode" />
      </div>
    </div>
    <div v-if="mode === 'grid'" class="row">
      <div v-for="script in scripts" :key="script.id" class="col-xs-12 col-sm-6 col-md-4 col-lg-3 mb-4">
        <ScriptCard class="d-flex flex-column h-100" :script="script" />
      </div>
    </div>
    <table v-else-if="mode === 'list'" class="table table-striped text-center">
      <thead>
        <tr>
          <th scope="col" class="w-20">Système d’écriture</th>
          <th scope="col" class="w-80">Résumé</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="script in scripts" :key="script.id">
          <td>
            <NuxtLink :to="`/regles/langues/scripts/${script.slug}`">{{ script.name }}</NuxtLink>
          </td>
          <td>
            <template v-if="script.summary">{{ script.summary }}</template>
            <span v-else class="text-muted">{{ "—" }}</span>
          </td>
        </tr>
      </tbody>
    </table>
  </ClientOnly>
</template>

<script setup lang="ts">
import type { Script } from "~/types/game";

const { mode, setMode } = useListMode();

const props = defineProps<{
  items: Script[];
}>();

const search = computed<string>(() => getQuery("search").trim().toLocaleLowerCase());

const scripts = computed<Script[]>(() =>
  props.items.filter(
    (script) => !search.value || script.name.toLocaleLowerCase().includes(search.value) || (script.summary ?? "").toLocaleLowerCase().includes(search.value),
  ),
);
</script>
