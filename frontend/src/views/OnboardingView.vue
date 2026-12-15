<script setup lang="ts">
import { ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import Icon from "@/components/Icon.vue";
import PreferencesForm from "@/components/PreferencesForm.vue";
import ThemeToggle from "@/components/ThemeToggle.vue";

const route = useRoute();
const router = useRouter();
const step = ref<1 | 2>(1);
const next = typeof route.query.next === "string" && route.query.next.startsWith("/") ? route.query.next : "/feed";
</script>

<template>
  <div v-if="step === 1" class="stack gap-24" style="max-width: 460px; width: 100%">
    <div class="row" style="justify-content: space-between">
      <span class="mono">Step 1 of 2 · welcome</span>
      <ThemeToggle />
    </div>
    <h1 class="h2" style="font-size: 36px">No account, no password.</h1>
    <p class="muted" style="margin: 0">
      Pick what you’re into and we rank TUL events for you. Your choices stay in this browser; move them to your phone later
      with a QR code.
    </p>
    <ul class="stack gap-8 muted" style="margin: 0; padding-left: 18px">
      <li>One feed for clubs, faculties and the student council</li>
      <li>Every card says why it’s there</li>
      <li>Add events to any calendar with one click</li>
    </ul>
    <button class="btn btn-primary btn-lg btn-block" @click="step = 2">Pick my interests <Icon name="arrow-r" /></button>
    <span class="faint" style="font-size: 13px">
      Already set up on another device? Open the link from its QR code.
      <RouterLink to="/admin/login" class="link">Moderator sign-in</RouterLink>
    </span>
  </div>
  <div v-else class="stack gap-24" style="width: 100%">
    <div class="stack gap-12">
      <div class="progress"><i class="on" /><i class="on" /></div>
      <span class="mono">Step 2 of 2 · interests</span>
      <h1 class="h2" style="font-size: 32px">What gets you out of the lecture hall?</h1>
      <p class="muted" style="margin: 0">Pick three or more. You can change everything later.</p>
    </div>
    <PreferencesForm submit-label="Build my feed" onboarding @saved="router.push(next)" />
  </div>
</template>
