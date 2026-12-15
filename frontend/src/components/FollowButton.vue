<script setup lang="ts">
import { computed } from "vue";
import Icon from "./Icon.vue";
import { useProfileStore } from "@/stores/profile";

const props = withDefaults(defineProps<{ orgId: string; size?: "sm" | "md" }>(), { size: "sm" });
const profile = useProfileStore();
const following = computed(() => profile.isFollowing(props.orgId));
</script>

<template>
  <button
    class="btn"
    :class="[size === 'sm' && 'btn-sm', following ? 'btn-soft' : 'btn-ghost']"
    @click.prevent="profile.toggleFollow(orgId)"
  >
    <template v-if="following"><Icon name="check" :size="16" /> Following</template>
    <template v-else>Follow</template>
  </button>
</template>
