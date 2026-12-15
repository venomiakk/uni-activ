<script setup lang="ts">
defineProps<{ error?: string; ok?: string }>();
</script>

<template>
  <div v-if="error" class="notice" role="alert" style="grid-column: 1 / -1">{{ error }}</div>
  <div v-else-if="ok" class="notice ok" role="status" style="grid-column: 1 / -1">{{ ok }}</div>
</template>
