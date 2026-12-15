/** Shared reference data: interest categories and the organisation directory. */
import { defineStore } from "pinia";
import { ref } from "vue";
import { getCategories, getOrganisations } from "@/services/api";
import type { Category, Organisation } from "@/services/types";

export const useCatalogStore = defineStore("catalog", () => {
  const categories = ref<Category[]>([]);
  const organisations = ref<Organisation[]>([]);
  const ready = ref(false);

  async function load() {
    [categories.value, organisations.value] = await Promise.all([getCategories(), getOrganisations()]);
    ready.value = true;
  }

  async function refreshOrganisations() {
    organisations.value = await getOrganisations();
  }

  const catName = (slug: string) => categories.value.find((c) => c.slug === slug)?.name ?? slug;
  const orgById = (id: string) => organisations.value.find((o) => o.id === id);

  return { categories, organisations, ready, load, refreshOrganisations, catName, orgById };
});
