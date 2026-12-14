<template>
  <div class="ua-logo" :class="{ 'ua-logo--lg': size === 'lg' }">
    <span class="ua-logo__mark" aria-hidden="true">
      <svg viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect width="36" height="36" rx="9" fill="var(--ua-accent)" />
        <circle cx="18" cy="18" r="10.5" stroke="#FFFFFF" stroke-opacity="0.72" stroke-width="1.6" />
        <circle cx="18" cy="18" r="4.5" fill="#FFFFFF" />
      </svg>
    </span>
    <span class="ua-logo__text">
      <span class="ua-logo__primary">Uni</span><span class="ua-logo__accent">Activ</span>
    </span>
  </div>
</template>

<script setup lang="ts">
withDefaults(
  defineProps<{
    size?: 'sm' | 'lg';
  }>(),
  { size: 'sm' },
);
</script>

<style scoped>
.ua-logo {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  user-select: none;
}

.ua-logo__mark {
  display: inline-flex;
  width: 30px;
  height: 30px;
  flex-shrink: 0;
}

.ua-logo__mark svg {
  width: 100%;
  height: 100%;
}

.ua-logo__text {
  font-family: var(--ua-font-sans);
  font-size: 22px;
  font-weight: 700;
  line-height: 1;
  letter-spacing: -0.02em;
}

.ua-logo__primary {
  color: var(--ua-fg);
}

.ua-logo__accent {
  color: var(--ua-accent-text);
}

.ua-logo--lg .ua-logo__mark {
  width: 44px;
  height: 44px;
}

.ua-logo--lg .ua-logo__text {
  font-size: 34px;
}
</style>
