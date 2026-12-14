<template>
  <ion-page>
    <ion-header :translucent="true">
      <ion-toolbar>
        <ion-title>Organisations</ion-title>
      </ion-toolbar>
    </ion-header>

    <ion-content :fullscreen="true" class="ion-padding">
      <ion-card>
        <ion-card-header>
          <ion-card-title>Organisation Directory</ion-card-title>
          <ion-card-subtitle>Followed: {{ profileStore.profile.followedOrgIds.length }}</ion-card-subtitle>
        </ion-card-header>
        <ion-card-content>
          Student clubs, faculties, and Student Council listings will appear here once
          the API contract (<code>02-api-contract.md</code>) is implemented.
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
