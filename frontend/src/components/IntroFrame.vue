<script setup lang="ts">
import Poster from "./Poster.vue";
</script>

<template>
  <div class="auth">
    <section class="art">
      <Poster variant="red" :w="600" :h="800" />
      <div class="logo" style="color: #fff">
        <span class="mark" style="background: #fff">
          <span style="position: absolute; inset: 0; border-radius: 8px; background: #8b0002; transform: scale(0.86)" />
        </span>
        <span><b>TUL</b><i style="color: #ffd2d0">ive</i></span>
      </div>
      <div>
        <p class="mono" style="color: #ffd2d0">Lodz University of Technology</p>
        <h1 class="display" style="color: #fff; max-width: 520px">
          Everything happening at TUL
          <span class="light" style="color: #ffd2d0">in one feed, tuned to you.</span>
        </h1>
        <p style="color: #f7d6d7; max-width: 460px; margin-top: 16px">
          Events from clubs, the student council and faculties in one place. No account needed: your interests stay on this
          device.
        </p>
      </div>
    </section>
    <section class="form-side"><slot /></section>
  </div>
</template>
