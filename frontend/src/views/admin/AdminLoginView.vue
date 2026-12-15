<script setup lang="ts">
import { ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import FormStatus from "@/components/FormStatus.vue";
import { ApiError, errMsg } from "@/services/http";
import { useAdminStore } from "@/stores/admin";

const route = useRoute();
const router = useRouter();
const admin = useAdminStore();
const token = ref("");
const error = ref("");
const busy = ref(false);
const next = typeof route.query.next === "string" && route.query.next.startsWith("/admin") ? route.query.next : "/admin";

async function submit() {
  error.value = "";
  busy.value = true;
  try {
    await admin.signIn(token.value);
    router.replace(next);
  } catch (e) {
    error.value = e instanceof ApiError && e.status === 401 ? "That token is not right." : errMsg(e);
  } finally {
    busy.value = false;
  }
}
</script>

<template>
  <form class="stack gap-16" style="max-width: 420px; width: 100%" @submit.prevent="submit">
    <span class="mono">Moderators only</span>
    <h1 class="h2" style="font-size: 32px">Admin sign-in</h1>
    <p class="muted" style="margin: 0">
      Paste the admin token (<code>ADMIN_API_TOKEN</code> in <code>.env</code>). It is kept for this browser tab only.
    </p>
    <FormStatus :error="error" />
    <div class="field">
      <label for="token">Admin token</label>
      <input id="token" v-model="token" class="input" type="password" autocomplete="current-password" required />
    </div>
    <button class="btn btn-primary btn-lg btn-block" :disabled="busy">{{ busy ? "Checking…" : "Sign in" }}</button>
    <RouterLink to="/" class="link" style="font-size: 14px">← Back to the student app</RouterLink>
  </form>
</template>
