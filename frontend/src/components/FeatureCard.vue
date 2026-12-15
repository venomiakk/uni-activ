<script setup lang="ts">
import { computed } from "vue";
import Icon from "./Icon.vue";
import Poster from "./Poster.vue";
import SaveButton from "./SaveButton.vue";
import { fmtTime, relative } from "@/services/dates";
import { eventGlyph, eventPoster, placeOf } from "@/services/display";
import type { EventItem } from "@/services/types";

const props = defineProps<{ e: EventItem; reason?: string; big?: boolean }>();
const parts = computed(() => props.e.title.split(/ — |: /));
</script>

<template>
  <div class="feature" :class="{ big }">
    <Poster :variant="eventPoster(e)" :glyph="big ? '' : eventGlyph(e.title)" :w="big ? 600 : 400" :h="big ? 440 : 230" />
    <RouterLink :to="`/events/${e.id}`" class="overlay">
      <span class="when">{{ relative(e.startAt) }} · {{ fmtTime(e.startAt) }}</span>
      <span>
        <h3 class="t">
          {{ parts[0] }}
          <small v-if="parts[1]">{{ parts[1] }}</small>
        </h3>
        <span class="meta" style="display: block">{{ e.organisation?.name ?? "Uni Activ" }} · {{ placeOf(e) }}</span>
        <span v-if="reason" class="why"><Icon name="sparkle" :size="13" fill="currentColor" /> {{ reason }}</span>
      </span>
    </RouterLink>
    <div class="save-float"><SaveButton :event-id="e.id" glass /></div>
  </div>
</template>
