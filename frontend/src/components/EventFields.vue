<script setup lang="ts">
/** Admin event form fields, bound to an EventInput (new event, edit, or a post under review). */
import type { EventInput, OrganisationRef } from "@/services/types";
import { useCatalogStore } from "@/stores/catalog";

defineProps<{ orgs: OrganisationRef[] }>();
const f = defineModel<EventInput>({ required: true });
const catalog = useCatalogStore();
</script>

<template>
  <div class="field full">
    <label for="title">Title</label>
    <input id="title" v-model="f.title" class="input" required minlength="3" />
  </div>
  <div class="field">
    <label for="startAt">Starts</label>
    <input id="startAt" v-model="f.startAt" class="input" type="datetime-local" required />
  </div>
  <div class="field">
    <label for="endAt">Ends (optional)</label>
    <input id="endAt" v-model="f.endAt" class="input" type="datetime-local" />
  </div>
  <div class="field">
    <label for="organisationId">Organiser</label>
    <select id="organisationId" v-model="f.organisationId" class="select">
      <option :value="null">No organiser</option>
      <option v-for="o in orgs" :key="o.id" :value="o.id">{{ o.name }}</option>
    </select>
  </div>
  <div class="field">
    <label for="language">Language</label>
    <select id="language" v-model="f.language" class="select">
      <option value="pl">Polish</option>
      <option value="en">English</option>
      <option value="pl/en">Polish & English</option>
    </select>
  </div>
  <div class="field full">
    <span class="label">Categories (the first one is the main one)</span>
    <div class="chips">
      <label v-for="c in catalog.categories" :key="c.slug" class="chip soft" style="position: relative">
        <input v-model="f.categories" type="checkbox" :value="c.slug" />
        {{ c.name }}
      </label>
    </div>
  </div>
  <div class="field">
    <label for="locationName">Place</label>
    <input id="locationName" v-model="f.locationName" class="input" placeholder="Building, room · campus" />
  </div>
  <div class="field">
    <label for="locationAddress">Street address (off campus)</label>
    <input id="locationAddress" v-model="f.locationAddress" class="input" />
  </div>
  <label class="row gap-8"><input v-model="f.isOnline" type="checkbox" /> Online event</label>
  <div v-if="f.isOnline" class="field">
    <label for="onlineUrl">Online link</label>
    <input id="onlineUrl" v-model="f.onlineUrl" class="input" type="url" />
  </div>
  <div class="field full">
    <label for="registrationUrl">Registration link</label>
    <input id="registrationUrl" v-model="f.registrationUrl" class="input" type="url" placeholder="https://…" />
  </div>
  <label class="row gap-8"><input v-model="f.isFree" type="checkbox" /> Free entry</label>
  <div v-if="!f.isFree" class="field">
    <label for="priceInfo">Price</label>
    <input id="priceInfo" v-model="f.priceInfo" class="input" placeholder="e.g. 20 zł" />
  </div>
  <div class="field full">
    <label for="summary">Summary (one line on cards)</label>
    <input id="summary" v-model="f.summary" class="input" />
  </div>
  <div class="field full">
    <label for="description">Description</label>
    <textarea id="description" v-model="f.description" class="textarea" />
  </div>
  <div class="field">
    <label for="status">Status</label>
    <select id="status" v-model="f.status" class="select">
      <option value="PUBLISHED">Published</option>
      <option value="PENDING_REVIEW">Pending review (hidden)</option>
      <option value="REJECTED">Rejected (hidden)</option>
      <option value="ARCHIVED">Archived (hidden)</option>
    </select>
  </div>
</template>
