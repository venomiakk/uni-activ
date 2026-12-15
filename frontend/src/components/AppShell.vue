<script setup lang="ts">
import { computed, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import Icon from "./Icon.vue";
import Logo from "./Logo.vue";
import ThemeToggle from "./ThemeToggle.vue";
import { adminStats } from "@/services/api";
import { useAdminStore } from "@/stores/admin";
import { useCatalogStore } from "@/stores/catalog";
import { useProfileStore } from "@/stores/profile";

const props = defineProps<{ admin: boolean }>();
const route = useRoute();
const router = useRouter();
const profile = useProfileStore();
const catalog = useCatalogStore();
const adminStore = useAdminStore();
const q = ref("");
const pending = ref(0);
if (props.admin) adminStats().then((s) => (pending.value = s.pending), () => {});

type NavItem = { to: string; label: string; icon: string; count?: number; exact?: boolean };

const items = computed<NavItem[]>(() =>
  props.admin
    ? [
        { to: "/admin", label: "Inbox", icon: "inbox", count: pending.value, exact: true },
        { to: "/admin/events", label: "Events", icon: "list" },
        { to: "/admin/orgs", label: "Organisations", icon: "orgs" },
      ]
    : [
        { to: "/feed", label: "Feed", icon: "home" },
        { to: "/search", label: "Search", icon: "search" },
        { to: "/calendar", label: "Calendar", icon: "calendar" },
        { to: "/clubs", label: "Clubs", icon: "orgs" },
        { to: "/saved", label: "Saved", icon: "bookmark", count: profile.savedEventIds.length },
      ],
);
const tabs = computed<NavItem[]>(() =>
  props.admin
    ? [...items.value, { to: "/feed", label: "Student", icon: "home" }]
    : [...items.value.slice(0, 4), { to: "/me", label: "Me", icon: "user" }],
);

const active = (it: NavItem) => (it.exact ? route.path === it.to : route.path === it.to || route.path.startsWith(it.to + "/"));
const dots = ["var(--accent)", "#d9777b", "var(--navy)", "var(--fg3)"];

function search() {
  router.push({ path: props.admin ? "/admin/events" : "/search", query: q.value ? { q: q.value } : {} });
  q.value = "";
}

function signOut() {
  adminStore.signOut();
  router.push("/admin/login");
}
</script>

<template>
  <header class="navbar">
    <Logo :admin="admin" />
    <form class="search searchbox" role="search" @submit.prevent="search">
      <Icon name="search" />
      <input v-model="q" class="input" :placeholder="admin ? 'Search events…' : 'Search events, clubs, places…'" aria-label="Search" />
    </form>
    <div class="right">
      <RouterLink v-if="admin" to="/feed" class="btn btn-ghost btn-sm hide-sm">Student view</RouterLink>
      <RouterLink v-else-if="adminStore.signedIn" to="/admin" class="btn btn-ghost btn-sm hide-sm">Admin panel</RouterLink>
      <ThemeToggle />
      <RouterLink v-if="!admin" to="/me" class="avatar sm" title="Your profile (stored on this device)">
        <Icon name="user" :size="18" />
      </RouterLink>
    </div>
  </header>

  <div class="layout">
    <aside class="sidebar">
      <nav class="stack gap-4" aria-label="Main">
        <RouterLink v-for="it in items" :key="it.to" :to="it.to" class="navlink" :class="{ active: active(it) }">
          <Icon :name="it.icon" />
          {{ it.label }}
          <span v-if="it.count" class="count">{{ it.count }}</span>
        </RouterLink>
      </nav>

      <div v-if="!admin" class="side-section">
        <span class="mono" style="font-size: 10px">Your interests</span>
        <RouterLink
          v-for="(k, i) in profile.interests.slice(0, 6)"
          :key="k"
          :to="{ path: '/search', query: { categories: k } }"
          class="row"
        >
          <span class="dot" :style="{ background: dots[i % 4] }" />
          {{ catalog.catName(k) }}
        </RouterLink>
        <RouterLink to="/me#interests" class="link" style="font-size: 13px">+ Edit interests</RouterLink>
      </div>

      <div class="side-bottom">
        <template v-if="!admin">
          <RouterLink to="/suggest" class="btn btn-ghost btn-block"><Icon name="plus" :size="18" /> Suggest an event</RouterLink>
          <RouterLink to="/me#transfer" class="digest">
            <span class="accent"><Icon name="share" /></span>
            <span>
              <b style="font-size: 14px">No account needed</b>
              <span class="mono" style="display: block; font-size: 9.5px">Move profile by QR code</span>
            </span>
          </RouterLink>
        </template>
        <template v-else>
          <div class="digest">
            <span style="width: 10px; height: 10px; border-radius: 5px; background: var(--ok); margin-top: 6px" />
            <span>
              <b style="font-size: 14px">Synthetic sources</b>
              <span class="mono" style="display: block; font-size: 9.5px">Automated ingestion not enabled</span>
            </span>
          </div>
          <button class="navlink" style="width: 100%; background: none; border: 0; cursor: pointer" @click="signOut">
            <Icon name="logout" /> Sign out
          </button>
        </template>
      </div>
    </aside>
    <main class="main"><slot /></main>
  </div>

  <nav class="tabbar" aria-label="Tabs">
    <RouterLink v-for="it in tabs" :key="it.to" :to="it.to" :class="{ on: active(it) }">
      <span class="ic"><Icon :name="it.icon" :size="22" /></span>
      {{ it.label }}
    </RouterLink>
  </nav>
</template>
