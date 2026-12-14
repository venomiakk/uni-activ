<template>
  <div class="ua-poster" :class="`ua-poster--${variant}`" aria-hidden="true">
    <!-- Orb poster (Build an AI agent) -->
    <svg
      v-if="variant === 'orb'"
      viewBox="0 0 400 280"
      preserveAspectRatio="xMidYMid slice"
      xmlns="http://www.w3.org/2000/svg"
    >
      <defs>
        <radialGradient id="uaOrbGlow" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stop-color="#ffffff" />
          <stop offset="48%" stop-color="#c9ccd4" />
          <stop offset="78%" stop-color="#2b2730" />
          <stop offset="100%" stop-color="#5d5764" />
        </radialGradient>
      </defs>
      <rect width="400" height="280" fill="#16181b" />
      <circle cx="264" cy="126" r="158" stroke="#ffffff" stroke-opacity="0.1" fill="none" />
      <circle cx="264" cy="126" r="122" stroke="#ffffff" stroke-opacity="0.13" fill="none" />
      <circle cx="264" cy="126" r="88" fill="url(#uaOrbGlow)" />
      <circle cx="132" cy="136" r="15" fill="#990d13" />
    </svg>

    <!-- Juwenalia poster -->
    <svg
      v-else-if="variant === 'juwenalia'"
      viewBox="0 0 320 180"
      preserveAspectRatio="xMidYMid slice"
      xmlns="http://www.w3.org/2000/svg"
    >
      <defs>
        <radialGradient id="uaJuwOrb" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stop-color="#ffffff" />
          <stop offset="65%" stop-color="#8b8e97" />
          <stop offset="100%" stop-color="#1d1f24" />
        </radialGradient>
      </defs>
      <rect width="320" height="180" fill="#8b0002" />
      <circle cx="170" cy="145" r="115" fill="#630002" />
      <circle cx="64" cy="64" r="19" fill="url(#uaJuwOrb)" />
      <text
        x="156"
        y="156"
        fill="#ffffff"
        font-family="Titillium Web, sans-serif"
        font-weight="700"
        font-size="146"
      >
        J
      </text>
    </svg>

    <!-- Career Fair poster -->
    <svg
      v-else-if="variant === 'career'"
      viewBox="0 0 320 180"
      preserveAspectRatio="xMidYMid slice"
      xmlns="http://www.w3.org/2000/svg"
    >
      <rect width="320" height="180" fill="#26305a" />
      <line x1="0" y1="106" x2="320" y2="106" stroke="#ffffff" stroke-opacity="0.16" />
      <circle cx="236" cy="106" r="24" stroke="#ffffff" stroke-opacity="0.22" fill="none" />
      <circle cx="236" cy="106" r="46" stroke="#ffffff" stroke-opacity="0.18" fill="none" />
      <circle cx="236" cy="106" r="68" stroke="#ffffff" stroke-opacity="0.14" fill="none" />
      <circle cx="236" cy="106" r="90" stroke="#ffffff" stroke-opacity="0.1" fill="none" />
      <circle cx="236" cy="106" r="11" fill="#ff7b73" />
    </svg>

    <!-- Sunset poster (Hackathon) -->
    <svg
      v-else-if="variant === 'sunset'"
      viewBox="0 0 120 96"
      preserveAspectRatio="xMidYMid slice"
      xmlns="http://www.w3.org/2000/svg"
    >
      <defs>
        <linearGradient id="uaSunsetBg" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#8b0002" />
          <stop offset="68%" stop-color="#3c0c0e" />
          <stop offset="100%" stop-color="#17191d" />
        </linearGradient>
      </defs>
      <rect width="120" height="96" fill="url(#uaSunsetBg)" />
      <circle cx="60" cy="68" r="26" fill="#eef0f2" />
      <rect x="0" y="68" width="120" height="28" fill="#17191d" />
      <line x1="12" y1="76" x2="108" y2="76" stroke="#ff7b73" stroke-opacity="0.35" stroke-width="1.5" />
      <line x1="24" y1="84" x2="96" y2="84" stroke="#ff7b73" stroke-opacity="0.2" stroke-width="1.5" />
    </svg>

    <!-- Climbing / Grey poster -->
    <svg
      v-else-if="variant === 'climbing'"
      viewBox="0 0 120 96"
      preserveAspectRatio="xMidYMid slice"
      xmlns="http://www.w3.org/2000/svg"
    >
      <rect width="120" height="96" fill="#e5e7eb" />
      <line x1="74" y1="0" x2="74" y2="96" stroke="#1d2125" stroke-opacity="0.15" />
      <circle cx="34" cy="96" r="46" fill="#1d2125" />
      <circle cx="96" cy="28" r="11" fill="#8b0002" />
    </svg>

    <!-- Cafe / Navy concentric poster -->
    <svg
      v-else-if="variant === 'cafe'"
      viewBox="0 0 120 96"
      preserveAspectRatio="xMidYMid slice"
      xmlns="http://www.w3.org/2000/svg"
    >
      <rect width="120" height="96" fill="#2d386a" />
      <circle cx="60" cy="48" r="14" stroke="#ffffff" stroke-opacity="0.22" fill="none" />
      <circle cx="60" cy="48" r="28" stroke="#ffffff" stroke-opacity="0.18" fill="none" />
      <circle cx="60" cy="48" r="42" stroke="#ffffff" stroke-opacity="0.12" fill="none" />
      <circle cx="60" cy="48" r="7" fill="#ff7b73" />
    </svg>

    <!-- Film poster -->
    <svg
      v-else
      viewBox="0 0 120 96"
      preserveAspectRatio="xMidYMid slice"
      xmlns="http://www.w3.org/2000/svg"
    >
      <rect width="120" height="96" fill="#1a1d20" />
      <circle cx="88" cy="28" r="14" fill="#eef0f2" fill-opacity="0.85" />
      <rect x="20" y="28" width="12" height="52" rx="4" fill="#ff7b73" />
    </svg>
  </div>
</template>

<script setup lang="ts">
import type { PosterVariant } from '@/types/events';

defineProps<{
  variant: PosterVariant;
}>();
</script>

<style scoped>
.ua-poster {
  position: relative;
  width: 100%;
  height: 100%;
  overflow: hidden;
}

.ua-poster svg {
  display: block;
  width: 100%;
  height: 100%;
}
</style>
