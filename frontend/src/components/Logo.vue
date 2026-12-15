<script setup lang="ts">
defineProps<{ admin?: boolean }>();
</script>

<template>
  <RouterLink :to="admin ? '/admin' : '/feed'" class="logo" aria-label="TULive home">
    <span class="mark" />
    <span><b>TUL</b><i>ive</i></span>
    <span v-if="admin" class="badge-admin">Admin</span>
  </RouterLink>
</template>
