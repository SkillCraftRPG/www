<template>
  <main class="container">
    <h1>{{ title }}</h1>
    <RulesBreadcrumb :active="title" :parent="parent" />
    <p>
      Un personnage portant une <NuxtLink to="/regles/equipement/armures">armure</NuxtLink> ou un
      <NuxtLink to="/regles/equipement/boucliers">bouclier</NuxtLink> en bon état se voit conférer un bonus à la
      <NuxtLink to="/regles/combat/attaque/defense">Défense</NuxtLink>. Ce bonus est indiqué dans la colonne <i>Défense</i> de chaque objet.
    </p>
    <p>Ces points sont cumulables entre eux, c’est-à-dire qu’un personnage peut bénéficier de bonus de points de Défense de plusieurs armures et boucliers.</p>
    <p>
      Lorsque l’objet est <NuxtLink to="/regles/equipement/resistance">brisé</NuxtLink>, alors il ne confère aucun bonus de Défense. L’acte de
      <NuxtLink to="/regles/equipement/reparation">réparer</NuxtLink> l’objet restaure le bonus. Toutefois, les pénalités sont toujours présentes.
    </p>
    <p>
      Certaines situations ont un impact sur les points de Défense conférés, par exemple une
      <NuxtLink to="/regles/equipement/armures/partielles">armure partielle</NuxtLink> ou des
      <NuxtLink to="/regles/equipement/armures/multiples">armures multiples</NuxtLink>.
    </p>
  </main>
</template>

<script setup lang="ts">
import type { Breadcrumb } from "~/types/tar/breadcrumb";

const parent: Breadcrumb[] = [{ text: "Équipement", to: "/regles/equipement" }];
const title: string = "Défense";

useSeo({
  title,
  description: "Découvrez comment les armures et boucliers confèrent des points de Défense, leurs limites et les effets d’un objet brisé en combat.",
});
</script>
