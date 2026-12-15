<script setup lang="ts">
import { computed } from "vue";
import Icon from "./Icon.vue";
import { useProfileStore } from "@/stores/profile";

const props = defineProps<{ eventId: string; glass?: boolean; big?: boolean }>();
const profile = useProfileStore();
const saved = computed(() => profile.isSaved(props.eventId));
const toggle = () => profile.toggleSave(props.eventId);
</script>

<template>
  <button v-if="big" class="btn btn-lg" :class="saved ? 'btn-soft' : 'btn-ghost'" @click="toggle">
    <Icon name="bookmark" :fill="saved ? 'currentColor' : 'none'" /> {{ saved ? "Saved" : "Save" }}
  </button>
  <button
    v-else
    class="iconbtn"
    :class="{ glass, on: saved }"
    :aria-label="saved ? 'Remove from saved' : 'Save event'"
    :title="saved ? 'Saved (click to remove)' : 'Save'"
    @click.prevent.stop="toggle"
  >
    <Icon name="bookmark" :size="20" :fill="saved ? 'currentColor' : 'none'" />
  </button>
</template>
