import { defineStore } from 'pinia';
import { ref, watch } from 'vue';

import { localStorageAdapter, type StorageAdapter } from '@/services/storage';
import { applyTheme } from '@/services/theme';
import type {
  NotificationMode,
  PreferredView,
  StudentProfile,
  ThemeMode,
} from '@/types/profile';

export const PROFILE_STORAGE_KEY = 'uniactiv.profile.v1';

export function createDefaultProfile(): StudentProfile {
  return {
    version: 1,
    interests: [],
    followedOrgIds: [],
    savedEventIds: [],
    preferredView: 'feed',
    notificationMode: 'quiet',
    theme: 'dark',
    onboardingCompleted: false,
  };
}

function isStringArray(value: unknown): value is string[] {
  return Array.isArray(value) && value.every((item) => typeof item === 'string');
}

function normalizeNotificationMode(value: unknown): NotificationMode {
  if (value === 'saved' || value === 'all') {
    return value;
  }
  return 'quiet';
}

function normalizeThemeMode(value: unknown): ThemeMode {
  return value === 'light' ? 'light' : 'dark';
}

export function parseProfileJson(raw: string): StudentProfile {
  const parsed: unknown = JSON.parse(raw);
  if (!parsed || typeof parsed !== 'object') {
    throw new Error('Invalid profile JSON payload.');
  }

  const candidate = parsed as Partial<StudentProfile>;
  if (candidate.version !== 1) {
    throw new Error(`Unsupported profile version: ${String(candidate.version)}`);
  }
  if (
    !isStringArray(candidate.interests) ||
    !isStringArray(candidate.followedOrgIds) ||
    !isStringArray(candidate.savedEventIds)
  ) {
    throw new Error('Profile arrays must contain strings.');
  }

  const preferredView: PreferredView =
    candidate.preferredView === 'calendar' ? 'calendar' : 'feed';

  return {
    version: 1,
    interests: [...new Set(candidate.interests)],
    followedOrgIds: [...new Set(candidate.followedOrgIds)],
    savedEventIds: [...new Set(candidate.savedEventIds)],
    preferredView,
    notificationMode: normalizeNotificationMode(candidate.notificationMode),
    theme: normalizeThemeMode(candidate.theme),
    onboardingCompleted: Boolean(candidate.onboardingCompleted),
  };
}

let activeStorage: StorageAdapter = localStorageAdapter;

export function setProfileStorageAdapter(adapter: StorageAdapter): void {
  activeStorage = adapter;
}

function loadInitialProfile(): StudentProfile {
  const stored = activeStorage.getItem(PROFILE_STORAGE_KEY);
  if (!stored) {
    return createDefaultProfile();
  }
  try {
    return parseProfileJson(stored);
  } catch {
    return createDefaultProfile();
  }
}

export const useProfileStore = defineStore('profile', () => {
  const profile = ref<StudentProfile>(loadInitialProfile());

  applyTheme(profile.value.theme);

  watch(
    profile,
    (next) => {
      activeStorage.setItem(PROFILE_STORAGE_KEY, JSON.stringify(next));
      applyTheme(next.theme);
    },
    { deep: true },
  );

  function toggleInterest(slug: string): void {
    const idx = profile.value.interests.indexOf(slug);
    if (idx === -1) {
      profile.value.interests.push(slug);
    } else {
      profile.value.interests.splice(idx, 1);
    }
  }

  function toggleFollowedOrg(orgId: string): void {
    const idx = profile.value.followedOrgIds.indexOf(orgId);
    if (idx === -1) {
      profile.value.followedOrgIds.push(orgId);
    } else {
      profile.value.followedOrgIds.splice(idx, 1);
    }
  }

  function toggleSavedEvent(eventId: string): void {
    const idx = profile.value.savedEventIds.indexOf(eventId);
    if (idx === -1) {
      profile.value.savedEventIds.push(eventId);
    } else {
      profile.value.savedEventIds.splice(idx, 1);
    }
  }

  function isSavedEvent(eventId: string): boolean {
    return profile.value.savedEventIds.includes(eventId);
  }

  function setPreferredView(view: PreferredView): void {
    profile.value.preferredView = view;
  }

  function setNotificationMode(mode: NotificationMode): void {
    profile.value.notificationMode = mode;
  }

  function setTheme(theme: ThemeMode): void {
    profile.value.theme = theme;
  }

  function toggleTheme(): void {
    profile.value.theme = profile.value.theme === 'dark' ? 'light' : 'dark';
  }

  function completeOnboarding(): void {
    profile.value.onboardingCompleted = true;
  }

  function exportProfileJson(): string {
    return JSON.stringify(profile.value, null, 2);
  }

  function importProfileJson(raw: string, mode: 'overwrite' | 'merge' = 'overwrite'): void {
    const incoming = parseProfileJson(raw);
    if (mode === 'overwrite') {
      profile.value = incoming;
      return;
    }

    profile.value = {
      version: 1,
      interests: [...new Set([...profile.value.interests, ...incoming.interests])],
      followedOrgIds: [...new Set([...profile.value.followedOrgIds, ...incoming.followedOrgIds])],
      savedEventIds: [...new Set([...profile.value.savedEventIds, ...incoming.savedEventIds])],
      preferredView: incoming.preferredView,
      notificationMode: incoming.notificationMode,
      theme: incoming.theme,
      onboardingCompleted: profile.value.onboardingCompleted || incoming.onboardingCompleted,
    };
  }

  function resetProfile(): void {
    profile.value = createDefaultProfile();
  }

  return {
    profile,
    toggleInterest,
    toggleFollowedOrg,
    toggleSavedEvent,
    isSavedEvent,
    setPreferredView,
    setNotificationMode,
    setTheme,
    toggleTheme,
    completeOnboarding,
    exportProfileJson,
    importProfileJson,
    resetProfile,
  };
});
