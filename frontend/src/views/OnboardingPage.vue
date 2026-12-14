<template>
  <ion-page>
    <ion-content :fullscreen="true" class="ua-onboarding-content">
      <div class="ua-onboarding">
        <!-- Progress bar & step header -->
        <header class="ua-onboarding__top">
          <div class="ua-progress" aria-label="Onboarding step 2 of 3">
            <span class="ua-progress__seg is-filled" />
            <span class="ua-progress__seg is-filled" />
            <span class="ua-progress__seg" />
          </div>

          <div class="ua-onboarding__meta-row">
            <span class="ua-eyebrow">STEP 2 OF 3 · INTERESTS</span>
            <div class="ua-onboarding__meta-actions">
              <ThemeToggle />
              <button type="button" class="ua-skip-btn" @click="finishOnboarding">
                Skip
              </button>
            </div>
          </div>
        </header>

        <!-- Headline -->
        <section class="ua-onboarding__hero">
          <h1 class="ua-onboarding__headline">
            <span class="ua-display-bold">What gets you</span>
            <span class="ua-display-bold">out of the</span>
            <span class="ua-display-light">lecture hall?</span>
          </h1>
          <p class="ua-onboarding__subtitle">
            Pick three or more. Your feed is built only from these — change them any time.
          </p>
        </section>

        <!-- Interest chips -->
        <section class="ua-chips" aria-label="Interest categories">
          <button
            v-for="cat in INTEREST_CATEGORIES"
            :key="cat.slug"
            type="button"
            class="ua-chip"
            :class="{ 'is-selected': isSelected(cat.slug) }"
            :aria-pressed="isSelected(cat.slug)"
            @click="profileStore.toggleInterest(cat.slug)"
          >
            <ion-icon
              v-if="isSelected(cat.slug)"
              :icon="checkmarkOutline"
              class="ua-chip__check"
              aria-hidden="true"
            />
            <span class="ua-chip__label">{{ cat.label }}</span>
            <span class="ua-chip__count ua-mono">{{ cat.count }}</span>
          </button>
        </section>

        <!-- Notification preference -->
        <section class="ua-notif" aria-label="Notification preference">
          <span class="ua-eyebrow">NOTIFICATIONS</span>
          <h2 class="ua-notif__title">How loud should we be?</h2>
          <p class="ua-notif__desc">
            72% of TUL students we surveyed hate notification spam — so quiet is the default.
          </p>

          <div class="ua-notif__grid">
            <button
              v-for="option in NOTIFICATION_OPTIONS"
              :key="option.mode"
              type="button"
              class="ua-notif-card"
              :class="{ 'is-selected': profileStore.profile.notificationMode === option.mode }"
              :aria-pressed="profileStore.profile.notificationMode === option.mode"
              @click="profileStore.setNotificationMode(option.mode)"
            >
              <span class="ua-notif-card__title">{{ option.title }}</span>
              <span class="ua-notif-card__sub ua-mono">{{ option.sub }}</span>
            </button>
          </div>
        </section>

        <!-- Bottom CTA -->
        <footer class="ua-onboarding__footer">
          <button type="button" class="ua-cta-btn" @click="finishOnboarding">
            <span class="ua-cta-btn__label">Build my feed</span>
            <span class="ua-cta-btn__right">
              <span class="ua-cta-btn__count ua-mono">
                {{ profileStore.profile.interests.length }} PICKED
              </span>
              <ion-icon :icon="arrowForwardOutline" aria-hidden="true" />
            </span>
          </button>
        </footer>
      </div>
    </ion-content>
  </ion-page>
</template>

<script setup lang="ts">
import { IonContent, IonIcon, IonPage } from '@ionic/vue';
import { arrowForwardOutline, checkmarkOutline } from 'ionicons/icons';
import { useRouter } from 'vue-router';

import ThemeToggle from '@/components/ThemeToggle.vue';
import { INTEREST_CATEGORIES } from '@/services/mockEvents';
import { useProfileStore } from '@/stores/profile';
import type { NotificationMode } from '@/types/profile';

const NOTIFICATION_OPTIONS: Array<{
  mode: NotificationMode;
  title: string;
  sub: string;
}> = [
  { mode: 'quiet', title: 'Quiet digest', sub: '08:00 DAILY' },
  { mode: 'saved', title: 'Saved only', sub: '2 H BEFORE' },
  { mode: 'all', title: 'Everything', sub: 'REAL TIME' },
];

const profileStore = useProfileStore();
const router = useRouter();

function isSelected(slug: string): boolean {
  return profileStore.profile.interests.includes(slug);
}

function finishOnboarding(): void {
  profileStore.completeOnboarding();
  void router.push('/tabs/feed');
}
</script>

<style scoped>
.ua-onboarding-content {
  --background: var(--ua-bg);
}

.ua-onboarding {
  max-width: 440px;
  min-height: 100%;
  margin: 0 auto;
  padding: calc(env(safe-area-inset-top, 16px) + 18px) 24px
    calc(env(safe-area-inset-bottom, 16px) + 24px);
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.ua-onboarding__top {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.ua-progress {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
}

.ua-progress__seg {
  height: 4px;
  border-radius: var(--ua-radius-pill);
  background: var(--ua-line);
}

.ua-progress__seg.is-filled {
  background: var(--ua-accent);
}

.ua-onboarding__meta-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.ua-onboarding__meta-actions {
  display: inline-flex;
  align-items: center;
  gap: 12px;
}

.ua-skip-btn {
  border: 0;
  background: transparent;
  padding: 4px 2px;
  font-family: var(--ua-font-sans);
  font-size: 13px;
  font-weight: 700;
  color: var(--ua-fg-3);
  cursor: pointer;
}

.ua-skip-btn:hover {
  color: var(--ua-fg);
}

.ua-onboarding__hero {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.ua-onboarding__headline {
  margin: 0;
  display: flex;
  flex-direction: column;
  font-size: 40px;
}

.ua-onboarding__subtitle {
  margin: 0;
  font-size: 15px;
  line-height: 1.4;
  color: var(--ua-fg-2);
  max-width: 310px;
}

.ua-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 10px 8px;
}

.ua-chip {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  height: 38px;
  padding: 0 14px;
  border-radius: 10px;
  border: 1px solid var(--ua-line);
  background: var(--ua-surface);
  color: var(--ua-fg);
  font-family: var(--ua-font-sans);
  font-size: 14px;
  font-weight: 700;
  cursor: pointer;
  transition: background-color 0.15s ease, border-color 0.15s ease, color 0.15s ease;
}

.ua-chip.is-selected {
  background: var(--ua-accent);
  border-color: var(--ua-accent);
  color: #ffffff;
}

.ua-chip__check {
  font-size: 15px;
  flex-shrink: 0;
}

.ua-chip__count {
  font-size: 10px;
  color: var(--ua-fg-3);
}

.ua-chip.is-selected .ua-chip__count {
  color: var(--ua-accent-muted);
}

.ua-notif {
  display: flex;
  flex-direction: column;
  gap: 6px;
  margin-top: 4px;
}

.ua-notif__title {
  margin: 2px 0 0;
  font-size: 22px;
  font-weight: 700;
  color: var(--ua-fg);
}

.ua-notif__desc {
  margin: 0 0 10px;
  font-size: 13px;
  line-height: 1.4;
  color: var(--ua-fg-3);
}

.ua-notif__grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
}

.ua-notif-card {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 4px;
  padding: 10px 10px;
  border-radius: var(--ua-radius-md);
  border: 1.5px solid var(--ua-line);
  background: var(--ua-surface);
  text-align: left;
  cursor: pointer;
  transition: border-color 0.15s ease, background-color 0.15s ease;
}

.ua-notif-card.is-selected {
  background: var(--ua-accent-soft);
  border-color: var(--ua-accent);
}

.ua-notif-card__title {
  font-family: var(--ua-font-sans);
  font-size: 13.5px;
  font-weight: 700;
  color: var(--ua-fg);
}

.ua-notif-card.is-selected .ua-notif-card__title {
  color: var(--ua-accent-soft-fg);
}

.ua-notif-card__sub {
  font-size: 8.5px;
  letter-spacing: 0.04em;
  color: var(--ua-fg-3);
}

.ua-notif-card.is-selected .ua-notif-card__sub {
  color: var(--ua-accent-text);
}

.ua-onboarding__footer {
  margin-top: auto;
  padding-top: 8px;
}

.ua-cta-btn {
  width: 100%;
  height: 54px;
  padding: 0 20px;
  border: 0;
  border-radius: var(--ua-radius-lg);
  background: var(--ua-accent);
  color: #ffffff;
  display: flex;
  align-items: center;
  justify-content: space-between;
  cursor: pointer;
  font-family: var(--ua-font-sans);
  transition: filter 0.15s ease;
}

.ua-cta-btn:hover {
  filter: brightness(1.06);
}

.ua-cta-btn__label {
  font-size: 17px;
  font-weight: 700;
}

.ua-cta-btn__right {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  font-size: 18px;
}

.ua-cta-btn__count {
  font-size: 10px;
  letter-spacing: 0.06em;
  color: var(--ua-accent-muted);
}
</style>
