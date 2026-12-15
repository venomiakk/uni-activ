<script setup lang="ts">
import Icon from "./Icon.vue";
import Poster from "./Poster.vue";
import SaveButton from "./SaveButton.vue";
import { dayNum, fmtTime, monthShort, weekdayShort } from "@/services/dates";
import { eventGlyph, eventPoster, placeOf } from "@/services/display";
import type { EventItem } from "@/services/types";
import { useCatalogStore } from "@/stores/catalog";

defineProps<{ e: EventItem; reason?: string; past?: boolean }>();
const catalog = useCatalogStore();
</script>

<template>
  <div class="erow" :class="{ past }">
    <div class="date">
      <b>{{ dayNum(e.startAt) }}</b>
      <span class="mono">{{ weekdayShort(e.startAt) }} {{ monthShort(e.startAt) }}</span>
    </div>
    <RouterLink :to="`/events/${e.id}`" class="thumb">
      <Poster :variant="eventPoster(e)" :glyph="eventGlyph(e.title)" :w="120" :h="120" flat />
    </RouterLink>
    <RouterLink :to="`/events/${e.id}`" style="min-width: 0">
      <div class="title">{{ e.title }}</div>
      <div class="meta">
        {{ fmtTime(e.startAt) }} · {{ placeOf(e) }}<template v-if="e.organisation"> · {{ e.organisation.name }}</template>
      </div>
      <div v-if="reason" class="why"><Icon name="sparkle" :size="13" fill="currentColor" /> {{ reason }}</div>
    </RouterLink>
    <div class="tags">
      <span v-if="e.categories[0]" class="tag">{{ catalog.catName(e.categories[0]) }}</span>
      <span v-if="!e.isFree" class="tag">{{ e.priceInfo ?? "Ticket" }}</span>
      <span v-if="e.registrationUrl" class="tag navy">Sign-up</span>
    </div>
    <SaveButton :event-id="e.id" />
  </div>
</template>
