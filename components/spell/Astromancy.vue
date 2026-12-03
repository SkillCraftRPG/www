<template>
  <div>
    <h2 class="h3">Astromancie</h2>
    <div class="row text-center">
      <div class="col-xs-12 col-lg-4 col-xl-3 mb-4">
        <TarCard class="h-100" title="Cercle de magie">
          <NuxtLink v-if="circle" :to="circle.to">
            <div class="circle-glyph">
              <IconCircle :circle="circle.value" />
            </div>
            {{ circle.text }}
          </NuxtLink>
        </TarCard>
      </div>
      <div class="col-xs-12 col-lg-8 col-xl-9 mb-4">
        <TarCard class="h-100" :title="$t('astrologicalSign.label', signs.length)">
          <p v-if="spell.tier === 0">
            L’acquisition de ce pouvoir par le biais du talent <NuxtLink to="/regles/talents/astrologie">Astrologie</NuxtLink> permet de transcrire gratuitement
            l’un des signes suivants ainsi que son <NuxtLink to="/regles/astromancie/signes">signe&nbsp;opposé</NuxtLink>.
          </p>
          <p v-else-if="spell.tier === 1">
            Afin de canaliser ce pouvoir, le personnage doit avoir <NuxtLink to="/regles/talents/astrologie">transcrit</NuxtLink> le signe astrologique suivant
            dans son grimoire.
          </p>
          <p v-else>
            Afin de canaliser ce pouvoir, le personnage doit avoir <NuxtLink to="/regles/talents/astrologie">transcrit</NuxtLink> tous les signes astrologiques
            suivants dans son grimoire.
          </p>
          <div class="d-flex flex-wrap justify-content-center column-gap-3">
            <NuxtLink v-for="(sign, index) in signs" :key="index" :to="`/regles/astromancie?sign=${sign.value}`">
              <IconSign :sign="sign.value" />&nbsp;{{ sign.text }}
            </NuxtLink>
          </div>
        </TarCard>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { arrayUtils } from "logitar-js";

import type { AstrologicalSign, MagicCircle, Spell } from "~/types/magic";

const { orderBy } = arrayUtils;

const props = defineProps<{
  spell: Spell;
}>();

type Circle = {
  text: string;
  to: string;
  value: MagicCircle;
};
const circle = computed<Circle | undefined>(() => {
  const value: MagicCircle | undefined = getMagicCircle(props.spell);
  if (!value) {
    return undefined;
  }
  const text: string = $t(`magic.circle.options.${value}`);
  return {
    text,
    to: `/regles/astromancie/${unaccent(text.toLocaleLowerCase("fr"))}`,
    value,
  };
});

type Sign = {
  sort: string;
  text: string;
  value: AstrologicalSign;
};
const signs = computed<Sign[]>(() =>
  orderBy(
    props.spell.astrologicalSigns.map((value) => {
      const text: string = $t(`astrologicalSign.options.${value}`);
      return { sort: unaccent(text), text, value };
    }),
    "sort",
  ),
);

// TODO(fpion): script lang => script setup

// {nom français}
</script>

<style scoped>
.circle-glyph {
  font-size: 4rem;
  line-height: 1;
  margin-bottom: 0.5rem;
}
</style>
