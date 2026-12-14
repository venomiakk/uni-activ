<template>
  <ion-page>
    <ion-tabs>
      <ion-router-outlet />
      <ion-tab-bar slot="bottom" class="ua-mobile-tab-bar">
        <ion-tab-button tab="feed" href="/tabs/feed">
          <ion-icon aria-hidden="true" :icon="homeOutline" />
          <ion-label>Feed</ion-label>
        </ion-tab-button>

        <ion-tab-button tab="search" href="/tabs/search">
          <ion-icon aria-hidden="true" :icon="searchOutline" />
          <ion-label>Search</ion-label>
        </ion-tab-button>

        <ion-tab-button tab="calendar" href="/tabs/calendar">
          <ion-icon aria-hidden="true" :icon="calendarOutline" />
          <ion-label>Calendar</ion-label>
        </ion-tab-button>

        <ion-tab-button tab="clubs" href="/tabs/clubs">
          <ion-icon aria-hidden="true" :icon="gridOutline" />
          <ion-label>Clubs</ion-label>
        </ion-tab-button>

        <ion-tab-button tab="me" href="/tabs/me">
          <ion-icon aria-hidden="true" :icon="personOutline" />
          <ion-label>Me</ion-label>
        </ion-tab-button>
      </ion-tab-bar>
    </ion-tabs>
  </ion-page>
</template>

<script setup lang="ts">
import {
  IonIcon,
  IonLabel,
  IonPage,
  IonRouterOutlet,
  IonTabBar,
  IonTabButton,
  IonTabs,
} from '@ionic/vue';
import {
  calendarOutline,
  gridOutline,
  homeOutline,
  personOutline,
  searchOutline,
} from 'ionicons/icons';
</script>

<style scoped>
.ua-mobile-tab-bar {
  --background: var(--ua-surface);
  --border: 1px solid var(--ua-line);
  height: 64px;
  padding-bottom: env(safe-area-inset-bottom, 0px);
}

.ua-mobile-tab-bar ion-tab-button {
  --color: var(--ua-fg-3);
  --color-selected: var(--ua-accent-text);
  font-family: var(--ua-font-sans);
  font-size: 11px;
}

.ua-mobile-tab-bar ion-tab-button.tab-selected::part(native) {
  font-weight: 700;
}
</style>
