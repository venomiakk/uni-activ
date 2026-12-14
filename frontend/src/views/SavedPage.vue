<template>
  <ion-page>
    <ion-header :translucent="true">
      <ion-toolbar>
        <ion-title>Saved Events</ion-title>
      </ion-toolbar>
    </ion-header>

    <ion-content :fullscreen="true" class="ion-padding">
      <ion-card>
        <ion-card-header>
          <ion-card-title>Saved on This Device</ion-card-title>
          <ion-card-subtitle>{{ profileStore.profile.savedEventIds.length }} saved</ion-card-subtitle>
        </ion-card-header>
        <ion-card-content>
          Bookmarked events and <code>.ics</code> calendar export will be available here.
        </ion-card-content>
      </ion-card>
    </ion-content>
  </ion-page>
</template>

<script setup lang="ts">
import {
  IonCard,
  IonCardContent,
  IonCardHeader,
  IonCardSubtitle,
  IonCardTitle,
  IonContent,
  IonHeader,
  IonPage,
  IonTitle,
  IonToolbar,
} from '@ionic/vue';

import { useProfileStore } from '@/stores/profile';

const profileStore = useProfileStore();
</script>
