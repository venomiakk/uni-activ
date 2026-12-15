<script setup lang="ts">
import { ORG_TYPES } from "@/services/display";
import type { OrganisationInput } from "@/services/types";

const f = defineModel<OrganisationInput>({ required: true });
</script>

<template>
  <div class="field full">
    <label for="name">Name</label>
    <input id="name" v-model="f.name" class="input" required minlength="2" />
  </div>
  <div class="field">
    <label for="slug">Slug (used in links)</label>
    <input id="slug" v-model="f.slug" class="input" required pattern="[a-z0-9]+(-[a-z0-9]+)*" placeholder="kn-gradient" />
  </div>
  <div class="field">
    <label for="shortName">Short name</label>
    <input id="shortName" v-model="f.shortName" class="input" maxlength="64" placeholder="e.g. ESN" />
  </div>
  <div class="field">
    <label for="type">Type</label>
    <select id="type" v-model="f.type" class="select">
      <option v-for="t in ORG_TYPES" :key="t.key" :value="t.key">{{ t.label }}</option>
    </select>
  </div>
  <div class="field">
    <label for="websiteUrl">Website</label>
    <input id="websiteUrl" v-model="f.websiteUrl" class="input" type="url" />
  </div>
  <div class="field full">
    <label for="description">Description</label>
    <textarea id="description" v-model="f.description" class="textarea" />
  </div>
  <label class="row gap-8 full"><input v-model="f.isActive" type="checkbox" /> Active (shown to students)</label>
</template>
