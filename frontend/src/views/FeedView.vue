<script setup lang="ts">
import { computed, ref } from "vue";
import { useRoute } from "vue-router";
import EventRow from "@/components/EventRow.vue";
import FeatureCard from "@/components/FeatureCard.vue";
import Icon from "@/components/Icon.vue";
import { getFeed, lookupEvents, savedIcsUrl } from "@/services/api";
import { addDays, fmtDay, fmtTime, sameDay, startOfWeek, weekNumber, ymd } from "@/services/dates";
import type { EventItem, FeedTab, Scored } from "@/services/types";
import { useCatalogStore } from "@/stores/catalog";
import { useProfileStore } from "@/stores/profile";

const TABS: [FeedTab, string][] = [
  ["for_you", "For you"],
  ["week", "This week"],
  ["following", "Clubs I follow"],
  ["chronological", "Chronological"],
];

const route = useRoute();
const profile = useProfileStore();
const catalog = useCatalogStore();
const tab = computed<FeedTab>(() => TABS.find(([k]) => k === route.query.tab)?.[0] ?? "for_you");
const explain = computed(() => route.query.explain === "1");
const to = (t: FeedTab, ex = explain.value) => ({
  path: "/feed",
  query: { tab: t === "for_you" ? undefined : t, explain: ex ? "1" : undefined },
});

const items = ref<Scored[]>([]);
const saved = ref<EventItem[]>([]);
const loading = ref(true);
const error = ref(false);
const now = new Date();

Promise.all([getFeed(tab.value, profile.preferences), lookupEvents(profile.savedEventIds)])
  .then(([feed, s]) => {
    items.value = feed.items;
    saved.value = s.filter((e) => new Date(e.endAt ?? e.startAt) >= now);
  })
  .catch(() => (error.value = true))
  .finally(() => (loading.value = false));

const featured = computed(() => (tab.value === "for_you" ? items.value.slice(0, 3) : []));
const rest = computed(() => (tab.value === "for_you" ? items.value.slice(3) : items.value).slice(0, 27));
const showReason = computed(() => tab.value !== "chronological");
const listTitle = computed(() =>
  tab.value === "for_you" ? "More for you" : tab.value === "chronological" ? "All upcoming, by date" : TABS.find(([k]) => k === tab.value)![1],
);

// mini calendar of saved events
const savedDays = computed(() => new Set(saved.value.map((e) => ymd(new Date(e.startAt)))));
const miniDays = computed(() => {
  const start = startOfWeek(new Date(now.getFullYear(), now.getMonth(), 1));
  return Array.from({ length: 42 }, (_, i) => addDays(start, i)).filter((d, i) => i < 35 || d.getMonth() === now.getMonth());
});
const interestsLine = computed(() => profile.interests.slice(0, 3).map(catalog.catName).join(", ") || "what’s coming up");
</script>

<template>
  <div class="grid-2">
    <div class="stack gap-24" style="min-width: 0">
      <div>
        <span class="mono">
          {{ now.toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long", year: "numeric" }) }} — week {{ weekNumber(now) }}
        </span>
        <h1 class="display" style="margin-top: 10px">
          <template v-if="loading">Loading your feed…<span class="light">&nbsp;</span></template>
          <template v-else-if="error">Can’t load the feed<span class="light">— try again in a moment.</span></template>
          <template v-else-if="items.length">{{ items.length }} things worth<span class="light">skipping a nap for.</span></template>
          <template v-else>Nothing here yet —<span class="light">try another tab.</span></template>
        </h1>
      </div>
      <div class="row gap-12 wrap" style="justify-content: space-between">
        <div class="segmented" role="tablist">
          <RouterLink v-for="[k, label] in TABS" :key="k" :to="to(k)" :class="{ on: tab === k }" role="tab" :aria-selected="tab === k">
            {{ label }}
          </RouterLink>
        </div>
        <RouterLink v-if="tab !== 'chronological'" :to="to(tab, !explain)" class="btn btn-ghost btn-sm">
          <Icon name="sliders" :size="16" /> {{ explain ? "Hide scores" : "Why this order?" }}
        </RouterLink>
      </div>

      <div v-if="tab === 'following' && !profile.followedOrgIds.length" class="card empty">
        You don’t follow any clubs yet. <RouterLink to="/clubs" class="link">Browse clubs →</RouterLink>
      </div>

      <div v-if="featured.length" class="feature-grid">
        <FeatureCard :e="featured[0].event" :reason="featured[0].reason" big style="min-height: 360px" />
        <div class="side">
          <FeatureCard v-for="s in featured.slice(1)" :key="s.event.id" :e="s.event" :reason="s.reason" />
        </div>
      </div>
      <div v-if="explain && featured.length" class="card list">
        <div v-for="s in featured" :key="s.event.id" class="row gap-8 wrap explain">
          <b style="font-size: 14px; flex-basis: 100%">{{ s.event.title }}</b>
          <span class="tag accent">score {{ s.score }}</span>
          <span v-for="x in s.signals" :key="x.label" class="tag">{{ x.label }} {{ x.weight > 0 ? "+" : "" }}{{ x.weight }}</span>
        </div>
      </div>

      <section v-if="rest.length" class="stack gap-12">
        <div class="row" style="justify-content: space-between">
          <h2 class="h2">{{ listTitle }}</h2>
          <RouterLink to="/search" class="link">Search & filter →</RouterLink>
        </div>
        <p v-if="tab === 'chronological'" class="faint" style="margin: 0; font-size: 14px">
          Baseline view: a plain chronological list with no personalisation, to compare against “For you”.
        </p>
        <div class="card list">
          <div v-for="s in rest" :key="s.event.id">
            <EventRow :e="s.event" :reason="showReason ? s.reason : undefined" />
            <div v-if="explain" class="row gap-8 wrap explain">
              <span class="tag accent">score {{ s.score }}</span>
              <span v-for="x in s.signals" :key="x.label" class="tag">{{ x.label }} {{ x.weight > 0 ? "+" : "" }}{{ x.weight }}</span>
            </div>
          </div>
        </div>
      </section>
    </div>

    <aside class="stack gap-16">
      <div class="card pad">
        <div class="row" style="justify-content: space-between; margin-bottom: 14px">
          <span style="font-size: 24px">
            <b>{{ now.toLocaleDateString("en-GB", { month: "long" }) }}</b>
            <span class="faint" style="font-weight: 300"> {{ now.getFullYear() }}</span>
          </span>
          <RouterLink to="/calendar" class="link" style="font-size: 13px">Open →</RouterLink>
        </div>
        <div class="mini-cal">
          <span v-for="(d, i) in ['M', 'T', 'W', 'T', 'F', 'S', 'S']" :key="i" class="h">{{ d }}</span>
          <template v-for="d in miniDays" :key="d.toISOString()">
            <span v-if="d.getMonth() !== now.getMonth()" class="out">{{ d.getDate() }}</span>
            <RouterLink v-else :to="{ path: '/calendar', query: { day: ymd(d) } }" :class="{ today: sameDay(d, now), has: savedDays.has(ymd(d)) }">
              {{ d.getDate() }}
            </RouterLink>
          </template>
        </div>
      </div>

      <div class="card-accent stack gap-8">
        <b style="font-size: 20px" class="row gap-8"><Icon name="sparkle" fill="#fff" :size="18" /> Tuned to you</b>
        <p style="margin: 0; color: #f7d6d7; font-size: 14px">
          Ranked by {{ interestsLine }}<template v-if="profile.followedOrgIds.length">
            — plus {{ profile.followedOrgIds.length }} club{{ profile.followedOrgIds.length > 1 ? "s" : "" }} you follow</template
          >. No paid boosts, no account.
        </p>
        <RouterLink to="/me#interests" style="font-weight: 700">Tune my feed →</RouterLink>
      </div>

      <div class="card pad stack gap-12">
        <div class="row" style="justify-content: space-between">
          <b style="font-size: 18px">Saved</b>
          <a v-if="saved.length" :href="savedIcsUrl(saved.map((e) => e.id))" class="link" style="font-size: 13px">Export .ics</a>
        </div>
        <p v-if="!saved.length" class="faint" style="margin: 0; font-size: 14px">Tap the bookmark on any event to save it here.</p>
        <RouterLink v-for="e in saved.slice(0, 5)" :key="e.id" :to="`/events/${e.id}`" class="row gap-12" style="align-items: stretch">
          <span style="width: 4px; border-radius: 2px; background: var(--accent)" />
          <span>
            <span class="mono accent" style="font-size: 10px">{{ fmtDay(e.startAt) }} · {{ fmtTime(e.startAt) }}</span>
            <span style="display: block; font-weight: 600">{{ e.title }}</span>
          </span>
        </RouterLink>
        <RouterLink v-if="saved.length > 5" to="/saved" class="link" style="font-size: 13px">All {{ saved.length }} saved →</RouterLink>
      </div>
      <p class="faint" style="font-size: 12px; margin: 0">Demo data: synthetic events, no automated ingestion yet.</p>
    </aside>
  </div>
</template>
