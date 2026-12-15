<script setup lang="ts">
import { computed, ref } from "vue";
import EventRow from "@/components/EventRow.vue";
import Icon from "@/components/Icon.vue";
import { lookupEvents, savedIcsUrl } from "@/services/api";
import type { EventItem } from "@/services/types";
import { useProfileStore } from "@/stores/profile";

const profile = useProfileStore();
const events = ref<EventItem[]>([]);
const loading = ref(true);
const now = new Date();

lookupEvents(profile.savedEventIds)
  .then((r) => {
    events.value = r;
    profile.pruneSaved(r.map((e) => e.id)); // forget events that were removed or unpublished
  })
  .finally(() => (loading.value = false));

// keep unsaved events visible until the page is left, so a mis-click can be undone
const isPast = (e: EventItem) => new Date(e.endAt ?? e.startAt) < now;
const upcoming = computed(() => events.value.filter((e) => !isPast(e)));
const past = computed(() => events.value.filter(isPast).reverse());
const exportUrl = computed(() => savedIcsUrl(upcoming.value.filter((e) => profile.isSaved(e.id)).map((e) => e.id)));
</script>

<template>
  <div class="stack gap-24">
    <div class="page-head" style="margin-bottom: 0">
      <div>
        <span class="mono">{{ upcoming.length }} upcoming · {{ past.length }} past · stored on this device</span>
        <h1 class="display">Saved<span class="light">so you don’t miss them.</span></h1>
      </div>
      <a v-if="upcoming.length" :href="exportUrl" class="btn btn-primary"><Icon name="download" :size="18" /> Export to calendar (.ics)</a>
    </div>
    <div v-if="upcoming.length" class="card list">
      <EventRow v-for="e in upcoming" :key="e.id" :e="e" />
    </div>
    <div v-else-if="!loading" class="card empty">
      Nothing saved yet. Tap the bookmark on any event. <RouterLink to="/feed" class="link">Go to your feed →</RouterLink>
    </div>
    <section v-if="past.length" class="stack gap-12">
      <h2 class="h2">Past</h2>
      <div class="card list"><EventRow v-for="e in past" :key="e.id" :e="e" past /></div>
    </section>
  </div>
</template>
