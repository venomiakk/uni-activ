import { createRouter, createWebHistory, type RouteRecordRaw } from "vue-router";
import { useAdminStore } from "./stores/admin";
import { useProfileStore } from "./stores/profile";

declare module "vue-router" {
  interface RouteMeta {
    /** which frame the page renders in */
    layout?: "app" | "admin" | "intro" | "bare";
    title?: string;
    /** student pages need a local profile (onboarding done) */
    profile?: boolean;
    /** admin pages need the admin token */
    admin?: boolean;
  }
}

const student = (title: string) => ({ layout: "app" as const, profile: true, title });
const admin = (title: string) => ({ layout: "admin" as const, admin: true, title: `Admin · ${title}` });

const routes: RouteRecordRaw[] = [
  { path: "/", redirect: () => (useProfileStore().onboarded ? "/feed" : "/welcome") },
  { path: "/welcome", component: () => import("./views/OnboardingView.vue"), meta: { layout: "intro", title: "Welcome" } },
  { path: "/import", component: () => import("./views/ImportView.vue"), meta: { layout: "intro", title: "Import profile" } },

  { path: "/feed", component: () => import("./views/FeedView.vue"), meta: student("Feed") },
  { path: "/search", component: () => import("./views/SearchView.vue"), meta: student("Search") },
  { path: "/calendar", component: () => import("./views/CalendarView.vue"), meta: student("Calendar") },
  { path: "/saved", component: () => import("./views/SavedView.vue"), meta: student("Saved") },
  { path: "/clubs", component: () => import("./views/ClubsView.vue"), meta: student("Clubs") },
  { path: "/clubs/:slug", component: () => import("./views/ClubView.vue"), meta: student("Club") },
  { path: "/events/:id", component: () => import("./views/EventView.vue"), meta: student("Event") },
  { path: "/me", component: () => import("./views/MeView.vue"), meta: student("Profile") },
  { path: "/suggest", component: () => import("./views/SuggestView.vue"), meta: student("Suggest an event") },

  { path: "/admin/login", component: () => import("./views/admin/AdminLoginView.vue"), meta: { layout: "intro", title: "Admin sign-in" } },
  { path: "/admin", component: () => import("./views/admin/InboxView.vue"), meta: admin("Inbox") },
  { path: "/admin/review/:id", component: () => import("./views/admin/ReviewView.vue"), meta: admin("Review") },
  { path: "/admin/events", component: () => import("./views/admin/EventsView.vue"), meta: admin("Events") },
  { path: "/admin/events/new", component: () => import("./views/admin/EventEditView.vue"), meta: admin("New event") },
  { path: "/admin/events/:id", component: () => import("./views/admin/EventEditView.vue"), meta: admin("Edit event") },
  { path: "/admin/orgs", component: () => import("./views/admin/OrgsView.vue"), meta: admin("Organisations") },
  { path: "/admin/orgs/new", component: () => import("./views/admin/OrgEditView.vue"), meta: admin("New organisation") },
  { path: "/admin/orgs/:id", component: () => import("./views/admin/OrgEditView.vue"), meta: admin("Edit organisation") },

  { path: "/:rest(.*)*", component: () => import("./views/NotFoundView.vue"), meta: { layout: "bare", title: "Not found" } },
];

export const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior: (to, from, saved) => saved ?? (to.path !== from.path ? { top: 0 } : undefined),
});

router.beforeEach((to) => {
  if (to.meta.admin && !useAdminStore().signedIn) return { path: "/admin/login", query: { next: to.fullPath } };
  if (to.meta.profile && !useProfileStore().onboarded) {
    return { path: "/welcome", query: to.path !== "/feed" ? { next: to.fullPath } : {} };
  }
  if (to.path === "/welcome" && useProfileStore().onboarded) return "/feed";
  return true;
});

router.afterEach((to) => {
  document.title = to.meta.title ? `${to.meta.title} · TULive` : "TULive";
});

/** Pages with dynamic titles (event, club) call this once their data is in. */
export const setTitle = (t: string) => (document.title = `${t} · TULive`);
