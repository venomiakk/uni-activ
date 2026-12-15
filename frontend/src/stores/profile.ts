/** Local, account-free student profile (Pinia). Persisted to localStorage on every change. */
import { defineStore } from "pinia";
import { computed, ref, watch } from "vue";
import {
  emptyProfile,
  loadProfile,
  mergeProfiles,
  saveProfile,
  type Profile,
  type Theme,
} from "@/services/profile";

export const useProfileStore = defineStore("profile", () => {
  const profile = ref<Profile | null>(loadProfile());

  watch(profile, (p) => saveProfile(p), { deep: true });
  watch(
    () => profile.value?.theme ?? "light",
    (t) => (document.documentElement.dataset.theme = t),
    { immediate: true },
  );

  const onboarded = computed(() => profile.value !== null);
  const interests = computed(() => profile.value?.interests ?? []);
  const followedOrgIds = computed(() => profile.value?.followedOrgIds ?? []);
  const savedEventIds = computed(() => profile.value?.savedEventIds ?? []);
  const theme = computed<Theme>(() => profile.value?.theme ?? (document.documentElement.dataset.theme === "dark" ? "dark" : "light"));
  /** what the API needs for ranking — never stored server-side */
  const preferences = computed(() => ({ interests: interests.value, followedOrgIds: followedOrgIds.value }));

  function ensure(): Profile {
    if (!profile.value) profile.value = emptyProfile();
    return profile.value;
  }

  function completeOnboarding(picked: string[], follows: string[]) {
    const p = ensure();
    p.interests = [...picked];
    p.followedOrgIds = [...follows];
  }

  const isSaved = (id: string) => savedEventIds.value.includes(id);
  const isFollowing = (id: string) => followedOrgIds.value.includes(id);

  function toggle(list: string[], id: string) {
    const i = list.indexOf(id);
    if (i >= 0) list.splice(i, 1);
    else list.push(id);
    return i < 0;
  }
  const toggleSave = (id: string) => toggle(ensure().savedEventIds, id);
  const toggleFollow = (id: string) => toggle(ensure().followedOrgIds, id);

  function setInterests(slugs: string[]) {
    ensure().interests = [...slugs];
  }
  function setFollows(ids: string[]) {
    ensure().followedOrgIds = [...ids];
  }
  function setTheme(t: Theme) {
    if (profile.value) profile.value.theme = t;
    else document.documentElement.dataset.theme = t; // before onboarding: just this page view
  }

  function importProfile(incoming: Profile, mode: "merge" | "replace") {
    profile.value = mode === "replace" || !profile.value
      ? { ...incoming, theme: profile.value?.theme ?? incoming.theme }
      : mergeProfiles(profile.value, incoming);
  }

  /** drop saved IDs the API no longer knows (deleted / unpublished events) */
  function pruneSaved(validIds: string[]) {
    if (!profile.value) return;
    const keep = new Set(validIds);
    profile.value.savedEventIds = profile.value.savedEventIds.filter((id) => keep.has(id));
  }

  function reset() {
    profile.value = null;
  }

  return {
    profile, onboarded, interests, followedOrgIds, savedEventIds, theme, preferences,
    completeOnboarding, isSaved, isFollowing, toggleSave, toggleFollow, setInterests, setFollows,
    setTheme, importProfile, pruneSaved, reset,
  };
});
