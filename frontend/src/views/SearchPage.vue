<template>
  <ion-page>
    <ion-header>
      <ion-toolbar class="ua-stub-toolbar">
        <ion-title>Search &amp; Filters</ion-title>
      </ion-toolbar>
    </ion-header>
    <ion-content :fullscreen="true" class="ion-padding">
      <div class="ua-stub-card">
        <span class="ua-eyebrow">COMING NEXT · FIGMA M06</span>
        <h2>Search &amp; Filters</h2>
        <p>Full-text search, category chips, and date/location filters will be built here next.</p>
      </div>
    </ion-content>
  </ion-page>
</template>

<script setup lang="ts">
import { IonContent, IonHeader, IonPage, IonTitle, IonToolbar } from '@ionic/vue';
</script>

<style scoped>
.ua-stub-toolbar {
  --border-color: var(--ua-accent);
  --border-width: 0 0 2px 0;
}
.ua-stub-card {
  max-width: 560px;
  margin: 16px auto;
  padding: 20px;
  border-radius: var(--ua-radius-lg);
  border: 1px solid var(--ua-line);
  background: var(--ua-surface);
}
.ua-stub-card h2 {
  margin: 8px 0 6px;
  font-size: 22px;
  font-weight: 700;
}
.ua-stub-card p {
  margin: 0;
  color: var(--ua-fg-2);
}
</style>
