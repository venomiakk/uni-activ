<script setup lang="ts">
import Icon from "./Icon.vue";
import { useProfileStore } from "@/stores/profile";

const profile = useProfileStore();
</script>

<template>
  <button
    class="iconbtn"
    :title="`Switch to ${profile.theme === 'dark' ? 'light' : 'dark'} mode`"
    aria-label="Toggle theme"
    @click="profile.setTheme(profile.theme === 'dark' ? 'light' : 'dark')"
  >
    <Icon :name="profile.theme === 'dark' ? 'sun' : 'moon'" />
  </button>
</template>
