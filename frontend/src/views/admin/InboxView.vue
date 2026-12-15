<script setup lang="ts">
import { ref } from "vue";
import { useRoute } from "vue-router";
import ConfBar from "@/components/ConfBar.vue";
import Icon from "@/components/Icon.vue";
import { adminReviewQueue, adminStats } from "@/services/api";
import { fmtDay, fmtTime } from "@/services/dates";
import type { ReviewItem, Stats } from "@/services/types";
import { useCatalogStore } from "@/stores/catalog";

const DONE: Record<string, string> = {
  published: "Published. The event is now live in students’ feeds.",
  merged: "Merged. The post was added as a source of the existing event.",
  rejected: "Rejected.",
};

const route = useRoute();
const catalog = useCatalogStore();
const items = ref<ReviewItem[]>([]);
const stats = ref<Stats | null>(null);
const loading = ref(true);
const done = DONE[String(route.query.done ?? "")];

Promise.all([adminReviewQueue(), adminStats()])
  .then(([q, s]) => {
    items.value = q.items;
    stats.value = s;
  })
  .finally(() => (loading.value = false));

const sourceIcon = (t: string | null) => (t === "SOCIAL" ? "instagram" : t === "EMAIL" ? "inbox" : t === "MANUAL" ? "student" : "web");
const state = (it: ReviewItem) =>
  it.duplicates.length ? "dup" : it.event.confidenceScore === null ? "manual" : it.event.confidenceScore < 0.5 ? "low" : "ready";
</script>

<template>
  <div class="stack gap-24">
    <div class="page-head" style="margin-bottom: 0">
      <div>
        <span class="mono">Pending review · synthetic posts and student suggestions</span>
        <h1 class="display" style="font-size: 50px">Event inbox</h1>
      </div>
      <RouterLink to="/admin/events/new" class="btn btn-primary"><Icon name="plus" :size="18" /> New event</RouterLink>
    </div>

    <div v-if="done" class="notice ok"><Icon name="check" :size="16" /> {{ done }}</div>

    <div v-if="stats" class="stats">
      <div class="card stat"><b>{{ stats.pending }}</b>posts waiting for review</div>
      <div class="card stat hot"><b>{{ items.filter((i) => i.duplicates.length).length }}</b>possible duplicates</div>
      <div class="card stat"><b>{{ stats.upcoming }}</b>upcoming published events</div>
      <div class="card stat"><b>{{ stats.organisations }}</b>organisations · {{ stats.rejected }} rejected posts</div>
    </div>

    <div class="card" style="overflow-x: auto">
      <table class="table">
        <thead>
          <tr>
            <th>Source</th>
            <th>Extracted event</th>
            <th class="hide-sm">Date</th>
            <th class="hide-sm">Confidence</th>
            <th>Status</th>
            <th />
          </tr>
        </thead>
        <tbody>
          <tr v-if="!loading && !items.length">
            <td colspan="6" class="empty">Inbox zero. New posts and student suggestions land here.</td>
          </tr>
          <tr v-for="it in items" :key="it.event.id">
            <td>
              <span class="row gap-8 muted" :title="it.sourceName ?? ''">
                <Icon :name="sourceIcon(it.sourceType)" />
                <span class="hide-sm" style="font-size: 13px">{{ it.sourceType?.toLowerCase() }}</span>
              </span>
            </td>
            <td>
              <RouterLink :to="`/admin/review/${it.event.id}`" style="font-weight: 600">{{ it.event.title }}</RouterLink>
              <div class="mono faint" style="font-size: 9.5px">
                {{ it.sourceName }} · {{ it.event.organisation?.name ?? "unknown organiser" }}
                <template v-if="it.event.categories[0]"> · {{ catalog.catName(it.event.categories[0]) }}</template>
              </div>
            </td>
            <td class="hide-sm" style="white-space: nowrap">{{ fmtDay(it.event.startAt) }} <span class="faint">{{ fmtTime(it.event.startAt) }}</span></td>
            <td class="hide-sm">
              <ConfBar v-if="it.event.confidenceScore !== null" :v="it.event.confidenceScore" />
              <span v-else class="faint" style="font-size: 13px">typed by a student</span>
            </td>
            <td>
              <span v-if="state(it) === 'dup'" class="tag accent">Duplicate? {{ Math.round(it.duplicates[0].match * 100) }}%</span>
              <span v-else-if="state(it) === 'low'" class="tag warn">Low confidence</span>
              <span v-else-if="state(it) === 'manual'" class="tag navy">Student</span>
              <span v-else class="tag ok">Ready</span>
            </td>
            <td style="text-align: right">
              <RouterLink :to="`/admin/review/${it.event.id}`" class="btn btn-ghost btn-sm">Review</RouterLink>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
