<script setup lang="ts">
import Logo from "@/components/Logo.vue";
</script>

<template>
  <header class="navbar"><Logo /></header>
  <div class="onb stack gap-16">
    <span class="mono">404</span>
    <h1 class="display">Nothing on this page<span class="light">— but plenty on campus.</span></h1>
    <RouterLink to="/" class="btn btn-primary" style="align-self: flex-start">Back to TULive</RouterLink>
  </div>
</template>
