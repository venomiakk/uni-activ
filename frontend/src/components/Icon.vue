<script setup lang="ts">
import { ICONS } from "./icons";

withDefaults(defineProps<{ name: string; size?: number; stroke?: number; fill?: string }>(), {
  size: 20,
  stroke: 1.7,
  fill: "none",
});
</script>

<template>
  <svg
    :width="size"
    :height="size"
    viewBox="0 0 24 24"
    :fill="fill"
    stroke="currentColor"
    :stroke-width="stroke"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"
    v-html="ICONS[name] ?? ''"
  />
</template>
