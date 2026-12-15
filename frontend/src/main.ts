import { createPinia } from "pinia";
import { createApp } from "vue";
import App from "./App.vue";
import { router } from "./router";
import { useAdminStore } from "./stores/admin";
import { useCatalogStore } from "./stores/catalog";
import "./styles/globals.css";

const app = createApp(App).use(createPinia());

// Wrong/expired admin token mid-use → back to the admin sign-in, keeping where the admin was.
useAdminStore().whenSignedOut(() => {
  const here = router.currentRoute.value;
  if (here.meta.admin) router.push({ path: "/admin/login", query: { next: here.fullPath } });
});

// Reference data first; if the API is down App.vue shows a friendly error instead of a blank page.
useCatalogStore()
  .load()
  .catch(() => {})
  .finally(() => app.use(router).mount("#app"));
