<script setup lang="ts">
import { ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import EventFields from "@/components/EventFields.vue";
import FormStatus from "@/components/FormStatus.vue";
import Icon from "@/components/Icon.vue";
import { adminCreateEvent, adminDeleteEvent, adminEvent, adminOrganisations, adminUpdateEvent } from "@/services/api";
import { cleanEvent, emptyEvent, eventToInput } from "@/services/forms";
import { ApiError, errMsg } from "@/services/http";
import type { AdminEvent, EventInput, Organisation } from "@/services/types";

const route = useRoute();
const router = useRouter();
const id = route.params.id ? String(route.params.id) : null;
const form = ref<EventInput | null>(id ? null : emptyEvent());
const e = ref<AdminEvent | null>(null);
const orgs = ref<Organisation[]>([]);
const error = ref("");
const missing = ref(false);
const busy = ref(false);
const confirmDelete = ref(false);

adminOrganisations().then((o) => (orgs.value = o));
if (id)
  adminEvent(id)
    .then((r) => {
      e.value = r;
      form.value = eventToInput(r);
    })
    .catch((err) => (missing.value = err instanceof ApiError && err.status === 404));

async function save() {
  error.value = "";
  busy.value = true;
  try {
    const body = cleanEvent(form.value!);
    const saved = id ? await adminUpdateEvent(id, body) : await adminCreateEvent(body);
    router.push({ path: "/admin/events", query: { saved: saved.status === "PUBLISHED" ? saved.id : undefined } });
  } catch (err) {
    error.value = errMsg(err);
    busy.value = false;
  }
}

async function remove() {
  busy.value = true;
  try {
    await adminDeleteEvent(id!);
    router.push({ path: "/admin/events", query: { deleted: "1" } });
  } catch (err) {
    error.value = errMsg(err);
    busy.value = false;
  }
}
</script>

<template>
  <div v-if="missing" class="card empty">Event not found. <RouterLink to="/admin/events" class="link">All events →</RouterLink></div>
  <div v-else-if="form" class="stack gap-24" style="max-width: 860px">
    <div>
      <span class="mono"><RouterLink to="/admin/events">Events</RouterLink> / {{ id ? "Edit" : "New" }}</span>
      <h1 class="h2" style="font-size: 32px; margin-top: 6px">{{ id ? form.title || "Edit event" : "New event" }}</h1>
      <p v-if="e?.sources.length" class="faint" style="margin: 6px 0 0; font-size: 14px">
        Sources: {{ e.sources.map((s) => s.sourceName).join(", ") }}
      </p>
    </div>
    <form class="card pad form-grid" @submit.prevent="save">
      <FormStatus :error="error" />
      <EventFields v-model="form" :orgs="orgs" />
      <div class="row gap-12" style="grid-column: 1 / -1">
        <button class="btn btn-primary btn-lg" :disabled="busy">{{ busy ? "Saving…" : id ? "Save changes" : "Create event" }}</button>
        <RouterLink to="/admin/events" class="btn btn-ghost btn-lg">Cancel</RouterLink>
      </div>
    </form>
    <div v-if="id" class="row gap-12">
      <button v-if="!confirmDelete" class="btn btn-danger" @click="confirmDelete = true"><Icon name="trash" :size="18" /> Delete event</button>
      <template v-else>
        <span class="muted">Delete permanently? Sources are deleted too; their raw posts stay for auditing.</span>
        <button class="btn btn-danger" :disabled="busy" @click="remove">Yes, delete</button>
        <button class="btn btn-ghost" @click="confirmDelete = false">Cancel</button>
      </template>
    </div>
  </div>
</template>
