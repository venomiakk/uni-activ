<script setup lang="ts">
import { computed, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import FollowButton from "@/components/FollowButton.vue";
import Icon from "@/components/Icon.vue";
import OrgTile from "@/components/OrgTile.vue";
import { ORG_TYPES, orgTypeLabel } from "@/services/display";
import { useCatalogStore } from "@/stores/catalog";

const route = useRoute();
const router = useRouter();
const catalog = useCatalogStore();
const type = String(route.query.type ?? "");
const q = ref(String(route.query.q ?? ""));
catalog.refreshOrganisations(); // fresh upcoming counts

const orgs = computed(() => {
  const words = String(route.query.q ?? "").toLowerCase().split(/\s+/).filter(Boolean);
  return catalog.organisations
    .filter((o) => !type || o.type === type)
    .filter((o) => words.every((w) => `${o.name} ${o.shortName ?? ""} ${o.description ?? ""}`.toLowerCase().includes(w)))
    .sort((a, b) => b.upcomingCount - a.upcomingCount || a.name.localeCompare(b.name));
});
const upcomingTotal = computed(() => catalog.organisations.reduce((n, o) => n + o.upcomingCount, 0));
const types = computed(() => ORG_TYPES.filter((t) => catalog.organisations.some((o) => o.type === t.key)));
const search = () => router.push({ path: "/clubs", query: { q: q.value || undefined, type: type || undefined } });
</script>

<template>
  <div class="stack gap-24">
    <div class="page-head" style="margin-bottom: 0">
      <div>
        <span class="mono">{{ catalog.organisations.length }} organisations · {{ upcomingTotal }} upcoming events</span>
        <h1 class="display">Who’s behind<span class="light">the posters.</span></h1>
      </div>
      <form class="searchbox" style="width: 320px; max-width: 100%" @submit.prevent="search">
        <Icon name="search" />
        <input v-model="q" class="input" placeholder="Find a club, team or council…" style="height: 44px; background: var(--surface)" />
      </form>
    </div>
    <div class="chips">
      <RouterLink to="/clubs" class="chip inv" :class="{ on: !type }">All</RouterLink>
      <RouterLink
        v-for="t in types"
        :key="t.key"
        :to="{ path: '/clubs', query: { type: t.key } }"
        class="chip inv"
        :class="{ on: type === t.key }"
      >
        {{ t.label }}
      </RouterLink>
    </div>
    <div class="grid-cards">
      <div v-for="o in orgs" :key="o.id" class="card org-card">
        <RouterLink :to="`/clubs/${o.slug}`"><OrgTile :org="o" /></RouterLink>
        <div class="body">
          <RouterLink :to="`/clubs/${o.slug}`" class="h3" style="font-size: 18px">{{ o.name }}</RouterLink>
          <span class="mono faint" style="font-size: 10px">{{ orgTypeLabel(o.type) }}</span>
          <p class="muted" style="margin: 0; font-size: 14px">{{ o.description }}</p>
          <div class="foot">
            <span class="accent" style="font-weight: 600; font-size: 14px">{{ o.upcomingCount }} upcoming</span>
            <FollowButton :org-id="o.id" />
          </div>
        </div>
      </div>
    </div>
    <div v-if="!orgs.length" class="card empty">No organisations match.</div>
  </div>
</template>
