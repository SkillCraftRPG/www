<template>
  <main class="container">
    <h1>{{ title }}</h1>
    <RulesBreadcrumb :active="title" :parent="parent" />
    <p>Une créature agrippée est immobilisée, elle ne peut donc pas <NuxtLink to="/regles/combat/activites/deplacement">se déplacer</NuxtLink>.</p>
    <p>La condition prend fin lorsque survient l’une des situations suivantes :</p>
    <ul>
      <li>La créature agrippée réussit à <NuxtLink to="/regles/combat/activites/echapper">s’échapper</NuxtLink>.</li>
      <li>
        La créature l’ayant agrippée la <NuxtLink to="/regles/combat/activites/lacher">lâche</NuxtLink>, volontairement ou non, ou devient
        <NuxtLink to="/regles/combat/conditions/incapable">incapable</NuxtLink>.
      </li>
      <li>La créature agrippée est déplacée à l’extérieur de la portée de la créature l’agrippant par un effet quelconque.</li>
    </ul>
  </main>
</template>

<script setup lang="ts">
import type { Breadcrumb } from "~/types/tar/breadcrumb";

const parent: Breadcrumb[] = [
  { text: "Combat", to: "/regles/combat" },
  { text: "Conditions", to: "/regles/combat/conditions" },
];
const title: string = "Agrippé";

useSeo({
  title,
  description: "Découvrez la condition Agrippé : immobilisation d’une créature, ses effets, ainsi que les différentes façons de mettre fin à cette contrainte.",
});
</script>
