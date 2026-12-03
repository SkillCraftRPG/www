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
      <div v-for="caste in castes" :key="caste.id" class="col-xs-12 col-sm-6 col-md-4 col-lg-3 mb-4">
        <CasteCard class="d-flex flex-column h-100" :caste="caste" />
      </div>
    </div>
    <table v-else-if="mode === 'list'" class="table table-striped text-center">
      <thead>
        <tr>
          <th scope="col" class="w-15">Caste</th>
          <th scope="col" class="w-15">Compétence</th>
          <th scope="col" class="w-15">Richesse de départ</th>
          <th scope="col" class="w-55">Résumé</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="caste in castes" :key="caste.id">
          <td>
            <NuxtLink :to="`/regles/castes/${caste.slug}`">{{ caste.name }}</NuxtLink>
          </td>
          <td>
            <NuxtLink v-if="caste.skill" :to="`/regles/competences/${caste.skill.slug}`">{{ caste.skill.name }}</NuxtLink>
            <span v-else class="text-muted">{{ "—" }}</span>
          </td>
          <td>
            <template v-if="caste.wealthRoll">{{ caste.wealthRoll }}</template>
            <span v-else class="text-muted">{{ "—" }}</span>
          </td>
          <td>
            <template v-if="caste.summary">{{ caste.summary }}</template>
            <span v-else class="text-muted">{{ "—" }}</span>
          </td>
        </tr>
      </tbody>
    </table>
  </ClientOnly>
</template>

<script setup lang="ts">
import type { Caste } from "~/types/game";

const { mode, setMode } = useListMode();

const props = defineProps<{
  items: Caste[];
}>();

const search = computed<string>(() => getQuery("search").trim().toLocaleLowerCase());

const castes = computed<Caste[]>(() =>
  props.items.filter(
    (caste) => !search.value || caste.name.toLocaleLowerCase().includes(search.value) || (caste.summary ?? "").toLocaleLowerCase().includes(search.value),
  ),
);
</script>
