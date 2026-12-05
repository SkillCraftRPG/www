<template>
  <div>
    <h2 class="h3">Compétence</h2>
    <p>
      Cette <NuxtLink to="/regles/competences">compétence</NuxtLink> est fondamentale aux personnages ayant reçu cette éducation. Au moment de leur
      <NuxtLink to="/regles/personnages/creation">création</NuxtLink>, ils doivent être <NuxtLink to="/regles/competences/formation">formés</NuxtLink> pour
      celle-ci.
    </p>
    <SkillCard class="mb-4" :skill="skill" />
  </div>
</template>

<script setup lang="ts">
import type { Skill } from "~/types/game";

defineProps<{
  skill: Skill;
}>();
</script>
