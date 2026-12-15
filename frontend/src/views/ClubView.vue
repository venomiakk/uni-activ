<script setup lang="ts">
import { ref } from "vue";
import { useRoute } from "vue-router";
import EventRow from "@/components/EventRow.vue";
import FollowButton from "@/components/FollowButton.vue";
import Icon from "@/components/Icon.vue";
import OrgTile from "@/components/OrgTile.vue";
import { setTitle } from "@/router";
import { getOrganisation } from "@/services/api";
import { orgTypeLabel } from "@/services/display";
import { ApiError } from "@/services/http";
import type { OrganisationDetail } from "@/services/types";

const route = useRoute();
const org = ref<OrganisationDetail | null>(null);
const missing = ref(false);

getOrganisation(String(route.params.slug))
  .then((r) => {
    org.value = r;
    setTitle(r.name);
  })
  .catch((e) => (missing.value = e instanceof ApiError && e.status === 404));
</script>

<template>
  <div v-if="missing" class="card empty">This organisation doesn’t exist. <RouterLink to="/clubs" class="link">All clubs →</RouterLink></div>
  <div v-else-if="org" class="stack gap-24">
    <div class="card org-card" style="flex-direction: row; align-items: stretch; flex-wrap: wrap">
      <div style="width: 280px; flex: none; max-width: 100%"><OrgTile :org="org" :height="200" /></div>
      <div class="body" style="padding: 28px; min-width: 260px">
        <span class="mono">{{ orgTypeLabel(org.type) }}<template v-if="org.shortName"> · {{ org.shortName }}</template></span>
        <h1 class="display" style="font-size: 48px">{{ org.name }}</h1>
        <p class="muted" style="margin: 0; max-width: 620px">{{ org.description }}</p>
        <div class="row gap-16 wrap" style="margin-top: 12px">
          <FollowButton :org-id="org.id" size="md" />
          <a v-if="org.websiteUrl" :href="org.websiteUrl" target="_blank" rel="noopener noreferrer" class="link row gap-4">
            Website <Icon name="external" :size="14" />
          </a>
          <span class="faint">{{ org.upcomingCount }} upcoming</span>
        </div>
      </div>
    </div>
    <h2 class="h2">Upcoming events</h2>
    <div v-if="org.events.length" class="card list"><EventRow v-for="e in org.events" :key="e.id" :e="e" /></div>
    <div v-else class="card empty">No upcoming events from this organiser.</div>
  </div>
</template>
