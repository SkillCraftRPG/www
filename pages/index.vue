<template>
  <main class="container flex-grow-1 d-flex flex-column">
    <div class="row flex-grow-1 align-items-center mx-0">
      <div class="col jumbotron mb-0">
        <div class="text-center">
          <h1 class="display-4">{{ title }}</h1>
          <p class="lead">Un jeu de rôle sur table simple, évolutif et personnalisable, où votre imagination est la seule limite.</p>
        </div>
        <hr class="my-4" />
        <div class="row justify-content-center">
          <p>
            Le jeu de rôle SkillCraft est un jeu permettant à ses joueurs d’incarner des personnages et de raconter une histoire. Un des joueurs prend le rôle
            du
            <span class="fw-bold text-primary">maître de jeu</span> : celui applique les règles et fait réagir l’univers aux actions des personnages. Les autres
            joueurs contrôlent un personnage et dictent les paroles et gestes de celui-ci.
          </p>
          <p>
            SkillCraft se veut avant tout un jeu <span class="fw-bold text-primary">simple</span>, <span class="fw-bold text-primary">évolutif</span> et
            <span class="fw-bold text-primary">personnalisable</span>. En effet, il laisse beaucoup de liberté aux joueurs et à l’interprétation du maître de
            jeu et ne se concentre que sur les règles de base. Au cours de leurs aventures, les personnages subiront une évolution et deviendront de plus en
            plus puissants. Enfin, le jeu ne se limite pas qu’aux histoires médiévales fantastiques. La séparation des règles permet autant de jouer dans un
            univers merveilleux (par exemple, l’utopie de l’Atlantide) que dans la brutale réalité du monde d’aujourd’hui, ou même dans un univers futuriste de
            science-fiction.
          </p>
          <p>
            Le nom du jeu se décompose en deux termes : « Skill » et « Craft ». Ceux-ci font allusion aux <span class="fw-bold text-primary">compétences</span>,
            qui sont au cœur du système de résolution d’actions, ainsi qu’à l’<span class="fw-bold text-primary">artisanat</span> dont le joueur devra faire
            preuve afin de monter son personnage de toutes pièces. Ainsi, de nombreux choix lui seront proposés tout au long de la progression de son personnage
            et très peu d’éléments de progression lui seront imposés.
          </p>
          <div class="row g-3 justify-content-center">
            <div class="col-12 col-md-6">
              <NuxtLink
                to="/regles"
                class="card clickable d-flex flex-column align-items-center justify-content-center gap-3 p-3 mx-auto text-decoration-none shadow-sm rounded-3"
                style="height: 192px"
              >
                <img src="@/assets/img/logo.png" :alt="`${$t('brand')} Logo`" height="96" class="w-auto" />
                <span class="fs-5 text-primary fw-normal">Règles</span>
              </NuxtLink>
            </div>
          </div>
        </div>
      </div>
    </div>
  </main>
</template>

<script setup lang="ts">
const title: string = "SkillCraft";

useHead({
  bodyAttrs: {
    class: "home",
  },
});

useSeo({
  title,
  description: "SkillCraft est un jeu de rôle sur table original fusionnant stratégie, narration et liberté créative. Créez, explorez, jouez.",
});
</script>

<style>
.home {
  background-image: url("~/assets/img/home.jpg");
  background-position: center;
  background-repeat: no-repeat;
  background-size: cover;
  background-attachment: fixed;
}
</style>

<style scoped>
.jumbotron {
  padding: 2rem 1rem;
  margin-bottom: 2rem;
  background-color: rgba(var(--bs-tertiary-bg-rgb), 0.9);
  backdrop-filter: blur(8px);
  box-shadow: 0 4px 24px rgba(0, 0, 0, 0.2);
  color: var(--bs-body-color);
  border-radius: 0.3rem;
}

@media (min-width: 576px) {
  .jumbotron {
    padding: 4rem 2rem;
  }
}
</style>
