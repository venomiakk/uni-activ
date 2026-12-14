<template>
  <ion-page>
    <ion-header :translucent="true">
      <ion-toolbar>
        <ion-title>Interests &amp; Profile</ion-title>
      </ion-toolbar>
    </ion-header>

    <ion-content :fullscreen="true" class="ion-padding">
      <ion-card>
        <ion-card-header>
          <ion-card-title>Account-Free Preferences</ion-card-title>
          <ion-card-subtitle>Stored locally on your device</ion-card-subtitle>
        </ion-card-header>
        <ion-card-content>
          <p class="ion-margin-bottom">
            Select topics to personalise your feed (no login required):
          </p>
          <div>
            <ion-chip
              v-for="topic in SAMPLE_TOPICS"
              :key="topic.slug"
              :color="isSelected(topic.slug) ? 'primary' : 'medium'"
              :outline="!isSelected(topic.slug)"
              @click="profileStore.toggleInterest(topic.slug)"
            >
              <ion-label>{{ topic.label }}</ion-label>
            </ion-chip>
          </div>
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
  IonChip,
  IonContent,
  IonHeader,
  IonLabel,
  IonPage,
  IonTitle,
  IonToolbar,
} from '@ionic/vue';

import { useProfileStore } from '@/stores/profile';

const SAMPLE_TOPICS = [
  { slug: 'it-ai', label: 'IT & AI' },
  { slug: 'workshops', label: 'Workshops' },
  { slug: 'career', label: 'Career' },
  { slug: 'culture', label: 'Culture' },
  { slug: 'sports', label: 'Sports' },
  { slug: 'student-life', label: 'Student Life' },
];

const profileStore = useProfileStore();

function isSelected(slug: string): boolean {
  return profileStore.profile.interests.includes(slug);
}
</script>
