<script setup lang="ts">
import { onMounted, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import FormStatus from "@/components/FormStatus.vue";
import Icon from "@/components/Icon.vue";
import PreferencesForm from "@/components/PreferencesForm.vue";
import ProfileTransfer from "@/components/ProfileTransfer.vue";
import { useProfileStore } from "@/stores/profile";

const route = useRoute();
const router = useRouter();
const profile = useProfileStore();
const confirmReset = ref(false);

function reset() {
  profile.reset();
  router.push("/welcome");
}

onMounted(() => {
  if (route.hash) document.querySelector(route.hash)?.scrollIntoView({ block: "start" });
});
</script>

<template>
  <div class="stack gap-24" style="max-width: 860px">
    <div class="row gap-16">
      <span class="avatar" style="width: 64px; height: 64px"><Icon name="user" :size="28" /></span>
      <div>
        <h1 class="h2" style="font-size: 32px">Your profile</h1>
        <span class="mono">
          {{ profile.interests.length }} interests · {{ profile.followedOrgIds.length }} clubs · {{ profile.savedEventIds.length }} saved ·
          on this device only
        </span>
      </div>
    </div>

    <section class="card pad stack gap-16">
      <div>
        <h2 class="h2">Interests & clubs</h2>
        <p class="muted" style="margin: 4px 0 0">These drive the “For you” ranking. Changes apply immediately.</p>
      </div>
      <PreferencesForm submit-label="Save and see my feed" @saved="router.push('/feed')" />
    </section>

    <section id="transfer" class="card pad stack gap-16">
      <div>
        <h2 class="h2">Move to another device</h2>
        <p class="muted" style="margin: 4px 0 0">
          There is no account, so your profile lives in this browser. Scan the QR code with your phone, or move the file.
        </p>
      </div>
      <ProfileTransfer />
    </section>

    <section class="card pad row gap-16 wrap" style="justify-content: space-between">
      <div>
        <h2 class="h2">Appearance</h2>
        <p class="muted" style="margin: 4px 0 0">WIKAMP-style light, or dark for late nights.</p>
      </div>
      <div class="segmented">
        <button
          v-for="t in ['light', 'dark'] as const"
          :key="t"
          type="button"
          :class="{ on: profile.theme === t }"
          class="seg-btn"
          @click="profile.setTheme(t)"
        >
          <span class="row gap-8"><Icon :name="t === 'light' ? 'sun' : 'moon'" :size="16" /> {{ t === "light" ? "Light" : "Dark" }}</span>
        </button>
      </div>
    </section>

    <section class="card pad stack gap-12">
      <h2 class="h2">Start over</h2>
      <p class="muted" style="margin: 0">Removes your interests, clubs and saved events from this browser. Export them first if you want to keep them.</p>
      <FormStatus v-if="confirmReset" error="This can’t be undone. Click again to delete the profile from this device." />
      <div>
        <button v-if="!confirmReset" class="btn btn-danger" @click="confirmReset = true"><Icon name="reset" :size="18" /> Reset profile</button>
        <span v-else class="row gap-12">
          <button class="btn btn-danger" @click="reset">Yes, reset</button>
          <button class="btn btn-ghost" @click="confirmReset = false">Cancel</button>
        </span>
      </div>
    </section>
  </div>
</template>
