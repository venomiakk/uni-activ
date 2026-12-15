<script setup lang="ts">
import { ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import Icon from "@/components/Icon.vue";
import { adminEvents } from "@/services/api";
import { fmtDay, fmtTime } from "@/services/dates";
import type { EventItem, EventStatus } from "@/services/types";
import { useCatalogStore } from "@/stores/catalog";

const SHOWS: [EventStatus | "", string][] = [
  ["", "All"],
  ["PUBLISHED", "Published"],
  ["PENDING_REVIEW", "Pending"],
  ["REJECTED", "Rejected"],
  ["ARCHIVED", "Archived"],
];
const route = useRoute();
const router = useRouter();
const catalog = useCatalogStore();
const show = (SHOWS.find(([k]) => k === route.query.status)?.[0] ?? "") as EventStatus | "";
const q = ref(String(route.query.q ?? ""));
const items = ref<EventItem[]>([]);
const total = ref(0);
const loading = ref(true);
const deleted = route.query.deleted === "1";
const savedId = typeof route.query.saved === "string" ? route.query.saved : "";

adminEvents({ status: show || undefined, q: q.value || undefined, limit: 200 })
  .then((r) => {
    items.value = r.items;
    total.value = r.total;
  })
  .finally(() => (loading.value = false));

const filter = () => router.push({ path: "/admin/events", query: { status: show || undefined, q: q.value || undefined } });
const statusClass = (s: EventStatus) => (s === "PUBLISHED" ? "ok" : s === "PENDING_REVIEW" ? "warn" : "");
</script>

<template>
  <div class="stack gap-24">
    <div class="page-head" style="margin-bottom: 0">
      <div>
        <span class="mono">{{ total }} events</span>
        <h1 class="display" style="font-size: 50px">Events</h1>
      </div>
      <RouterLink to="/admin/events/new" class="btn btn-primary"><Icon name="plus" :size="18" /> New event</RouterLink>
    </div>
    <div v-if="deleted" class="notice ok">Event deleted.</div>
    <div v-if="savedId" class="notice ok">Saved. <RouterLink class="link" :to="`/events/${savedId}`">View as student →</RouterLink></div>
    <div class="row gap-12 wrap">
      <div class="segmented">
        <RouterLink
          v-for="[k, label] in SHOWS"
          :key="k"
          :to="{ path: '/admin/events', query: { status: k || undefined, q: q || undefined } }"
          :class="{ on: show === k }"
        >
          {{ label }}
        </RouterLink>
      </div>
      <form class="searchbox" style="width: 300px; max-width: 100%" @submit.prevent="filter">
        <Icon name="search" />
        <input v-model="q" class="input" placeholder="Filter by title or organiser" style="background: var(--surface)" />
      </form>
    </div>
    <div class="card" style="overflow-x: auto">
      <table class="table">
        <thead>
          <tr>
            <th>When</th>
            <th>Event</th>
            <th class="hide-sm">Category</th>
            <th>Status</th>
            <th />
          </tr>
        </thead>
        <tbody>
          <tr v-for="e in items" :key="e.id">
            <td style="white-space: nowrap">{{ fmtDay(e.startAt) }} <span class="faint">{{ fmtTime(e.startAt) }}</span></td>
            <td>
              <RouterLink :to="`/admin/events/${e.id}`" style="font-weight: 600">{{ e.title }}</RouterLink>
              <div class="mono faint" style="font-size: 9.5px">{{ e.organisation?.name ?? "no organiser" }} · {{ e.locationName ?? "" }}</div>
            </td>
            <td class="hide-sm"><span v-if="e.categories[0]" class="tag">{{ catalog.catName(e.categories[0]) }}</span></td>
            <td><span class="tag" :class="statusClass(e.status)">{{ e.status.toLowerCase().replace("_", " ") }}</span></td>
            <td style="text-align: right">
              <RouterLink :to="`/admin/events/${e.id}`" class="btn btn-ghost btn-sm"><Icon name="edit" :size="16" /> Edit</RouterLink>
            </td>
          </tr>
          <tr v-if="!loading && !items.length"><td colspan="5" class="empty">No events.</td></tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
