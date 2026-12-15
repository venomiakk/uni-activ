<script setup lang="ts">
import { computed, ref } from "vue";
import { useRoute } from "vue-router";
import EventRow from "@/components/EventRow.vue";
import FollowButton from "@/components/FollowButton.vue";
import Icon from "@/components/Icon.vue";
import OrgTile from "@/components/OrgTile.vue";
import Poster from "@/components/Poster.vue";
import SaveButton from "@/components/SaveButton.vue";
import { setTitle } from "@/router";
import { eventIcsUrl, getEvent } from "@/services/api";
import { fmtLong, fmtTime } from "@/services/dates";
import { eventGlyph, eventPoster, orgTypeLabel, SOURCE_LABEL } from "@/services/display";
import { ApiError } from "@/services/http";
import type { EventDetail } from "@/services/types";
import { useCatalogStore } from "@/stores/catalog";

const route = useRoute();
const catalog = useCatalogStore();
const e = ref<EventDetail | null>(null);
const missing = ref(false);

getEvent(String(route.params.id))
  .then((r) => {
    e.value = r;
    setTitle(r.title);
  })
  .catch((err) => (missing.value = err instanceof ApiError && (err.status === 404 || err.status === 422)));

const parts = computed(() => e.value?.title.split(/ — |: /) ?? []);
const end = computed(() => (e.value ? e.value.endAt ?? new Date(new Date(e.value.startAt).getTime() + 2 * 3600_000).toISOString() : ""));
const past = computed(() => !!e.value && new Date(end.value) < new Date());
const mainCat = computed(() => e.value?.categories[0] ?? "");
const LANG: Record<string, string> = { pl: "Polish", en: "English", "pl/en": "Polish & English" };
const sourceIcon = (t: string) => (t === "SOCIAL" ? "instagram" : t === "EMAIL" ? "inbox" : t === "MANUAL" ? "student" : "web");
</script>

<template>
  <div v-if="missing" class="card empty">
    This event doesn’t exist or was removed. <RouterLink to="/feed" class="link">Back to your feed →</RouterLink>
  </div>
  <div v-else-if="e" class="stack gap-24">
    <span class="mono faint">
      <RouterLink to="/feed">Feed</RouterLink>
      <template v-if="mainCat">
        / <RouterLink :to="{ path: '/search', query: { categories: mainCat } }">{{ catalog.catName(mainCat) }}</RouterLink>
      </template>
      / {{ parts[0] }}
    </span>
    <div class="detail">
      <div class="poster-wrap stack gap-16">
        <div style="position: relative">
          <Poster :variant="eventPoster(e)" :glyph="eventGlyph(e.title)" :w="500" :h="600" />
          <span v-if="mainCat" class="tag poster-tag">{{ catalog.catName(mainCat) }}</span>
        </div>
        <div class="card pad stack gap-4">
          <b style="font-size: 16px">
            {{ e.sources.length > 1 ? `Merged from ${e.sources.length} original posts` : e.sources.length ? "Original post" : "Added by moderators" }}
          </b>
          <component
            :is="src.sourceUrl ? 'a' : 'div'"
            v-for="src in e.sources"
            :key="src.id"
            class="source"
            :href="src.sourceUrl ?? undefined"
            target="_blank"
            rel="noopener noreferrer"
          >
            <span class="ic"><Icon :name="sourceIcon(src.sourceType)" /></span>
            <span style="flex: 1">
              <b style="font-weight: 600; display: block">{{ src.sourceName }}</b>
              <span class="mono faint" style="font-size: 9.5px">{{ SOURCE_LABEL[src.sourceType] }}</span>
            </span>
            <Icon v-if="src.sourceUrl" name="external" :size="18" class="faint" />
          </component>
        </div>
      </div>

      <div class="stack gap-24">
        <div class="stack gap-12">
          <span class="mono accent">{{ fmtLong(e.startAt) }} · {{ fmtTime(e.startAt) }}<template v-if="e.endAt"> — {{ fmtTime(e.endAt) }}</template></span>
          <h1 class="display" style="font-size: clamp(40px, 5.5vw, 72px)">
            {{ parts[0] }}<span v-if="parts[1]" class="light">{{ parts[1] }}</span>
          </h1>
          <div v-if="past" class="notice">This event has already happened.</div>
        </div>

        <div v-if="e.organisation" class="org-row">
          <span style="width: 48px; flex: none"><OrgTile :org="e.organisation" :height="48" /></span>
          <RouterLink :to="`/clubs/${e.organisation.slug}`" style="flex: 1">
            <b style="display: block">{{ e.organisation.name }}</b>
            <span class="mono faint" style="font-size: 9.5px">{{ orgTypeLabel(e.organisation.type) }}</span>
          </RouterLink>
          <FollowButton :org-id="e.organisation.id" />
        </div>

        <div class="row gap-12 wrap">
          <a :href="eventIcsUrl(e.id)" class="btn btn-primary btn-lg"><Icon name="calendar" /> Add to calendar</a>
          <SaveButton :event-id="e.id" big />
          <a v-if="e.registrationUrl" :href="e.registrationUrl" target="_blank" rel="noopener noreferrer" class="btn btn-ghost btn-lg">
            Register <Icon name="external" :size="18" />
          </a>
        </div>

        <div class="card meta-grid">
          <div>
            <span class="mono faint">When</span>
            <b>{{ new Date(e.startAt).toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short" }) }}</b>
            <span class="muted">{{ fmtTime(e.startAt) }}<template v-if="e.endAt"> – {{ fmtTime(e.endAt) }}</template></span>
          </div>
          <div>
            <span class="mono faint">Where</span>
            <b>{{ e.isOnline ? "Online" : e.locationName ?? "To be announced" }}</b>
            <a v-if="e.isOnline && e.onlineUrl" :href="e.onlineUrl" target="_blank" rel="noopener noreferrer" class="link">Join link</a>
            <span v-else class="muted">{{ e.locationAddress ?? "" }}</span>
          </div>
          <div>
            <span class="mono faint">Entry</span>
            <b>{{ e.isFree ? (e.registrationUrl ? "Free, sign-up needed" : "Free") : e.priceInfo ?? "Ticket" }}</b>
            <span class="muted">{{ e.isFree ? "Bring your student ID" : "Tickets from the organiser" }}</span>
          </div>
          <div>
            <span class="mono faint">Language</span>
            <b>{{ LANG[e.language] ?? e.language }}</b>
            <span class="muted">Reminder 2 h before in .ics</span>
          </div>
        </div>

        <section class="stack gap-12">
          <h2 class="h2">About</h2>
          <p class="muted" style="margin: 0; font-size: 16px; max-width: 620px; white-space: pre-line">
            {{ e.description ?? e.summary ?? "No description yet." }}
          </p>
          <div class="chips">
            <RouterLink v-for="c in e.categories" :key="c" :to="{ path: '/search', query: { categories: c } }" class="tag">
              {{ catalog.catName(c) }}
            </RouterLink>
          </div>
        </section>

        <section v-if="e.similar.length" class="stack gap-12">
          <h2 class="h2">Similar events</h2>
          <div class="card list"><EventRow v-for="x in e.similar" :key="x.id" :e="x" /></div>
        </section>
      </div>
    </div>
  </div>
</template>
