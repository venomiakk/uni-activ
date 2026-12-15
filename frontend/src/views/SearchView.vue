<script setup lang="ts">
import { computed, reactive, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import EventRow from "@/components/EventRow.vue";
import Icon from "@/components/Icon.vue";
import { searchEvents, type SearchParams } from "@/services/api";
import type { EventItem } from "@/services/types";
import { useCatalogStore } from "@/stores/catalog";
import { useProfileStore } from "@/stores/profile";

const WHEN = [
  ["all", "Any time"],
  ["today", "Today"],
  ["week", "This week"],
  ["weekend", "Weekend"],
  ["month", "Next 30 days"],
] as const;
type When = (typeof WHEN)[number][0];

const route = useRoute();
const router = useRouter();
const catalog = useCatalogStore();
const profile = useProfileStore();
const one = (k: string) => String((Array.isArray(route.query[k]) ? route.query[k]![0] : route.query[k]) ?? "");

// form state starts from the URL, so results are shareable and the back button works
const f = reactive({
  q: one("q"),
  categories: one("categories").split(",").filter(Boolean),
  when: (WHEN.some(([k]) => k === one("when")) ? one("when") : "all") as When,
  free: one("free") === "1",
  online: one("online") === "1",
  organisation: one("organisation"),
  sort: (one("sort") === "date" ? "date" : "relevance") as "date" | "relevance",
});
const active = computed(
  () => f.categories.length + (f.when !== "all" ? 1 : 0) + (f.free ? 1 : 0) + (f.online ? 1 : 0) + (f.organisation ? 1 : 0),
);

const hits = ref<EventItem[]>([]);
const total = ref(0);
const loading = ref(true);
const orgs = computed(() => [...catalog.organisations].sort((a, b) => a.name.localeCompare(b.name)));

const params: SearchParams = {
  q: f.q || undefined,
  categories: f.categories,
  when: f.when,
  free: f.free,
  online: f.online,
  organisation: f.organisation || undefined,
  sort: f.sort,
  limit: 60,
};
searchEvents(params)
  .then((r) => {
    hits.value = r.items;
    total.value = r.total;
  })
  .finally(() => (loading.value = false));

function apply() {
  router.push({
    path: "/search",
    query: {
      q: f.q || undefined,
      categories: f.categories.length ? f.categories.join(",") : undefined,
      when: f.when !== "all" ? f.when : undefined,
      free: f.free ? "1" : undefined,
      online: f.online ? "1" : undefined,
      organisation: f.organisation || undefined,
      sort: f.sort !== "relevance" ? f.sort : undefined,
    },
  });
}
</script>

<template>
  <div class="stack gap-24">
    <div class="page-head" style="margin-bottom: 0">
      <div>
        <span class="mono">Search & filters</span>
        <h1 class="display">Find something<span class="light">for tonight, or the semester.</span></h1>
      </div>
    </div>

    <form class="card pad stack gap-16" @submit.prevent="apply">
      <div class="row gap-12 wrap">
        <div class="searchbox" style="flex: 1 1 320px">
          <Icon name="search" />
          <input v-model="f.q" class="input" placeholder="Try “hackathon”, “ESN”, “CTI”…" style="height: 46px; background: var(--surface)" />
        </div>
        <select v-model="f.organisation" class="select" style="width: 220px" aria-label="Organiser">
          <option value="">Any organiser</option>
          <option v-for="o in orgs" :key="o.id" :value="o.id">{{ o.name }}</option>
        </select>
        <select v-model="f.sort" class="select" style="width: 160px" aria-label="Sort">
          <option value="relevance">Best match</option>
          <option value="date">Soonest first</option>
        </select>
      </div>
      <div class="row gap-8 wrap">
        <span class="label" style="width: 72px">When</span>
        <label v-for="[k, l] in WHEN" :key="k" class="chip inv" style="position: relative">
          <input v-model="f.when" type="radio" name="when" :value="k" />
          {{ l }}
        </label>
        <span style="margin-left: auto" />
        <label class="chip soft" style="position: relative">
          <input v-model="f.free" type="checkbox" />
          <span class="tick"><Icon name="check" :size="15" :stroke="2.4" /></span>
          Free entry
        </label>
        <label class="chip soft" style="position: relative">
          <input v-model="f.online" type="checkbox" />
          <span class="tick"><Icon name="check" :size="15" :stroke="2.4" /></span>
          Online
        </label>
      </div>
      <div class="row gap-8 wrap">
        <span class="label" style="width: 72px">Category</span>
        <label v-for="c in catalog.categories" :key="c.slug" class="chip" style="position: relative">
          <input v-model="f.categories" type="checkbox" :value="c.slug" />
          <span class="tick"><Icon name="check" :size="15" :stroke="2.4" /></span>
          {{ c.name }}
        </label>
      </div>
      <div class="row gap-12 wrap">
        <button class="btn btn-primary"><Icon name="sliders" :size="18" /> Apply filters</button>
        <RouterLink v-if="active > 0 || f.q" to="/search" class="btn btn-ghost">Clear all</RouterLink>
        <span class="faint" style="font-size: 13px">
          Tip: start from your interests →
          <RouterLink class="link" :to="{ path: '/search', query: { categories: profile.interests.join(',') } }">my interests</RouterLink>
        </span>
      </div>
    </form>

    <span class="mono">
      {{ loading ? "Searching…" : `${total} result${total === 1 ? "" : "s"}` }} · {{ f.sort === "date" ? "soonest first" : "best match" }}
    </span>

    <div v-if="hits.length" class="card list">
      <EventRow v-for="h in hits" :key="h.id" :e="h" />
    </div>
    <div v-else-if="!loading" class="card empty">No events match these filters. Try widening the dates or removing a category.</div>

    <RouterLink to="/suggest" class="card pad row gap-16">
      <span class="avatar" style="border-radius: 10px"><Icon name="camera" /></span>
      <span style="flex: 1">
        <b style="display: block; font-size: 16px">Saw a poster we missed?</b>
        <span class="muted">Send it in. A moderator reviews it, usually within a day.</span>
      </span>
      <span class="link">Suggest an event →</span>
    </RouterLink>
  </div>
</template>
