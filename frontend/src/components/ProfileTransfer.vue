<script setup lang="ts">
/** QR code + JSON file export/import of the local profile (features/01-local-profile-and-transfer.md). */
import QRCode from "qrcode";
import { computed, ref, watchEffect } from "vue";
import FormStatus from "./FormStatus.vue";
import Icon from "./Icon.vue";
import { errMsg } from "@/services/http";
import { importLink, profileFile, readProfileFile, type Profile } from "@/services/profile";
import { useProfileStore } from "@/stores/profile";

const profile = useProfileStore();
const qr = ref("");
const qrError = ref("");
const link = computed(() => (profile.profile ? importLink(profile.profile) : ""));

watchEffect(async () => {
  qrError.value = "";
  if (!link.value) return;
  try {
    qr.value = await QRCode.toDataURL(link.value, { margin: 1, width: 240, errorCorrectionLevel: "L" });
  } catch {
    qr.value = "";
    qrError.value = "Too much to fit in a QR code. Use the file instead.";
  }
});

const fileUrl = computed(() => (profile.profile ? URL.createObjectURL(profileFile(profile.profile)) : ""));

const incoming = ref<Profile | null>(null);
const status = ref({ error: "", ok: "" });
const copied = ref(false);

async function pick(ev: globalThis.Event) {
  status.value = { error: "", ok: "" };
  const file = (ev.target as HTMLInputElement).files?.[0];
  if (!file) return;
  try {
    incoming.value = await readProfileFile(file);
  } catch (e) {
    status.value.error = errMsg(e);
  }
  (ev.target as HTMLInputElement).value = "";
}

function apply(mode: "merge" | "replace") {
  if (!incoming.value) return;
  profile.importProfile(incoming.value, mode);
  incoming.value = null;
  status.value.ok = mode === "merge" ? "Merged into this device’s profile." : "Profile replaced.";
}

async function copy() {
  await navigator.clipboard.writeText(link.value);
  copied.value = true;
}
</script>

<template>
  <div class="row gap-24 wrap" style="align-items: flex-start">
    <div class="stack gap-8" style="align-items: center">
      <img v-if="qr" :src="qr" width="200" height="200" alt="QR code with your profile" style="border-radius: 12px; background: #fff" />
      <div v-else-if="qrError" class="notice" style="width: 200px">{{ qrError }}</div>
      <button v-if="link" type="button" class="btn btn-ghost btn-sm" @click="copy">{{ copied ? "Link copied" : "Copy link" }}</button>
    </div>
    <div class="stack gap-12" style="flex: 1; min-width: 240px">
      <p class="muted" style="margin: 0">
        <b>Phone camera:</b> scan the code and open the link. It contains only your interests, followed clubs and saved events.
      </p>
      <div class="row gap-12 wrap">
        <a :href="fileUrl" download="uniactiv-profile.json" class="btn btn-ghost"><Icon name="download" :size="18" /> Export file</a>
        <label class="btn btn-ghost" style="cursor: pointer">
          <Icon name="share" :size="18" /> Import file
          <input type="file" accept="application/json,.json" hidden @change="pick" />
        </label>
      </div>
      <div v-if="incoming" class="notice stack gap-8" style="align-items: flex-start">
        <span>
          File has {{ incoming.interests.length }} interests, {{ incoming.followedOrgIds.length }} clubs and
          {{ incoming.savedEventIds.length }} saved events.
        </span>
        <span class="row gap-8">
          <button type="button" class="btn btn-primary btn-sm" @click="apply('merge')">Merge</button>
          <button type="button" class="btn btn-ghost btn-sm" @click="apply('replace')">Replace</button>
          <button type="button" class="btn btn-ghost btn-sm" @click="incoming = null">Cancel</button>
        </span>
      </div>
      <FormStatus :error="status.error" :ok="status.ok" />
    </div>
  </div>
</template>
