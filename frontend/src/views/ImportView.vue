<script setup lang="ts">
/** Landing page of the QR deep link: /import?data=<base64url profile>. */
import { ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import FormStatus from "@/components/FormStatus.vue";
import { decodeProfile, type Profile } from "@/services/profile";
import { useProfileStore } from "@/stores/profile";

const route = useRoute();
const router = useRouter();
const profile = useProfileStore();
const incoming = ref<Profile | null>(null);
const error = ref("");

try {
  incoming.value = decodeProfile(String(route.query.data ?? ""));
} catch (e) {
  error.value = e instanceof Error ? e.message : "This link is damaged.";
}

function apply(mode: "merge" | "replace") {
  profile.importProfile(incoming.value!, mode);
  router.replace("/feed");
}
</script>

<template>
  <div class="stack gap-24" style="max-width: 440px; width: 100%">
    <div class="stack gap-8">
      <span class="mono">Move your profile</span>
      <h1 class="h2" style="font-size: 32px">Bring your feed to this device</h1>
    </div>
    <FormStatus :error="error" />
    <template v-if="incoming">
      <div class="card pad stack gap-4">
        <b>{{ incoming.interests.length }} interests</b>
        <b>{{ incoming.followedOrgIds.length }} followed clubs</b>
        <b>{{ incoming.savedEventIds.length }} saved events</b>
      </div>
      <template v-if="profile.onboarded">
        <p class="muted" style="margin: 0">This device already has a profile. Combine both, or use only the one from the link?</p>
        <div class="row gap-12">
          <button class="btn btn-primary btn-lg" @click="apply('merge')">Merge</button>
          <button class="btn btn-ghost btn-lg" @click="apply('replace')">Replace</button>
        </div>
      </template>
      <button v-else class="btn btn-primary btn-lg btn-block" @click="apply('replace')">Use this profile</button>
    </template>
    <RouterLink v-else to="/" class="btn btn-ghost">Continue without importing</RouterLink>
  </div>
</template>
