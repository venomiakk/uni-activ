<script setup lang="ts">
import { ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import FormStatus from "@/components/FormStatus.vue";
import OrgFields from "@/components/OrgFields.vue";
import { adminCreateOrganisation, adminOrganisations, adminUpdateOrganisation } from "@/services/api";
import { emptyOrganisation, organisationToInput, slugify } from "@/services/forms";
import { errMsg } from "@/services/http";
import type { OrganisationInput } from "@/services/types";
import { useCatalogStore } from "@/stores/catalog";

const route = useRoute();
const router = useRouter();
const catalog = useCatalogStore();
const id = route.params.id ? String(route.params.id) : null;
const form = ref<OrganisationInput | null>(id ? null : emptyOrganisation());
const missing = ref(false);
const error = ref("");
const busy = ref(false);

if (id)
  adminOrganisations().then((all) => {
    const o = all.find((x) => x.id === id);
    if (o) form.value = organisationToInput(o);
    else missing.value = true;
  });

// new organisations: suggest a slug from the name until the admin edits it
let autoSlug = !id;
watch(
  () => form.value?.name,
  (name) => {
    if (autoSlug && form.value && name !== undefined) form.value.slug = slugify(name);
  },
);
watch(
  () => form.value?.slug,
  (slug) => {
    if (form.value && slug !== slugify(form.value.name)) autoSlug = false;
  },
);

async function save() {
  error.value = "";
  busy.value = true;
  try {
    const body = { ...form.value!, shortName: form.value!.shortName || null, description: form.value!.description || null, websiteUrl: form.value!.websiteUrl || null };
    if (id) await adminUpdateOrganisation(id, body);
    else await adminCreateOrganisation(body);
    await catalog.refreshOrganisations();
    router.push({ path: "/admin/orgs", query: { saved: "1" } });
  } catch (e) {
    error.value = errMsg(e);
    busy.value = false;
  }
}
</script>

<template>
  <div v-if="missing" class="card empty">Organisation not found. <RouterLink to="/admin/orgs" class="link">All organisations →</RouterLink></div>
  <div v-else-if="form" class="stack gap-24" style="max-width: 760px">
    <div>
      <span class="mono"><RouterLink to="/admin/orgs">Organisations</RouterLink> / {{ id ? "Edit" : "New" }}</span>
      <h1 class="h2" style="font-size: 32px; margin-top: 6px">{{ id ? form.name : "New organisation" }}</h1>
    </div>
    <form class="card pad form-grid" @submit.prevent="save">
      <FormStatus :error="error" />
      <OrgFields v-model="form" />
      <div class="row gap-12" style="grid-column: 1 / -1">
        <button class="btn btn-primary btn-lg" :disabled="busy">{{ busy ? "Saving…" : "Save" }}</button>
        <RouterLink to="/admin/orgs" class="btn btn-ghost btn-lg">Cancel</RouterLink>
      </div>
    </form>
  </div>
</template>
