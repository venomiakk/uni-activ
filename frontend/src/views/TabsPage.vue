<template>
  <ion-page>
    <ion-tabs>
      <ion-router-outlet />
      <ion-tab-bar slot="bottom">
        <ion-tab-button tab="feed" href="/tabs/feed">
          <ion-icon aria-hidden="true" :icon="compassOutline" />
          <ion-label>Feed</ion-label>
        </ion-tab-button>

        <ion-tab-button tab="organisations" href="/tabs/organisations">
          <ion-icon aria-hidden="true" :icon="peopleOutline" />
          <ion-label>Orgs</ion-label>
        </ion-tab-button>

        <ion-tab-button tab="saved" href="/tabs/saved">
          <ion-icon aria-hidden="true" :icon="bookmarkOutline" />
          <ion-label>Saved</ion-label>
        </ion-tab-button>

        <ion-tab-button tab="profile" href="/tabs/profile">
          <ion-icon aria-hidden="true" :icon="optionsOutline" />
          <ion-label>Interests</ion-label>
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
  bookmarkOutline,
  compassOutline,
  optionsOutline,
  peopleOutline,
} from 'ionicons/icons';
</script>
