<template>
  <ion-page>
    <!-- Red-underlined top navigation bar (WIKAMP-inspired UniActiv shell) -->
    <header class="ua-topbar">
      <div class="ua-topbar__inner">
        <UniActivLogo />

        <div class="ua-topbar__search">
          <ion-icon :icon="searchOutline" class="ua-topbar__search-icon" aria-hidden="true" />
          <input
            v-model="searchQuery"
            type="search"
            class="ua-topbar__search-input"
            placeholder="Search events, clubs, places…"
            aria-label="Search events, clubs, places"
          />
          <span class="ua-kbd ua-mono">CTRL K</span>
        </div>

        <div class="ua-topbar__actions">
          <ThemeToggle />
          <button
            type="button"
            class="ua-icon-btn"
            aria-label="Notification preferences"
            @click="goToOnboarding"
          >
            <ion-icon :icon="notificationsOutline" aria-hidden="true" />
            <span class="ua-icon-btn__dot" />
          </button>
          <button
            type="button"
            class="ua-avatar-btn"
            aria-label="Edit interests and profile"
            @click="goToOnboarding"
          >
            {{ profileBadgeLabel }}
          </button>
        </div>
      </div>
    </header>

    <ion-content :fullscreen="true" class="ua-feed-content">
      <div class="ua-shell">
        <!-- Desktop Left Sidebar (D01) -->
        <aside class="ua-sidebar" aria-label="Primary navigation">
          <nav class="ua-nav">
            <button
              type="button"
              class="ua-nav__item is-active"
              @click="router.push('/tabs/feed')"
            >
              <ion-icon :icon="homeOutline" aria-hidden="true" />
              <span>Feed</span>
            </button>
            <button
              type="button"
              class="ua-nav__item"
              @click="router.push('/tabs/search')"
            >
              <ion-icon :icon="searchOutline" aria-hidden="true" />
              <span>Search</span>
            </button>
            <button
              type="button"
              class="ua-nav__item"
              @click="router.push('/tabs/calendar')"
            >
              <ion-icon :icon="calendarOutline" aria-hidden="true" />
              <span>Calendar</span>
            </button>
            <button
              type="button"
              class="ua-nav__item"
              @click="router.push('/tabs/clubs')"
            >
              <ion-icon :icon="gridOutline" aria-hidden="true" />
              <span>Clubs</span>
            </button>
            <button
              type="button"
              class="ua-nav__item"
              @click="router.push('/tabs/me')"
            >
              <ion-icon :icon="bookmarkOutline" aria-hidden="true" />
              <span>Saved</span>
              <span class="ua-nav__pill ua-mono">{{ profileStore.profile.savedEventIds.length }}</span>
            </button>
          </nav>

          <div class="ua-sidebar__section">
            <span class="ua-eyebrow">YOUR INTERESTS</span>
            <ul class="ua-interest-list">
              <li v-for="cat in displayedSidebarInterests" :key="cat.slug" class="ua-interest-list__row">
                <span class="ua-interest-list__dot" :style="{ backgroundColor: cat.dotColor }" />
                <span class="ua-interest-list__name">{{ cat.label }}</span>
                <span class="ua-interest-list__count ua-mono">{{ cat.count }}</span>
              </li>
            </ul>
            <button type="button" class="ua-link-btn" @click="goToOnboarding">
              + Edit interests
            </button>
          </div>

          <button type="button" class="ua-outline-btn" @click="goToOnboarding">
            <ion-icon :icon="addOutline" aria-hidden="true" />
            <span>Suggest an event</span>
          </button>

          <button type="button" class="ua-digest-card" @click="goToOnboarding">
            <ion-icon :icon="notificationsOutline" class="ua-digest-card__icon" aria-hidden="true" />
            <span class="ua-digest-card__body">
              <span class="ua-digest-card__title">{{ notificationLabel }}</span>
              <span class="ua-digest-card__sub ua-mono">{{ notificationSubLabel }} · EDIT</span>
            </span>
          </button>
        </aside>

        <!-- Main Center Column (M02 Mobile + D01 Desktop) -->
        <main class="ua-main">
          <div class="ua-main__header">
            <span class="ua-eyebrow ua-eyebrow--mobile">WED 13 MAY · WEEK 11</span>
            <span class="ua-eyebrow ua-eyebrow--desktop">
              WEDNESDAY, 13 MAY 2026 — WEEK 11 OF THE SUMMER SEMESTER
            </span>
            <h1 class="ua-main__headline">
              <span class="ua-display-bold">Six things worth</span>
              <span class="ua-display-light">skipping a nap for.</span>
            </h1>
          </div>

          <!-- Segmented filter tabs -->
          <div class="ua-tabs-row">
            <div class="ua-segmented" role="tablist" aria-label="Feed filter">
              <button
                v-for="tab in FEED_TABS"
                :key="tab.id"
                type="button"
                role="tab"
                class="ua-segmented__btn"
                :class="{
                  'is-active': activeTab === tab.id,
                  'ua-desktop-only': tab.desktopOnly,
                }"
                :aria-selected="activeTab === tab.id"
                @click="activeTab = tab.id"
              >
                {{ tab.label }}
              </button>
            </div>
            <span class="ua-sort-label ua-desktop-only">Sort: relevance ▾</span>
          </div>

          <!-- Featured Hero Bento (1 hero on mobile, 1+2 bento on desktop) -->
          <section v-if="heroEvent" class="ua-featured-grid" aria-label="Featured events">
            <article class="ua-hero-card">
              <EventPoster :variant="heroEvent.poster" class="ua-hero-card__poster" />
              <div class="ua-hero-card__overlay">
                <div class="ua-hero-card__top">
                  <span class="ua-date-pill ua-mono">{{ heroEvent.dateBadge }}</span>
                  <button
                    type="button"
                    class="ua-bookmark-circle"
                    :class="{ 'is-saved': profileStore.isSavedEvent(heroEvent.id) }"
                    :aria-label="`Save ${heroEvent.title}`"
                    @click="profileStore.toggleSavedEvent(heroEvent.id)"
                  >
                    <ion-icon
                      :icon="profileStore.isSavedEvent(heroEvent.id) ? bookmark : bookmarkOutline"
                      aria-hidden="true"
                    />
                  </button>
                </div>

                <div class="ua-hero-card__bottom">
                  <h2 class="ua-hero-card__title">
                    <span class="ua-hero-card__title-bold">
                      {{ heroEvent.titleLine1 ?? heroEvent.title }}
                    </span>
                    <span v-if="heroEvent.titleLine2" class="ua-hero-card__title-light">
                      {{ heroEvent.titleLine2 }}
                    </span>
                  </h2>
                  <p class="ua-hero-card__meta ua-mono">{{ heroEvent.venueMeta }}</p>
                </div>
              </div>
            </article>

            <!-- Secondary 2 stacked cards (Desktop D01) -->
            <div v-if="secondaryFeatured.length > 0" class="ua-secondary-stack ua-desktop-only">
              <article
                v-for="item in secondaryFeatured"
                :key="item.id"
                class="ua-secondary-card"
              >
                <EventPoster :variant="item.poster" class="ua-hero-card__poster" />
                <div class="ua-secondary-card__overlay">
                  <div class="ua-hero-card__top">
                    <span class="ua-date-pill ua-mono">{{ item.dateBadge }}</span>
                    <button
                      type="button"
                      class="ua-bookmark-circle ua-bookmark-circle--sm"
                      :class="{ 'is-saved': profileStore.isSavedEvent(item.id) }"
                      :aria-label="`Save ${item.title}`"
                      @click="profileStore.toggleSavedEvent(item.id)"
                    >
                      <ion-icon
                        :icon="profileStore.isSavedEvent(item.id) ? bookmark : bookmarkOutline"
                        aria-hidden="true"
                      />
                    </button>
                  </div>
                  <div class="ua-secondary-card__bottom">
                    <h3 class="ua-secondary-card__title">
                      {{ item.titleLine1 ?? item.title }}
                    </h3>
                    <p class="ua-hero-card__meta ua-mono">{{ item.venueMeta }}</p>
                  </div>
                </div>
              </article>
            </div>
          </section>

          <!-- Mobile "Why this" attribution row (M02) -->
          <div v-if="heroEvent" class="ua-why-row ua-mobile-only">
            <span class="ua-why-row__reason">
              <ion-icon :icon="sparklesOutline" class="ua-why-row__sparkle" aria-hidden="true" />
              <span>{{ getInterestReason(heroEvent, profileStore.profile.interests) }}</span>
            </span>
            <span class="ua-why-row__sources ua-mono">
              <ion-icon :icon="logoInstagram" aria-hidden="true" />
              <ion-icon :icon="logoFacebook" aria-hidden="true" />
              <span>{{ heroEvent.sourceCount }} POSTS</span>
            </span>
          </div>

          <!-- Upcoming list (M02 "This week" / D01 "Coming up this week") -->
          <section class="ua-upcoming" aria-label="Upcoming events">
            <div class="ua-upcoming__header">
              <h2 class="ua-upcoming__title">
                <span class="ua-mobile-only">This week</span>
                <span class="ua-desktop-only">Coming up this week</span>
              </h2>
              <button
                type="button"
                class="ua-link-btn"
                @click="activeTab = 'this-week'"
              >
                <span class="ua-mobile-only">See all</span>
                <span class="ua-desktop-only">See all {{ MOCK_EVENTS.length }} →</span>
              </button>
            </div>

            <div class="ua-event-list">
              <article
                v-for="item in upcomingEvents"
                :key="item.id"
                class="ua-event-row"
              >
                <div class="ua-event-row__date">
                  <span class="ua-event-row__day">{{ item.dayNumber }}</span>
                  <span class="ua-event-row__dow ua-mono">{{ item.dayShort }}</span>
                </div>

                <div class="ua-event-row__thumb ua-desktop-only">
                  <EventPoster :variant="item.poster" />
                </div>

                <div class="ua-event-row__info">
                  <h3 class="ua-event-row__title">{{ item.title }}</h3>
                  <p class="ua-event-row__meta ua-mono">{{ item.timeMeta }}</p>
                  <p class="ua-event-row__org ua-mobile-only">{{ item.organiserName }}</p>
                </div>

                <div class="ua-event-row__tags ua-desktop-only">
                  <span
                    v-for="label in item.categoryLabels"
                    :key="label"
                    class="ua-tag-chip"
                  >
                    {{ label }}
                  </span>
                </div>

                <button
                  type="button"
                  class="ua-bookmark-icon"
                  :class="{ 'is-saved': profileStore.isSavedEvent(item.id) }"
                  :aria-label="`Save ${item.title}`"
                  @click="profileStore.toggleSavedEvent(item.id)"
                >
                  <ion-icon
                    :icon="profileStore.isSavedEvent(item.id) ? bookmark : bookmarkOutline"
                    aria-hidden="true"
                  />
                </button>
              </article>
            </div>
          </section>
        </main>

        <!-- Desktop Right Rail (D01) -->
        <aside class="ua-rail" aria-label="Calendar and saved events">
          <!-- Mini May 2026 Calendar -->
          <section class="ua-card ua-mini-cal">
            <div class="ua-mini-cal__head">
              <h2 class="ua-mini-cal__title">
                May <span class="ua-mini-cal__year">2026</span>
              </h2>
              <div class="ua-mini-cal__nav">
                <ion-icon :icon="chevronBackOutline" aria-hidden="true" />
                <ion-icon :icon="chevronForwardOutline" aria-hidden="true" />
              </div>
            </div>
            <div class="ua-mini-cal__grid ua-mono">
              <span v-for="d in WEEKDAYS" :key="d" class="ua-mini-cal__dow">{{ d }}</span>
              <span
                v-for="cell in MAY_CALENDAR"
                :key="cell.key"
                class="ua-mini-cal__day"
                :class="{
                  'is-muted': cell.muted,
                  'is-today': cell.today,
                }"
              >
                {{ cell.day }}
                <span v-if="cell.dot" class="ua-mini-cal__dot" />
              </span>
            </div>
          </section>

          <!-- Tuned to you card -->
          <section class="ua-tuned-card">
            <div class="ua-tuned-card__head">
              <ion-icon :icon="sparklesOutline" aria-hidden="true" />
              <h2>Tuned to you</h2>
            </div>
            <p class="ua-tuned-card__body">
              Ranked by {{ tunedSummary }} — no accounts, no paid boosts.
            </p>
            <button type="button" class="ua-tuned-card__cta" @click="goToOnboarding">
              Tune my feed →
            </button>
          </section>

          <!-- Saved events card -->
          <section class="ua-card ua-saved-card">
            <div class="ua-saved-card__head">
              <h2>Saved</h2>
              <span class="ua-saved-card__export">Export .ics</span>
            </div>

            <ul v-if="savedEventItems.length > 0" class="ua-saved-list">
              <li v-for="evt in savedEventItems" :key="evt.id" class="ua-saved-list__item">
                <span class="ua-saved-list__bar" />
                <div class="ua-saved-list__body">
                  <span class="ua-saved-list__time ua-mono">{{ evt.savedTimeLabel }}</span>
                  <span class="ua-saved-list__title">{{ evt.title }}</span>
                </div>
              </li>
            </ul>
            <p v-else class="ua-saved-empty">
              Tap the bookmark icon on any event to save it on this device.
            </p>
          </section>
        </aside>
      </div>
    </ion-content>
  </ion-page>
</template>

<script setup lang="ts">
import { IonContent, IonIcon, IonPage } from '@ionic/vue';
import {
  addOutline,
  bookmark,
  bookmarkOutline,
  calendarOutline,
  chevronBackOutline,
  chevronForwardOutline,
  gridOutline,
  homeOutline,
  logoFacebook,
  logoInstagram,
  notificationsOutline,
  searchOutline,
  sparklesOutline,
} from 'ionicons/icons';
import { computed, ref } from 'vue';
import { useRouter } from 'vue-router';

import EventPoster from '@/components/EventPoster.vue';
import ThemeToggle from '@/components/ThemeToggle.vue';
import UniActivLogo from '@/components/UniActivLogo.vue';
import {
  filterAndRankEvents,
  getInterestReason,
  INTEREST_CATEGORIES,
  MOCK_EVENTS,
} from '@/services/mockEvents';
import { useProfileStore } from '@/stores/profile';
import type { FeedTab } from '@/types/events';

const FEED_TABS: Array<{ id: FeedTab; label: string; desktopOnly?: boolean }> = [
  { id: 'for-you', label: 'For you' },
  { id: 'this-week', label: 'This week' },
  { id: 'weekend', label: 'Weekend', desktopOnly: true },
  { id: 'following', label: 'Clubs I follow' },
];

const WEEKDAYS = ['M', 'T', 'W', 'T', 'F', 'S', 'S'];

const MAY_CALENDAR = [
  { key: 'p27', day: 27, muted: true },
  { key: 'p28', day: 28, muted: true },
  { key: 'p29', day: 29, muted: true },
  { key: 'p30', day: 30, muted: true },
  { key: 'm1', day: 1 },
  { key: 'm2', day: 2 },
  { key: 'm3', day: 3 },
  { key: 'm4', day: 4 },
  { key: 'm5', day: 5 },
  { key: 'm6', day: 6 },
  { key: 'm7', day: 7, dot: true },
  { key: 'm8', day: 8 },
  { key: 'm9', day: 9 },
  { key: 'm10', day: 10 },
  { key: 'm11', day: 11 },
  { key: 'm12', day: 12 },
  { key: 'm13', day: 13, today: true },
  { key: 'm14', day: 14, dot: true },
  { key: 'm15', day: 15, dot: true },
  { key: 'm16', day: 16, dot: true },
  { key: 'm17', day: 17 },
  { key: 'm18', day: 18 },
  { key: 'm19', day: 19, dot: true },
  { key: 'm20', day: 20 },
  { key: 'm21', day: 21 },
  { key: 'm22', day: 22 },
  { key: 'm23', day: 23, dot: true },
  { key: 'm24', day: 24 },
  { key: 'm25', day: 25 },
  { key: 'm26', day: 26 },
  { key: 'm27', day: 27 },
  { key: 'm28', day: 28 },
  { key: 'm29', day: 29 },
  { key: 'm30', day: 30 },
  { key: 'm31', day: 31 },
];

const profileStore = useProfileStore();
const router = useRouter();

const activeTab = ref<FeedTab>('for-you');
const searchQuery = ref('');

const rankedEvents = computed(() =>
  filterAndRankEvents(MOCK_EVENTS, profileStore.profile, activeTab.value, searchQuery.value),
);

const heroEvent = computed(() => rankedEvents.value[0] ?? MOCK_EVENTS[0]);

const secondaryFeatured = computed(() =>
  rankedEvents.value.filter((evt) => evt.id !== heroEvent.value?.id).slice(0, 2),
);

const upcomingEvents = computed(() =>
  rankedEvents.value.filter((evt) => evt.id !== heroEvent.value?.id).slice(0, 4),
);

const displayedSidebarInterests = computed(() => {
  if (profileStore.profile.interests.length === 0) {
    return INTEREST_CATEGORIES.slice(0, 4);
  }
  return INTEREST_CATEGORIES.filter((cat) =>
    profileStore.profile.interests.includes(cat.slug),
  ).slice(0, 5);
});

const savedEventItems = computed(() =>
  MOCK_EVENTS.filter((evt) => profileStore.profile.savedEventIds.includes(evt.id)),
);

const profileBadgeLabel = computed(() => {
  const count = profileStore.profile.interests.length;
  return count > 0 ? `${count}` : 'UA';
});

const tunedSummary = computed(() => {
  const labels = INTEREST_CATEGORIES.filter((cat) =>
    profileStore.profile.interests.includes(cat.slug),
  )
    .map((cat) => cat.label)
    .slice(0, 3);
  return labels.length > 0 ? labels.join(', ') : 'Tech & AI, Hackathons and Careers';
});

const notificationLabel = computed(() => {
  if (profileStore.profile.notificationMode === 'saved') return 'Saved only';
  if (profileStore.profile.notificationMode === 'all') return 'Everything';
  return 'Quiet digest';
});

const notificationSubLabel = computed(() => {
  if (profileStore.profile.notificationMode === 'saved') return '2 H BEFORE';
  if (profileStore.profile.notificationMode === 'all') return 'REAL TIME';
  return 'DAILY AT 08:00';
});

function goToOnboarding(): void {
  void router.push('/onboarding');
}
</script>

<style scoped>
.ua-topbar {
  position: relative;
  z-index: 10;
  background: var(--ua-surface);
  border-bottom: 2px solid var(--ua-accent);
  padding-top: env(safe-area-inset-top, 0px);
}

.ua-topbar__inner {
  max-width: 1440px;
  height: 60px;
  margin: 0 auto;
  padding: 0 20px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.ua-topbar__search {
  display: none;
  flex: 1;
  max-width: 480px;
  height: 38px;
  padding: 0 12px;
  border-radius: 10px;
  border: 1px solid var(--ua-line);
  background: var(--ua-bg);
  align-items: center;
  gap: 8px;
}

.ua-topbar__search-icon {
  font-size: 16px;
  color: var(--ua-fg-3);
}

.ua-topbar__search-input {
  flex: 1;
  border: 0;
  outline: 0;
  background: transparent;
  color: var(--ua-fg);
  font-family: var(--ua-font-sans);
  font-size: 14px;
}

.ua-topbar__search-input::placeholder {
  color: var(--ua-fg-3);
}

.ua-kbd {
  font-size: 9px;
  padding: 3px 6px;
  border-radius: 5px;
  border: 1px solid var(--ua-line);
  color: var(--ua-fg-3);
}

.ua-topbar__actions {
  display: inline-flex;
  align-items: center;
  gap: 12px;
}

.ua-icon-btn {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 34px;
  height: 34px;
  border: 0;
  border-radius: 50%;
  background: transparent;
  color: var(--ua-fg);
  font-size: 19px;
  cursor: pointer;
}

.ua-icon-btn__dot {
  position: absolute;
  top: 6px;
  right: 7px;
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--ua-accent-text);
}

.ua-avatar-btn {
  width: 34px;
  height: 34px;
  border-radius: 50%;
  border: 1px solid var(--ua-accent-soft);
  background: var(--ua-accent-soft);
  color: var(--ua-accent-text);
  font-family: var(--ua-font-sans);
  font-size: 13px;
  font-weight: 700;
  cursor: pointer;
}

.ua-feed-content {
  --background: var(--ua-bg);
}

.ua-shell {
  max-width: 1440px;
  margin: 0 auto;
  padding: 20px 20px 32px;
  display: grid;
  grid-template-columns: 1fr;
  gap: 24px;
}

.ua-sidebar,
.ua-rail,
.ua-desktop-only,
.ua-eyebrow--desktop {
  display: none;
}

.ua-main {
  display: flex;
  flex-direction: column;
  gap: 18px;
  min-width: 0;
}

.ua-main__header {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.ua-main__headline {
  margin: 0;
  display: flex;
  flex-direction: column;
  font-size: 32px;
}

.ua-tabs-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.ua-segmented {
  width: 100%;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  padding: 4px;
  border-radius: var(--ua-radius-md);
  background: var(--ua-surface-2);
  gap: 4px;
}

.ua-segmented__btn {
  height: 34px;
  border: 0;
  border-radius: 9px;
  background: transparent;
  color: var(--ua-fg-2);
  font-family: var(--ua-font-sans);
  font-size: 13.5px;
  font-weight: 400;
  cursor: pointer;
  transition: background-color 0.15s ease, color 0.15s ease;
}

.ua-segmented__btn.is-active {
  background: var(--ua-surface);
  color: var(--ua-fg);
  font-weight: 700;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.15);
}

.ua-sort-label {
  font-size: 12px;
  color: var(--ua-fg-2);
  white-space: nowrap;
}

/* Featured hero card */
.ua-featured-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 14px;
}

.ua-hero-card {
  position: relative;
  height: 246px;
  border-radius: var(--ua-radius-lg);
  overflow: hidden;
  border: 1px solid var(--ua-line);
}

.ua-hero-card__poster {
  position: absolute;
  inset: 0;
}

.ua-hero-card__overlay {
  position: relative;
  z-index: 1;
  height: 100%;
  padding: 16px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  background: linear-gradient(180deg, rgba(17, 19, 21, 0.1) 0%, rgba(17, 19, 21, 0.72) 100%);
}

.ua-hero-card__top {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.ua-date-pill {
  padding: 5px 10px;
  border-radius: 7px;
  background: #ffffff;
  color: #16181b;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.04em;
}

.ua-bookmark-circle {
  width: 34px;
  height: 34px;
  border-radius: 50%;
  border: 1px solid rgba(255, 255, 255, 0.2);
  background: rgba(17, 19, 21, 0.55);
  color: #ffffff;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  cursor: pointer;
}

.ua-bookmark-circle.is-saved {
  color: #ff7b73;
}

.ua-bookmark-circle--sm {
  width: 30px;
  height: 30px;
  font-size: 14px;
}

.ua-hero-card__title {
  margin: 0 0 6px;
  display: flex;
  flex-direction: column;
  font-size: 26px;
  line-height: 1.08;
  color: #f4f5f7;
}

.ua-hero-card__title-bold {
  font-weight: 700;
}

.ua-hero-card__title-light {
  font-weight: 300;
}

.ua-hero-card__meta {
  margin: 0;
  font-size: 9.5px;
  letter-spacing: 0.06em;
  color: #d2d6dc;
}

.ua-why-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-top: -6px;
}

.ua-why-row__reason {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  font-weight: 700;
  color: var(--ua-fg-2);
}

.ua-why-row__sparkle {
  color: var(--ua-accent-text);
  font-size: 14px;
}

.ua-why-row__sources {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 10px;
  color: var(--ua-fg-3);
}

/* Upcoming events list */
.ua-upcoming {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.ua-upcoming__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.ua-upcoming__title {
  margin: 0;
  font-size: 17px;
  font-weight: 700;
  color: var(--ua-fg);
}

.ua-link-btn {
  border: 0;
  background: transparent;
  padding: 0;
  font-family: var(--ua-font-sans);
  font-size: 13px;
  font-weight: 700;
  color: var(--ua-accent-text);
  cursor: pointer;
}

.ua-event-list {
  display: flex;
  flex-direction: column;
}

.ua-event-row {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 14px 0;
  border-bottom: 1px solid var(--ua-line);
}

.ua-event-row__date {
  width: 42px;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  line-height: 1;
}

.ua-event-row__day {
  font-size: 32px;
  font-weight: 300;
  color: var(--ua-fg);
}

.ua-event-row__dow {
  font-size: 9px;
  color: var(--ua-fg-3);
  margin-top: 2px;
}

.ua-event-row__info {
  flex: 1;
  min-width: 0;
}

.ua-event-row__title {
  margin: 0;
  font-size: 16px;
  font-weight: 700;
  color: var(--ua-fg);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.ua-event-row__meta {
  margin: 3px 0 0;
  font-size: 9.5px;
  color: var(--ua-fg-2);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.ua-event-row__org {
  margin: 2px 0 0;
  font-size: 13px;
  color: var(--ua-fg-3);
}

.ua-bookmark-icon {
  border: 0;
  background: transparent;
  padding: 6px;
  color: var(--ua-fg-3);
  font-size: 19px;
  cursor: pointer;
  flex-shrink: 0;
}

.ua-bookmark-icon.is-saved {
  color: var(--ua-accent-text);
}

/* Desktop D01 Layout (>= 1024px) */
@media (min-width: 1024px) {
  .ua-mobile-only,
  .ua-eyebrow--mobile {
    display: none !important;
  }

  .ua-desktop-only,
  .ua-eyebrow--desktop {
    display: inline-flex;
  }

  .ua-topbar__search {
    display: flex;
  }

  .ua-shell {
    padding: 0;
    grid-template-columns: 248px minmax(0, 1fr) 300px;
    gap: 0;
    min-height: calc(100vh - 62px);
  }

  .ua-sidebar {
    display: flex;
    flex-direction: column;
    gap: 24px;
    padding: 24px 16px;
    background: var(--ua-surface);
    border-right: 1px solid var(--ua-line);
  }

  .ua-nav {
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .ua-nav__item {
    position: relative;
    display: flex;
    align-items: center;
    gap: 12px;
    height: 40px;
    padding: 0 14px;
    border: 0;
    border-radius: 10px;
    background: transparent;
    color: var(--ua-fg-2);
    font-family: var(--ua-font-sans);
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    text-align: left;
  }

  .ua-nav__item.is-active {
    background: var(--ua-accent-soft);
    color: var(--ua-accent-soft-fg);
    font-weight: 700;
  }

  .ua-nav__item.is-active::before {
    content: '';
    position: absolute;
    left: 0;
    top: 9px;
    bottom: 9px;
    width: 3px;
    border-radius: 0 3px 3px 0;
    background: var(--ua-accent);
  }

  .ua-nav__pill {
    margin-left: auto;
    padding: 2px 7px;
    border-radius: var(--ua-radius-pill);
    background: var(--ua-surface-2);
    color: var(--ua-fg-2);
    font-size: 10px;
  }

  .ua-sidebar__section {
    display: flex;
    flex-direction: column;
    gap: 10px;
    padding: 0 6px;
  }

  .ua-interest-list {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .ua-interest-list__row {
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 13.5px;
    color: var(--ua-fg-2);
  }

  .ua-interest-list__dot {
    width: 7px;
    height: 7px;
    border-radius: 2px;
    flex-shrink: 0;
  }

  .ua-interest-list__count {
    margin-left: auto;
    font-size: 10px;
    color: var(--ua-fg-3);
  }

  .ua-outline-btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    height: 40px;
    border-radius: 10px;
    border: 1px solid var(--ua-line);
    background: transparent;
    color: var(--ua-fg);
    font-family: var(--ua-font-sans);
    font-size: 13.5px;
    font-weight: 600;
    cursor: pointer;
  }

  .ua-digest-card {
    margin-top: auto;
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 12px;
    border-radius: var(--ua-radius-md);
    border: 1px solid var(--ua-line);
    background: var(--ua-bg);
    text-align: left;
    cursor: pointer;
  }

  .ua-digest-card__icon {
    font-size: 16px;
    color: var(--ua-accent-text);
    flex-shrink: 0;
  }

  .ua-digest-card__body {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .ua-digest-card__title {
    font-size: 13px;
    font-weight: 700;
    color: var(--ua-fg);
  }

  .ua-digest-card__sub {
    font-size: 9px;
    color: var(--ua-fg-3);
  }

  .ua-main {
    padding: 28px 32px;
    gap: 22px;
  }

  .ua-main__headline {
    font-size: 46px;
  }

  .ua-segmented {
    width: auto;
    display: inline-flex;
  }

  .ua-segmented__btn {
    padding: 0 18px;
  }

  .ua-featured-grid {
    grid-template-columns: minmax(0, 1.6fr) minmax(240px, 1fr);
    gap: 16px;
  }

  .ua-hero-card {
    height: 312px;
  }

  .ua-secondary-stack {
    display: flex;
    flex-direction: column;
    gap: 14px;
  }

  .ua-secondary-card {
    position: relative;
    flex: 1;
    border-radius: var(--ua-radius-lg);
    overflow: hidden;
    border: 1px solid var(--ua-line);
  }

  .ua-secondary-card__overlay {
    position: relative;
    z-index: 1;
    height: 100%;
    padding: 14px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    background: linear-gradient(180deg, rgba(17, 19, 21, 0.05) 0%, rgba(17, 19, 21, 0.65) 100%);
  }

  .ua-secondary-card__title {
    margin: 0 0 2px;
    font-size: 20px;
    font-weight: 700;
    color: #ffffff;
  }

  .ua-event-list {
    background: var(--ua-surface);
    border: 1px solid var(--ua-line);
    border-radius: var(--ua-radius-lg);
    padding: 0 18px;
  }

  .ua-event-row:last-child {
    border-bottom: 0;
  }

  .ua-event-row__thumb {
    width: 60px;
    height: 46px;
    border-radius: 9px;
    overflow: hidden;
    flex-shrink: 0;
    border: 1px solid var(--ua-line);
  }

  .ua-event-row__tags {
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }

  .ua-tag-chip {
    padding: 4px 10px;
    border-radius: 7px;
    background: var(--ua-surface-2);
    color: var(--ua-fg-2);
    font-size: 11.5px;
    font-weight: 600;
  }

  /* Right rail */
  .ua-rail {
    display: flex;
    flex-direction: column;
    gap: 16px;
    padding: 28px 24px 28px 0;
  }

  .ua-card {
    padding: 16px;
    border-radius: var(--ua-radius-lg);
    border: 1px solid var(--ua-line);
    background: var(--ua-surface);
  }

  .ua-mini-cal__head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 12px;
  }

  .ua-mini-cal__title {
    margin: 0;
    font-size: 16px;
    font-weight: 700;
    color: var(--ua-fg);
  }

  .ua-mini-cal__year {
    font-weight: 400;
    color: var(--ua-fg-3);
  }

  .ua-mini-cal__nav {
    display: inline-flex;
    gap: 8px;
    color: var(--ua-fg-2);
  }

  .ua-mini-cal__grid {
    display: grid;
    grid-template-columns: repeat(7, 1fr);
    gap: 6px 2px;
    text-align: center;
    font-size: 11px;
  }

  .ua-mini-cal__dow {
    font-size: 9.5px;
    color: var(--ua-fg-3);
    padding-bottom: 4px;
  }

  .ua-mini-cal__day {
    position: relative;
    height: 26px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    border-radius: 6px;
    color: var(--ua-fg);
  }

  .ua-mini-cal__day.is-muted {
    color: var(--ua-fg-3);
    opacity: 0.45;
  }

  .ua-mini-cal__day.is-today {
    background: var(--ua-accent);
    color: #ffffff;
    font-weight: 700;
  }

  .ua-mini-cal__dot {
    position: absolute;
    bottom: 2px;
    width: 3px;
    height: 3px;
    border-radius: 50%;
    background: var(--ua-accent-text);
  }

  .ua-tuned-card {
    padding: 18px;
    border-radius: var(--ua-radius-lg);
    background: var(--ua-accent);
    color: #ffffff;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .ua-tuned-card__head {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .ua-tuned-card__head h2 {
    margin: 0;
    font-size: 16px;
    font-weight: 700;
  }

  .ua-tuned-card__body {
    margin: 0;
    font-size: 13px;
    line-height: 1.45;
    color: rgba(255, 255, 255, 0.88);
  }

  .ua-tuned-card__cta {
    align-self: flex-start;
    border: 0;
    background: transparent;
    padding: 2px 0;
    color: #ffffff;
    font-family: var(--ua-font-sans);
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
  }

  .ua-saved-card__head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 12px;
  }

  .ua-saved-card__head h2 {
    margin: 0;
    font-size: 16px;
    font-weight: 700;
    color: var(--ua-fg);
  }

  .ua-saved-card__export {
    font-size: 12px;
    font-weight: 700;
    color: var(--ua-accent-text);
  }

  .ua-saved-list {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .ua-saved-list__item {
    display: flex;
    gap: 10px;
  }

  .ua-saved-list__bar {
    width: 2.5px;
    border-radius: 2px;
    background: var(--ua-accent);
    flex-shrink: 0;
  }

  .ua-saved-list__body {
    display: flex;
    flex-direction: column;
    gap: 2px;
    min-width: 0;
  }

  .ua-saved-list__time {
    font-size: 9px;
    color: var(--ua-fg-3);
  }

  .ua-saved-list__title {
    font-size: 13.5px;
    font-weight: 700;
    color: var(--ua-fg);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .ua-saved-empty {
    margin: 0;
    font-size: 13px;
    line-height: 1.4;
    color: var(--ua-fg-3);
  }
}
</style>
