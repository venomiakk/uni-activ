<script setup lang="ts">
import { computed } from "vue";
import { useRoute } from "vue-router";
import AppShell from "./components/AppShell.vue";
import IntroFrame from "./components/IntroFrame.vue";
import { useCatalogStore } from "./stores/catalog";

const route = useRoute();
const catalog = useCatalogStore();
const layout = computed(() => route.meta.layout ?? "bare");
// Re-create the page whenever the URL changes (incl. query), so each view simply loads in setup().
const key = computed(() => route.fullPath);
</script>

<template>
  <div v-if="!catalog.ready" class="boot-error">
    <div class="card pad stack gap-8" style="max-width: 460px">
      <b style="font-size: 18px">Can’t reach the Uni Activ API</b>
      <span class="muted">
        Is the backend running? With Docker: <code>docker compose up</code>, then
        <code>docker compose exec backend alembic upgrade head</code>.
      </span>
      <button class="btn btn-primary" style="align-self: flex-start" onclick="location.reload()">Try again</button>
    </div>
  </div>
  <AppShell v-else-if="layout === 'app' || layout === 'admin'" :admin="layout === 'admin'">
    <RouterView :key="key" />
  </AppShell>
  <IntroFrame v-else-if="layout === 'intro'">
    <RouterView :key="key" />
  </IntroFrame>
  <RouterView v-else :key="key" />
</template>
