<script setup lang="ts">
import { computed, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import ConfBar from "@/components/ConfBar.vue";
import EventFields from "@/components/EventFields.vue";
import FormStatus from "@/components/FormStatus.vue";
import Icon from "@/components/Icon.vue";
import { adminEvent, adminMerge, adminOrganisations, adminPublish, adminReject, adminReviewQueue } from "@/services/api";
import { fmtDay, fmtTime } from "@/services/dates";
import { cleanEvent, eventToInput } from "@/services/forms";
import { errMsg } from "@/services/http";
import type { AdminEvent, EventInput, Organisation } from "@/services/types";

const route = useRoute();
const router = useRouter();
const id = String(route.params.id);
const e = ref<AdminEvent | null>(null);
const orgs = ref<Organisation[]>([]);
const form = ref<EventInput | null>(null);
const nextId = ref<string | null>(null);
const error = ref("");
const busy = ref(false);

Promise.all([adminEvent(id), adminOrganisations(), adminReviewQueue()]).then(([ev, o, q]) => {
  e.value = ev;
  orgs.value = o;
  form.value = { ...eventToInput(ev), status: "PUBLISHED" };
  const ids = q.items.map((i) => i.event.id);
  nextId.value = ids[ids.indexOf(id) + 1] ?? null;
});

const pending = computed(() => e.value?.status === "PENDING_REVIEW");
const raw = computed(() => e.value?.rawItems[0] ?? null);
const rawText = computed(() => {
  const p = raw.value?.rawPayload ?? {};
  if (typeof p.text === "string") return p.text;
  if (p.kind === "student_suggestion") return String(p.description ?? "(no extra text)");
  return JSON.stringify(p, null, 2);
});
const extracted = computed(() => Object.entries(raw.value?.extractedPayload ?? {}).filter(([k]) => k !== "confidence"));

async function act(fn: () => Promise<unknown>, done: string) {
  error.value = "";
  busy.value = true;
  try {
    await fn();
    router.push({ path: "/admin", query: { done } });
  } catch (err) {
    error.value = errMsg(err);
    busy.value = false;
  }
}
const publish = () => act(() => adminPublish(id, cleanEvent(form.value!)), "published");
const reject = () => act(() => adminReject(id), "rejected");
const merge = (target: string) => act(() => adminMerge(id, target), "merged");
</script>

<template>
  <div v-if="e && form" class="stack gap-24">
    <div class="row gap-12 wrap" style="justify-content: space-between">
      <span class="mono"><RouterLink to="/admin">Inbox</RouterLink> / Review</span>
      <RouterLink v-if="nextId" :to="`/admin/review/${nextId}`" class="link">Skip to next →</RouterLink>
    </div>

    <div class="grid-review">
      <div class="stack gap-16">
        <h1 class="h2" style="font-size: 30px">Check the details, then publish</h1>
        <div v-if="!pending" class="notice">This post was already handled ({{ e.status.toLowerCase().replace("_", " ") }}).</div>
        <form class="card pad form-grid" @submit.prevent="publish">
          <FormStatus :error="error" />
          <EventFields v-model="form" :orgs="orgs" />
          <div style="grid-column: 1 / -1">
            <button class="btn btn-primary btn-lg" :disabled="busy">Save & publish to students</button>
          </div>
        </form>
        <div>
          <button class="btn btn-danger" :disabled="busy || !pending" @click="reject">
            <Icon name="close" :size="18" /> Reject: not an event / spam
          </button>
        </div>
      </div>

      <aside class="stack gap-16">
        <div class="card pad stack gap-12">
          <span class="mono">Original post</span>
          <div v-for="s in e.sources" :key="s.id" class="row gap-8">
            <b>{{ s.sourceName }}</b>
            <span class="faint" style="font-size: 13px; margin-left: auto">{{ fmtDay(s.createdAt) }} {{ fmtTime(s.createdAt) }}</span>
          </div>
          <div class="raw">{{ rawText }}</div>
          <a v-if="raw?.sourceUrl" :href="raw.sourceUrl" target="_blank" rel="noreferrer noopener" class="link" style="font-size: 14px">
            Open link ↗
          </a>
        </div>

        <div v-if="extracted.length" class="card pad stack gap-8">
          <div class="row" style="justify-content: space-between">
            <span class="mono">Extraction</span>
            <ConfBar v-if="e.confidenceScore !== null" :v="e.confidenceScore" />
          </div>
          <div
            v-for="[k, v] in extracted"
            :key="k"
            class="row gap-12"
            style="font-size: 14px; border-top: 1px solid var(--line); padding-top: 8px"
          >
            <span class="mono faint" style="width: 110px; font-size: 9.5px">{{ k }}</span>
            <span style="flex: 1; word-break: break-word" :style="{ color: v ? undefined : 'var(--accent-text)' }">{{ v || "not found" }}</span>
          </div>
          <span class="faint" style="font-size: 12px">Synthetic values. Automated extraction (LLM) is not part of this MVP.</span>
        </div>

        <div class="card pad stack gap-12" :style="e.duplicates.length ? { background: 'var(--accent-soft)', borderColor: 'transparent' } : undefined">
          <span class="row gap-8" style="font-weight: 700" :style="{ color: e.duplicates.length ? 'var(--accent-soft-fg)' : undefined }">
            <Icon name="dup" /> {{ e.duplicates.length ? "Looks like an event we already have" : "No duplicates found" }}
          </span>
          <div v-for="d in e.duplicates" :key="d.event.id" class="stack gap-8 dup-row">
            <span style="font-size: 14px">
              <RouterLink :to="`/admin/events/${d.event.id}`" class="link">“{{ d.event.title }}”</RouterLink>
              <span class="muted"> · {{ fmtDay(d.event.startAt) }} {{ fmtTime(d.event.startAt) }} · {{ d.event.status.toLowerCase() }}</span>
            </span>
            <div class="row gap-12">
              <span class="tag accent">{{ Math.round(d.match * 100) }}% match</span>
              <button class="btn btn-primary btn-sm" :disabled="busy || !pending" @click="merge(d.event.id)">Merge into existing</button>
            </div>
          </div>
          <span v-if="!e.duplicates.length" class="muted" style="font-size: 14px">
            Compared by title, day and organiser with events in the same fortnight.
          </span>
        </div>
      </aside>
    </div>
  </div>
</template>
