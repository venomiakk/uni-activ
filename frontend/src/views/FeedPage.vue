<template>
  <ion-page>
    <ion-header :translucent="true">
      <ion-toolbar>
        <ion-title>Uni Activ</ion-title>
      </ion-toolbar>
    </ion-header>

    <ion-content :fullscreen="true" class="ion-padding">
      <ion-card>
        <ion-card-header>
          <ion-card-title>Event Feed</ion-card-title>
          <ion-card-subtitle>Ionic + Vue 3 Prototype Shell</ion-card-subtitle>
        </ion-card-header>
        <ion-card-content>
          <p>
            Backend status:
            <ion-badge :color="healthBadgeColor">{{ healthLabel }}</ion-badge>
          </p>
          <p class="ion-margin-top">
            Selected interests:
            <strong>{{ profileStore.profile.interests.length }}</strong>
          </p>
          <ion-button
            size="small"
            fill="outline"
            class="ion-margin-top"
            @click="checkBackend"
          >
            Refresh API Health
          </ion-button>
        </ion-card-content>
      </ion-card>
    </ion-content>
  </ion-page>
</template>

<script setup lang="ts">
import {
  IonBadge,
  IonButton,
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
import { computed, onMounted, ref } from 'vue';

import { fetchHealth } from '@/services/api';
import { useProfileStore } from '@/stores/profile';
import type { HealthStatus } from '@/types/profile';

const profileStore = useProfileStore();
const health = ref<HealthStatus | null>(null);
const healthError = ref<string | null>(null);

const healthLabel = computed(() => {
  if (healthError.value) return 'Unreachable';
  if (!health.value) return 'Checking...';
  return `${health.value.status} (DB: ${health.value.database})`;
});

const healthBadgeColor = computed(() => {
  if (healthError.value) return 'danger';
  if (!health.value) return 'medium';
  return health.value.status === 'ok' ? 'success' : 'warning';
});

async function checkBackend(): Promise<void> {
  healthError.value = null;
  try {
    health.value = await fetchHealth();
  } catch (err) {
    health.value = null;
    healthError.value = err instanceof Error ? err.message : 'Unknown error';
  }
}

onMounted(() => {
  void checkBackend();
});
</script>
