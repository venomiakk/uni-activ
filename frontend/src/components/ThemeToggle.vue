<template>
  <button
    type="button"
    class="ua-theme-toggle"
    :aria-label="`Switch to ${profileStore.profile.theme === 'dark' ? 'light' : 'dark'} theme`"
    @click="profileStore.toggleTheme()"
  >
    <span
      class="ua-theme-toggle__btn"
      :class="{ 'is-active': profileStore.profile.theme === 'light' }"
    >
      <ion-icon :icon="sunnyOutline" aria-hidden="true" />
    </span>
    <span
      class="ua-theme-toggle__btn"
      :class="{ 'is-active': profileStore.profile.theme === 'dark' }"
    >
      <ion-icon :icon="moonOutline" aria-hidden="true" />
    </span>
  </button>
</template>

<script setup lang="ts">
import { IonIcon } from '@ionic/vue';
import { moonOutline, sunnyOutline } from 'ionicons/icons';

import { useProfileStore } from '@/stores/profile';

const profileStore = useProfileStore();
</script>

<style scoped>
.ua-theme-toggle {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  padding: 3px;
  border-radius: var(--ua-radius-pill);
  border: 1px solid var(--ua-line);
  background: var(--ua-surface-2);
  cursor: pointer;
}

.ua-theme-toggle__btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 24px;
  border-radius: var(--ua-radius-pill);
  color: var(--ua-fg-3);
  font-size: 14px;
  transition: background-color 0.15s ease, color 0.15s ease;
}

.ua-theme-toggle__btn.is-active {
  background: var(--ua-surface);
  color: var(--ua-accent-text);
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.16);
}
</style>
