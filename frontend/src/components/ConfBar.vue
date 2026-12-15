<script setup lang="ts">
import { computed } from "vue";

const props = defineProps<{ v: number }>();
const col = computed(() => (props.v >= 0.8 ? "var(--ok)" : props.v >= 0.5 ? "var(--warn)" : "var(--fg3)"));
</script>

<template>
  <span class="stack gap-4">
    <span class="conf"><i :style="{ width: `${Math.round(v * 100)}%`, background: col }" /></span>
    <span class="mono" style="font-size: 9.5px; letter-spacing: 0">{{ Math.round(v * 100) }}%</span>
  </span>
</template>
