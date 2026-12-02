<template>
  <div>
    <h3 v-if="title" class="h5">{{ title }}</h3>
    <div class="row mb-3">
      <div class="col-md-6 d-flex gap-2">
        <span class="fw-bold">Incantation.</span>
        <span>
          <IconAction v-if="castingTime.value === '1'" />
          <template v-else-if="castingTime.value === '2'">
            <IconAction />
            <IconAction />
          </template>
          <IconReaction v-else-if="castingTime.value === 'R'" />
          <font-awesome-icon v-else icon="fas fa-hourglass-half" />
          {{ castingTime.text }}
        </span>
        <span v-if="ability.casting.ritual"><IconRitual />&nbsp;Rituel</span>
      </div>
      <div class="col-md-6 d-flex gap-2">
        <span class="fw-bold">Composantes.</span>
        <span v-if="ability.components.somatic"><IconSomatic />&nbsp;Somatique</span>
        <span v-if="ability.components.verbal"><IconVerbal />&nbsp;Verbal</span>
      </div>
      <div class="col-md-6 d-flex gap-2">
        <span class="fw-bold">Portée.</span>
        <span><font-awesome-icon :icon="range.icon" />&nbsp;{{ range.text }}</span>
        <span v-if="range.meters"><font-awesome-icon icon="fas fa-ruler" />&nbsp;{{ range.meters }}</span>
      </div>
      <div class="col-md-6 d-flex gap-2">
        <span class="fw-bold">Durée.</span>
        <span><font-awesome-icon :icon="duration.icon" />&nbsp;{{ duration.text }}</span>
        <span v-if="duration.concentration"><IconConcentration />&nbsp;Concentration</span>
      </div>
      <div v-if="ability.components.focus" class="d-flex gap-2" :class="{ 'col-md-6': showTwoColumns }">
        <span class="fw-bold">Focus.</span>
        <span><IconFocus />&nbsp;{{ ability.components.focus }}</span>
      </div>
      <div v-if="ability.components.material" class="d-flex gap-2" :class="{ 'col-md-6': showTwoColumns }">
        <span class="fw-bold">Matériel.</span>
        <span><IconMaterial />&nbsp;{{ ability.components.material }}</span>
      </div>
    </div>
    <MarkdownContent v-if="ability.htmlContent" :text="ability.htmlContent" />
  </div>
</template>

<script setup lang="ts">
import type { SpellAbility } from "~/types/magic";

const props = defineProps<{
  ability: SpellAbility;
  title?: string | undefined;
}>();

type CastingTime = {
  text: string;
  value: string;
};
const castingTime = computed<CastingTime>(() => {
  const value: string = props.ability.casting.time.trim();
  let text: string;
  switch (value) {
    case "1":
    case "2":
      const actions: number = Number(value);
      text = [$n(actions, "integer"), $t("unit.Action", actions)].join(" ");
      break;
    case "R":
      text = "Réaction";
      break;
    case "1m":
      text = "1 minute";
      break;
    case "10m":
      text = "10 minutes";
      break;
    case "1h":
      text = "1 heure";
      break;
    case "8h":
      text = "8 heures";
      break;
    case "12h":
      text = "12 heures";
      break;
    case "24h":
      text = "24 heures";
      break;
    default:
      throw new Error(`Invalid spell casting time: ${props.ability.casting.time}`);
  }
  return { text, value };
});

type Duration = {
  icon: string;
  text: string;
  concentration: boolean;
};
const duration = computed<Duration>(() => {
  if (!props.ability.duration) {
    return { icon: "fas fa-infinity", text: "Jusqu’à dissipation", concentration: false };
  } else if (props.ability.duration.value === 0) {
    return { icon: "fas fa-burst", text: "Instantanée", concentration: false };
  } else if (props.ability.duration.value < 0) {
    throw new Error(`Invalid spell duration: ${JSON.stringify(props.ability.duration)}`);
  }
  return {
    icon: "fas fa-hourglass-half",
    text: [$n(props.ability.duration.value, "integer"), $t(`unit.${props.ability.duration.unit}`, props.ability.duration.value)].join(" "),
    concentration: props.ability.duration.concentration,
  };
});

type Range = {
  icon: string;
  text: string;
  meters?: string;
};
const range = computed<Range>(() => {
  switch (props.ability.range) {
    case undefined:
    case null:
      return { icon: "fas fa-infinity", text: "Illimitée" };
    case 0:
      return { icon: "fas fa-hat-wizard", text: "Soi" };
    case 1:
      return { icon: "fas fa-hand-point-right", text: "Toucher" };
  }
  if (props.ability.range < 0) {
    throw new Error(`Invalid spell range: ${props.ability.range}`);
  }
  const meters: number = props.ability.range * 1.5;
  return {
    icon: "far fa-square",
    text: $n(props.ability.range, "integer"),
    meters: [$n(meters, "integer"), $t("unit.Meter", Math.floor(meters))].join(" "),
  };
});

const showTwoColumns = computed<boolean>(() =>
  Boolean(
    props.ability.components.focus &&
    props.ability.components.focus.length <= 30 &&
    props.ability.components.material &&
    props.ability.components.material.length <= 30,
  ),
);
</script>
