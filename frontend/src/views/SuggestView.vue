<script setup lang="ts">
import { computed, reactive, ref } from "vue";
import FormStatus from "@/components/FormStatus.vue";
import { submitEvent } from "@/services/api";
import { errMsg } from "@/services/http";
import { useCatalogStore } from "@/stores/catalog";

const catalog = useCatalogStore();
const blank = () => ({ title: "", startAt: "", locationName: "", organisationId: "", category: "", sourceUrl: "", description: "" });
const form = reactive(blank());
const status = reactive({ error: "", ok: "" });
const busy = ref(false);
const orgs = computed(() => [...catalog.organisations].sort((a, b) => a.name.localeCompare(b.name)));

async function submit() {
  status.error = status.ok = "";
  busy.value = true;
  try {
    await submitEvent({
      title: form.title,
      // datetime-local has no offset; send the browser's local time as an absolute instant
      startAt: new Date(form.startAt).toISOString(),
      locationName: form.locationName || null,
      organisationId: form.organisationId || null,
      categories: form.category ? [form.category] : [],
      sourceUrl: form.sourceUrl || null,
      description: form.description || null,
    });
    status.ok = "Thanks! A moderator will check it, merge duplicates and publish it, usually within a day.";
    Object.assign(form, blank());
  } catch (e) {
    status.error = errMsg(e);
  } finally {
    busy.value = false;
  }
}
</script>

<template>
  <div class="stack gap-24" style="max-width: 760px">
    <div>
      <span class="mono">Goes to the moderators’ inbox · anonymous</span>
      <h1 class="display">Saw a poster<span class="light">we missed?</span></h1>
      <p class="muted" style="max-width: 560px">
        Tell us what, when and where. A moderator checks it, merges duplicates and publishes it for everyone.
      </p>
    </div>
    <form class="card pad form-grid" @submit.prevent="submit">
      <FormStatus :error="status.error" :ok="status.ok" />
      <div class="field full">
        <label for="title">Event title</label>
        <input id="title" v-model="form.title" class="input" required minlength="3" placeholder="e.g. Board game night at CTI" />
      </div>
      <div class="field">
        <label for="startAt">Date & start time</label>
        <input id="startAt" v-model="form.startAt" class="input" type="datetime-local" required />
      </div>
      <div class="field">
        <label for="place">Place</label>
        <input id="place" v-model="form.locationName" class="input" placeholder="Building, room or address" />
      </div>
      <div class="field">
        <label for="organisationId">Organiser</label>
        <select id="organisationId" v-model="form.organisationId" class="select">
          <option value="">Not sure / other</option>
          <option v-for="o in orgs" :key="o.id" :value="o.id">{{ o.name }}</option>
        </select>
      </div>
      <div class="field">
        <label for="category">Category</label>
        <select id="category" v-model="form.category" class="select">
          <option value="">Not sure</option>
          <option v-for="c in catalog.categories" :key="c.slug" :value="c.slug">{{ c.name }}</option>
        </select>
      </div>
      <div class="field full">
        <label for="link">Link to the post (optional)</label>
        <input id="link" v-model="form.sourceUrl" class="input" type="url" placeholder="https://…" />
      </div>
      <div class="field full">
        <label for="notes">Anything else? (optional)</label>
        <textarea
          id="notes"
          v-model="form.description"
          class="textarea"
          maxlength="4000"
          placeholder="Paste the poster text, price, registration link…"
        />
      </div>
      <div style="grid-column: 1 / -1">
        <button class="btn btn-primary btn-lg" :disabled="busy">{{ busy ? "Sending…" : "Send to moderators" }}</button>
      </div>
    </form>
  </div>
</template>
