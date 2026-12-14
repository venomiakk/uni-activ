<template>
  <ion-page>
    <ion-header>
      <ion-toolbar class="ua-stub-toolbar">
        <ion-title>Me &amp; Preferences</ion-title>
      </ion-toolbar>
    </ion-header>

    <ion-content :fullscreen="true" class="ion-padding">
      <div class="ua-me-wrap">
        <section class="ua-me-card">
          <div class="ua-me-card__row">
            <div>
              <span class="ua-eyebrow">ACCOUNT-FREE PROFILE</span>
              <h2>Stored on this device</h2>
            </div>
            <ThemeToggle />
          </div>
          <p class="ua-me-card__desc">
            {{ profileStore.profile.interests.length }} interests picked ·
            {{ profileStore.profile.savedEventIds.length }} saved events
          </p>
          <button type="button" class="ua-me-btn" @click="router.push('/onboarding')">
            Open Onboarding &amp; Interests
          </button>
        </section>
      </div>
    </ion-content>
  </ion-page>
</template>

<script setup lang="ts">
import { IonContent, IonHeader, IonPage, IonTitle, IonToolbar } from '@ionic/vue';
import { useRouter } from 'vue-router';

import ThemeToggle from '@/components/ThemeToggle.vue';
import { useProfileStore } from '@/stores/profile';

const profileStore = useProfileStore();
const router = useRouter();
</script>

<style scoped>
.ua-stub-toolbar {
  --border-color: var(--ua-accent);
  --border-width: 0 0 2px 0;
}

.ua-me-wrap {
  max-width: 560px;
  margin: 16px auto;
}

.ua-me-card {
  padding: 20px;
  border-radius: var(--ua-radius-lg);
  border: 1px solid var(--ua-line);
  background: var(--ua-surface);
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.ua-me-card__row {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

.ua-me-card h2 {
  margin: 6px 0 0;
  font-size: 22px;
  font-weight: 700;
}

.ua-me-card__desc {
  margin: 0;
  color: var(--ua-fg-2);
  font-size: 14px;
}

.ua-me-btn {
  align-self: flex-start;
  height: 42px;
  padding: 0 18px;
  border: 0;
  border-radius: 10px;
  background: var(--ua-accent);
  color: #ffffff;
  font-family: var(--ua-font-sans);
  font-size: 14px;
  font-weight: 700;
  cursor: pointer;
}
</style>
