<script setup lang="ts">
import { computed, ref } from "vue";
import { useRoute } from "vue-router";
import EventRow from "@/components/EventRow.vue";
import Icon from "@/components/Icon.vue";
import { getCalendar, savedIcsUrl } from "@/services/api";
import { addDays, fmtTime, sameDay, startOfWeek, ymd } from "@/services/dates";
import type { CalendarItem } from "@/services/types";
import { useProfileStore } from "@/stores/profile";

const route = useRoute();
const profile = useProfileStore();
const now = new Date();
const dayParam = /^\d{4}-\d{2}-\d{2}$/.test(String(route.query.day ?? "")) ? new Date(`${route.query.day}T12:00`) : null;
const mParam = /^\d{4}-\d{2}$/.test(String(route.query.m ?? "")) ? new Date(`${route.query.m}-01T12:00`) : null;
const base = mParam ?? dayParam ?? now;
const month = new Date(base.getFullYear(), base.getMonth(), 1);
const prev = new Date(month.getFullYear(), month.getMonth() - 1, 1);
const next = new Date(month.getFullYear(), month.getMonth() + 1, 1);
const mKey = (d: Date) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}`;

const gridStart = startOfWeek(month);
const lastDay = new Date(month.getFullYear(), month.getMonth() + 1, 0).getDate();
const weeks = Math.ceil(((month.getTime() - gridStart.getTime()) / 86400_000 + lastDay) / 7);
const days = Array.from({ length: weeks * 7 }, (_, i) => addDays(gridStart, i));

const items = ref<CalendarItem[]>([]);
getCalendar(mKey(month), { ...profile.preferences, savedEventIds: profile.savedEventIds }).then((r) => (items.value = r.items));

const ORDER = { saved: 0, followed: 1, suggested: 2 } as const;
const CLS = { saved: "saved", followed: "follow", suggested: "sug" } as const;
const byDay = computed(() => {
  const m = new Map<string, CalendarItem[]>();
  for (const it of items.value) m.set(it.day, [...(m.get(it.day) ?? []), it]);
  m.forEach((v) => v.sort((a, b) => ORDER[a.kind] - ORDER[b.kind] || a.event.startAt.localeCompare(b.event.startAt)));
  return m;
});

const focus = dayParam ?? (month.getMonth() === now.getMonth() && month.getFullYear() === now.getFullYear() ? now : null);
const focusItems = computed(() => (focus ? byDay.value.get(ymd(focus)) ?? [] : []));
const exportUrl = computed(() => savedIcsUrl(profile.savedEventIds));
</script>

<template>
  <div class="stack gap-24">
    <div class="page-head" style="margin-bottom: 0; align-items: center">
      <div class="row gap-16 wrap">
        <h1 class="display" style="font-size: 56px">
          {{ month.toLocaleDateString("en-GB", { month: "long" }) }}
          <span style="font-weight: 300; color: var(--fg3)">{{ month.getFullYear() }}</span>
        </h1>
        <RouterLink :to="{ path: '/calendar', query: { m: mKey(prev) } }" class="btn btn-ghost btn-icon" aria-label="Previous month">
          <Icon name="chev-l" />
        </RouterLink>
        <RouterLink :to="{ path: '/calendar', query: { m: mKey(next) } }" class="btn btn-ghost btn-icon" aria-label="Next month">
          <Icon name="chev-r" />
        </RouterLink>
        <RouterLink to="/calendar" class="btn btn-ghost">Today</RouterLink>
      </div>
      <div class="row gap-12 wrap">
        <a v-if="profile.savedEventIds.length" :href="exportUrl" class="btn btn-ghost">
          <Icon name="download" :size="18" /> Export saved (.ics)
        </a>
        <span class="btn btn-ghost" style="opacity: 0.55; cursor: not-allowed" title="Could Have, not in the MVP">
          <Icon name="calendar" :size="18" /> Google sync (soon)
        </span>
      </div>
    </div>

    <div class="legend">
      <span><i style="background: var(--inv)" />Saved</span>
      <span><i style="background: var(--navy-soft)" />Clubs you follow</span>
      <span><i style="border: 1px dashed var(--fg3)" />Suggested for you</span>
    </div>

    <div class="month">
      <div v-for="d in ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']" :key="d" class="dow">{{ d }}</div>
      <div
        v-for="d in days"
        :key="ymd(d)"
        class="cell"
        :class="{ out: d.getMonth() !== month.getMonth(), today: sameDay(d, now) }"
      >
        <RouterLink
          :to="{ path: '/calendar', query: { day: ymd(d) } }"
          class="d"
          :style="focus && sameDay(d, focus) && !sameDay(d, now) ? { outline: '2px solid var(--accent-text)' } : undefined"
        >
          {{ d.getDate() }}
        </RouterLink>
        <RouterLink
          v-for="x in (byDay.get(ymd(d)) ?? []).slice(0, 3)"
          :key="x.event.id"
          :to="`/events/${x.event.id}`"
          class="ev"
          :class="CLS[x.kind]"
          :title="`${fmtTime(x.event.startAt)} ${x.event.title}`"
        >
          {{ fmtTime(x.event.startAt) }} {{ x.event.title }}
        </RouterLink>
        <RouterLink v-if="(byDay.get(ymd(d))?.length ?? 0) > 3" :to="{ path: '/calendar', query: { day: ymd(d) } }" class="more">
          +{{ byDay.get(ymd(d))!.length - 3 }} more
        </RouterLink>
      </div>
    </div>

    <section v-if="focus" class="stack gap-12">
      <h2 class="h2">{{ focus.toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long" }) }}</h2>
      <div v-if="focusItems.length" class="card list">
        <EventRow v-for="x in focusItems" :key="x.event.id" :e="x.event" :past="new Date(x.event.endAt ?? x.event.startAt) < now" />
      </div>
      <div v-else class="card empty">
        Nothing saved or suggested on this day.
        <RouterLink :to="{ path: '/search', query: { when: 'week' } }" class="link">Browse this week →</RouterLink>
      </div>
    </section>
  </div>
</template>
