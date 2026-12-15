<script setup lang="ts">
/**
 * Generated typographic event poster (no stock photos). Pure SVG, scales to any box via `slice`.
 * The same six variants as the Figma design system.
 */
import { computed, useId } from "vue";

const props = withDefaults(defineProps<{ variant: string; glyph?: string; w?: number; h?: number; flat?: boolean }>(), {
  glyph: "",
  w: 400,
  h: 300,
  flat: false,
});

const K = { black: "#16181B", white: "#F4F5F7", red: "#8B0002", redDeep: "#4A0001", redLight: "#E8777A", navy: "#26305A", sky: "#C9CEDF", grey: "#E4E7EB" };
const id = `p${useId().replace(/[^\w-]/g, "")}`;
const chrome = `url(#c${id})`;
const m = computed(() => Math.min(props.w, props.h));
const font = "var(--font-sans), sans-serif";
</script>

<template>
  <div class="poster" :class="{ flat }">
    <svg :viewBox="`0 0 ${w} ${h}`" preserveAspectRatio="xMidYMid slice" role="img" aria-label="">
      <defs>
        <radialGradient :id="`c${id}`" cx="0.5" cy="0.5" r="0.5" fx="0.34" fy="0.3">
          <stop offset="0" stop-color="#FFFFFF" />
          <stop offset="0.22" stop-color="#E9E6EA" />
          <stop offset="0.55" stop-color="#8C8791" />
          <stop offset="0.82" stop-color="#232026" />
          <stop offset="1" stop-color="#55505A" />
        </radialGradient>
        <linearGradient :id="`s${id}`" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" :stop-color="K.redDeep" />
          <stop offset="0.55" :stop-color="K.red" />
          <stop offset="1" stop-color="#E7B9AE" />
        </linearGradient>
      </defs>

      <template v-if="variant === 'orb'">
        <rect :width="w" :height="h" :fill="K.black" />
        <circle :cx="w * 0.66" :cy="h * 0.42" :r="m * 0.36 * 1.45" fill="none" :stroke="K.white" opacity="0.16" />
        <circle :cx="w * 0.66" :cy="h * 0.42" :r="m * 0.36 * 1.9" fill="none" :stroke="K.white" opacity="0.08" />
        <circle :cx="w * 0.66" :cy="h * 0.42" :r="m * 0.36" :fill="chrome" />
        <circle :cx="w * 0.66 - m * 0.36 * 1.35" :cy="h * 0.42 + m * 0.036" :r="m * 0.054" :fill="K.red" />
      </template>

      <template v-else-if="variant === 'red'">
        <rect :width="w" :height="h" :fill="K.red" />
        <circle :cx="w * 0.5" :cy="h * 1.25" :r="h * 0.9" :fill="K.redDeep" opacity="0.6" />
        <template v-if="glyph">
          <text :x="w * 0.5" :y="h * 0.82" :font-size="h * 0.95" font-weight="700" :fill="K.white" letter-spacing="-4" :style="{ fontFamily: font }">{{ glyph }}</text>
          <circle :cx="w * 0.2" :cy="h * 0.36" :r="m * 0.13" :fill="chrome" />
        </template>
        <circle v-else :cx="w * 0.8" :cy="h * 0.24" :r="m * 0.13" :fill="chrome" />
      </template>

      <template v-else-if="variant === 'navy'">
        <rect :width="w" :height="h" :fill="K.navy" />
        <line x1="0" :y1="h * 0.62" :x2="w" :y2="h * 0.62" :stroke="K.sky" opacity="0.25" />
        <circle v-for="i in 6" :key="i" :cx="w * 0.74" :cy="h * 0.62" :r="m * 0.09 * i" fill="none" :stroke="K.sky" :opacity="0.55 - i * 0.06" />
        <circle :cx="w * 0.74" :cy="h * 0.62" :r="m * 0.07" :fill="K.redLight" />
      </template>

      <template v-else-if="variant === 'sunset'">
        <rect :width="w" :height="h" :fill="`url(#s${id})`" />
        <circle :cx="w * 0.42" :cy="h * 0.66" :r="m * 0.3" :fill="K.white" opacity="0.92" />
        <rect :y="h * 0.7" :width="w" :height="h * 0.3" :fill="K.black" />
        <line v-for="i in 4" :key="i" x1="0" :x2="w" :y1="h * (0.68 + i * 0.06)" :y2="h * (0.68 + i * 0.06)" :stroke="K.redLight" opacity="0.35" />
      </template>

      <template v-else-if="variant === 'grey'">
        <rect :width="w" :height="h" :fill="K.grey" />
        <circle :cx="w * 0.32" :cy="h * 1.02" :r="h * 0.62" :fill="K.black" />
        <circle :cx="w * 0.8" :cy="h * 0.3" :r="m * 0.12" :fill="K.red" />
        <line :x1="w * 0.62" :x2="w * 0.62" y1="0" :y2="h" :stroke="K.black" opacity="0.25" />
      </template>

      <template v-else>
        <rect :width="w" :height="h" :fill="K.black" />
        <text v-if="glyph" :x="w * 0.1" :y="h * 0.8" :font-size="h * 0.85" font-weight="700" :fill="K.redLight" letter-spacing="-3" :style="{ fontFamily: font }">{{ glyph }}</text>
        <circle :cx="w * 0.78" :cy="h * 0.3" :r="m * 0.18" :fill="chrome" />
      </template>
    </svg>
  </div>
</template>
