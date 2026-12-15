<script setup lang="ts">
import { ref } from "vue";
import { useRoute } from "vue-router";
import Icon from "@/components/Icon.vue";
import OrgTile from "@/components/OrgTile.vue";
import { adminOrganisations } from "@/services/api";
import { orgTypeLabel } from "@/services/display";
import type { Organisation } from "@/services/types";

const route = useRoute();
const orgs = ref<Organisation[]>([]);
const saved = route.query.saved === "1";
adminOrganisations().then((o) => (orgs.value = o));
</script>

<template>
  <div class="stack gap-24">
    <div class="page-head" style="margin-bottom: 0">
      <div>
        <span class="mono">{{ orgs.length }} organisations</span>
        <h1 class="display" style="font-size: 50px">Organisations</h1>
      </div>
      <RouterLink to="/admin/orgs/new" class="btn btn-primary"><Icon name="plus" :size="18" /> New organisation</RouterLink>
    </div>
    <div v-if="saved" class="notice ok">Saved.</div>
    <div class="card" style="overflow-x: auto">
      <table class="table">
        <thead>
          <tr>
            <th style="width: 56px" />
            <th>Name</th>
            <th class="hide-sm">Type</th>
            <th class="hide-sm">Upcoming</th>
            <th>Status</th>
            <th />
          </tr>
        </thead>
        <tbody>
          <tr v-for="o in orgs" :key="o.id">
            <td><OrgTile :org="o" :height="40" /></td>
            <td>
              <RouterLink :to="`/admin/orgs/${o.id}`" style="font-weight: 600">{{ o.name }}</RouterLink>
              <div class="mono faint" style="font-size: 9.5px">{{ o.slug }}</div>
            </td>
            <td class="hide-sm">{{ orgTypeLabel(o.type) }}</td>
            <td class="hide-sm">{{ o.upcomingCount }}</td>
            <td><span class="tag" :class="o.isActive ? 'ok' : ''">{{ o.isActive ? "active" : "hidden" }}</span></td>
            <td style="text-align: right">
              <RouterLink :to="`/admin/orgs/${o.id}`" class="btn btn-ghost btn-sm"><Icon name="edit" :size="16" /> Edit</RouterLink>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
