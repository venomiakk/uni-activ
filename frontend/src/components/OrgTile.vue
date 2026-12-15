<script setup lang="ts">
import Poster from "./Poster.vue";
import { monogram, orgPoster } from "@/services/display";
import type { OrganisationRef } from "@/services/types";

withDefaults(defineProps<{ org: OrganisationRef; height?: number }>(), { height: 132 });
</script>

<template>
  <div class="tile" :style="{ height: `${height}px` }">
    <Poster :variant="orgPoster(org)" :w="300" :h="height" />
    <span class="mono-letters" :style="{ fontSize: `${height * 0.5}px` }">{{ monogram(org) }}</span>
  </div>
</template>
